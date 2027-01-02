"""Busca condiciones de texto sobre campos que faltan en alguna entrada de una coleccion.
En GDevelop un hijo inexistente se lee como "0", no como "": `Campo != ""` sale VERDADERO.
Protege la condicion con VariableChildExists2 o declara el campo en todas las entradas.
Tambien busca "Elegir objetos enlazados a X" (accion) sin X elegido antes: si no hay ningun X
en escena no filtra nada, y un Borrar detras borra TODAS las instancias.
Tambien busca escrituras en el "valor" de un ForEachChildVariable: si el hijo es una estructura,
GDevelop la pasa por REFERENCIA y escribir en ella cambia los datos originales.
Tambien busca bucles "Repetir" cuyo indice no esta declarado como variable: la expresion que lo usa vale 0 entera.
Uso (desde la raiz del proyecto): python3 Herramientas/validar/validar_campos_opcionales.py [proyecto.json]
"""
import json, sys

def segmentos(ruta):
    out, cur, nivel = [], '', 0
    for ch in ruta:
        if ch == '[':
            if nivel == 0:
                out.append(cur); cur = ''
            nivel += 1
        elif ch == ']':
            nivel -= 1
            if nivel == 0:
                out.append('*')
        elif nivel == 0:
            if ch == '.':
                out.append(cur); cur = ''
            else:
                cur += ch
    out.append(cur)
    return [s for s in out if s]

def hijos(v, seg):
    cs = v.get('children', [])
    return cs if seg == '*' else [c for c in cs if c.get('name') == seg]

def revisar(p):
    raices = p['variables'] + [v for l in p['layouts'] for v in l['variables']]
    malos = []
    def mirar(eventos, donde, guardas):
        for e in eventos:
            d = donde + ('/' + e['name'] if e.get('name') else '')
            g = set(guardas)
            for c in e.get('conditions', []):
                t, a = c['type']['value'], c.get('parameters', [])
                if t == 'VariableChildExists2':
                    g.add((a[0], a[1].strip('"')))
                if t != 'StringVariable' or a[1:] != ['!=', '""'] or '[' not in a[0]:
                    continue
                seg = segmentos(a[0])
                base, campo = a[0].rsplit('.', 1) if not a[0].endswith(']') else (a[0], None)
                if campo is None or (base, campo) in g:
                    continue
                nodos = [v for v in raices if v['name'] == seg[0]]
                for s in seg[1:-1]:
                    nodos = [h for n in nodos for h in hijos(n, s)]
                faltan = sum(not hijos(n, campo) for n in nodos)
                if faltan:
                    malos.append(f'{d}: {a[0]} (falta "{campo}" en {faltan} de {len(nodos)})')
            mirar(e.get('events', []), d, g)
    for x in p['layouts'] + p['externalEvents']:
        mirar(x['events'], x['name'], set())
    return malos

def condiciones(cs):
    for c in cs:
        yield c
        yield from condiciones(c.get('subInstructions', []))

def revisar_enlaces(p):
    malos = []
    def mirar(eventos, donde, elegidos):
        for e in eventos:
            d = donde + ('/' + e['name'] if e.get('name') else '')
            g = set(elegidos) | {e.get('object')}
            for c in condiciones(e.get('conditions', [])):
                if not c['type'].get('inverted'):
                    g.update(c.get('parameters', []))
            for a in e.get('actions', []):
                t, q = a['type']['value'], a['parameters']
                if t.startswith('Create'):
                    g.add(q[1])
                if t == 'LinkedObjects::PickObjectsLinkedTo' and q[2] not in g:
                    malos.append(f'{d}: {q[1]} enlazados a {q[2]} sin comprobar que haya {q[2]}')
            mirar(e.get('events', []), d, g)
    for x in p['layouts'] + p['externalEvents']:
        mirar(x['events'], x['name'], set())
    return malos

def revisar_objetos_como_variable(p):
    # "Variable de escena" apuntando a un objeto compila a JS roto y deja la escena entera vacia.
    objs = set()
    for x in [p] + p['layouts']:
        objs |= {o['name'] for o in x.get('objects', []) + x.get('objectsGroups', [])}
    malos = []
    def mirar(x, donde):
        if isinstance(x, dict):
            t = x.get('type')
            if isinstance(t, dict) and t.get('value', '').endswith(('NumberVariable', 'StringVariable', 'BooleanVariable')):
                nombre = x['parameters'][0]
                if nombre.split('.')[0].split('[')[0] in objs:
                    malos.append(f'{donde}: {t["value"]} usa el objeto en "{nombre}"')
            x = list(x.values())
        if isinstance(x, list):
            for v in x:
                mirar(v, donde)
    for x in p['layouts'] + p['externalEvents']:
        mirar(x['events'], x['name'])
    return malos

def revisar_iteradores(p):
    valores, escrituras = set(), []
    def mirar(x, donde):
        if isinstance(x, dict):
            if x.get('valueIteratorVariableName'):
                valores.add(x['valueIteratorVariableName'])
            t = x.get('type')
            if isinstance(t, dict) and t.get('value', '').startswith(('SetNumberVariable', 'SetStringVariable', 'SetBooleanVariable', 'ClearVariable', 'VariableRemove', 'VariablePush')):
                escrituras.append((donde, x['parameters'][0]))
            x = list(x.values())
        if isinstance(x, list):
            for v in x:
                mirar(v, donde)
    for x in p['layouts'] + p['externalEvents']:
        mirar(x['events'], x['name'])
    return [f'{d}: escribe en "{r}", que es el valor de un ForEachChildVariable' for d, r in escrituras
            if any(r == v or r.startswith((v + '.', v + '[')) for v in valores)]

def revisar_indices(p):
    glob = {v['name'] for v in p['variables']}
    escena = {l['name']: {v['name'] for v in l['variables']} for l in p['layouts']}
    malos = []
    def mirar(eventos, donde, vistas):
        for e in eventos:
            d = donde + ('/' + e['name'] if e.get('name') else '')
            g = vistas | {v['name'] for v in e.get('variables', [])}
            i = e.get('loopIndexVariable')
            if i and i not in g:
                malos.append(f'{d}: indice de bucle "{i}" sin declarar (variable local del propio evento)')
            mirar(e.get('events', []), d, g)
    for x in p['layouts'] + p['externalEvents']:
        mirar(x['events'], x['name'], glob | escena.get(x.get('associatedLayout', x['name']), set()))
    return malos

if __name__ == '__main__':
    proyecto = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'Astraflare.json', encoding='utf-8'))
    # Sistema_Contenido completa cada mejora con la plantilla al arrancar: sus campos no faltan.
    m = {c['name']: c for v in proyecto['variables'] if v['name'] == 'Datos' for d in v['children'] if d['name'] == 'Mejoras' for c in d['children']}
    for d in m['DB']['children']: d['children'] += [c for c in m['Plantilla']['children'] if not hijos(d, c['name'])]
    malos = revisar(proyecto) + revisar_enlaces(proyecto) + revisar_objetos_como_variable(proyecto) + revisar_iteradores(proyecto) + revisar_indices(proyecto)
    print('\n'.join(malos) or 'OK')
    sys.exit(1 if malos else 0)
