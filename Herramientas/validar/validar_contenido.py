"""Un solo aviso de todo lo que se suele olvidar al anadir contenido. Uso (desde la raiz): python3 Herramientas/validar/validar_contenido.py [proyecto.json]
Ejecuta los demas validadores y revisa ademas: enlaces a eventos externos, archivos de recursos, animaciones y textos citados,
dialogos (tambien los de cooperativo), operadores no validos, Variable() sobre variables globales, variables sin declarar y condiciones "O" que dejan una accion sin objeto.
Lo de datos (mejoras, enemigos, jefes, niveles) tambien sale en pantalla en la vista previa: evento externo Sistema_Contenido."""
import json, os, re, subprocess, sys
from contenido import cargar, val
aqui, ruta = os.path.dirname(os.path.abspath(__file__)), sys.argv[1] if len(sys.argv) > 1 else 'Astraflare.json'
p, cfg, datos, textos = cargar(ruta)
errores = []
pide = lambda ok, *que: ok or errores.append(' '.join(map(str, que)))
objetos = {o['name']: o for o in p['objects'] + [o for l in p['layouts'] for o in l['objects']]}
grupos = {g['name']: [o['name'] for o in g['objects']] for l in p['layouts'] for g in l['objectsGroups']}
nombres, globales = set(objetos) | set(grupos), {v['name']: v for v in p['variables']}
raices = {n: [v for vs in [p['variables']] + [l['variables'] for l in p['layouts']] for v in vs if v['name'] == n] for n in {v['name'] for v in p['variables'] + [v for l in p['layouts'] for v in l['variables']]}}
hojas = {x['name']: x for x in p['externalEvents']}
OPERADORES = {'=', '!=', '<', '>', '<=', '>=', '+', '-', '*', '/', 'contains', 'startsWith', 'endsWith'}
CON_OPERADOR = re.compile(r'^(Set(Number|String)(Object)?Variable|(Number|String)(Object)?Variable|BuiltinCommonInstructions::Compare(Numbers|Strings))$')

def elegidos(i, exprs=False):
    """Objetos que nombra una condicion; con exprs, tambien los que solo aparecen en una expresion."""
    q = i.get('parameters', []) if i['type']['value'] != 'SceneInstancesCount' else []  # contar no elige
    s = {x for x in q if x in nombres}
    if exprs: s |= {t for x in q for t in re.findall(r'(?<![\w.])[A-Za-z_]\w*(?=\.)', x) if t in nombres}
    return s.union(*(elegidos(h, exprs) for h in i.get('subInstructions', [])))

def usa(e, o):
    return any(o in elegidos(i, True) for k in ('conditions', 'actions') for i in e.get(k, [])) or any(usa(h, o) for h in e.get('events', []))

def declarada(v, partes):
    """La parte fija de la ruta existe. Una estructura vacia se rellena jugando: no se puede comprobar."""
    hijos = {c['name']: c for c in v.get('children', []) if 'name' in c}
    if not partes or v['type'] != 'structure' or not hijos: return True
    return partes[0] in hijos and declarada(hijos[partes[0]], partes[1:])

enlazados, escritas, sin_declarar, citados = set(), set(), {}, {}
def instruccion(i, d, tipo):
    t, q = i['type']['value'], i.get('parameters', [])
    if tipo == 'actions' and t in ('SetNumberVariable', 'SetStringVariable'): escritas.add(q[0])
    if CON_OPERADOR.match(t): pide(q[-2].strip() in OPERADORES, d, 'operador no valido', q[-2], 'en', q)
    if t.endswith('AnimatableBehavior::SetName') and re.fullmatch(r'"[^"]*"', q[-1]):
        for o in grupos.get(q[0], [q[0]]): pide(q[-1][1:-1] in [a['name'] for a in objetos[o].get('animations', [])], d, 'animacion', q[-1], 'no existe en', o)
    if 'ObjectVariable' in t: q = q[:1] + q[2:]  # el segundo es una variable del objeto
    for x in q:
        for g in re.findall(r'\bVariable(?:String)?\((\w+)[.\[]', x): pide(g not in globales, d, 'Variable() no lee variables globales; usa GlobalVariable():', x[:90])
        for r in re.findall(r'(?<![\w.\]"])((?:' + '|'.join(raices) + r')(?:\.[A-Za-z_]\w*)+)(?![\w(])', re.sub(r'"[^"]*"', '""', x)):
            if r.startswith('Textos.Activo.'): citados.setdefault(r.split('.')[2], d)
            elif not any(declarada(v, r.split('.')[1:]) for v in raices[r.split('.')[0]]): sin_declarar.setdefault(r, d)
    for h in i.get('subInstructions', []): instruccion(h, d, tipo)

def revisar(eventos, donde):
    for n, e in enumerate(eventos, 1):
        if e.get('disabled'): continue
        d = f'{donde}{"." if donde[-1].isdigit() else " "}{n}'
        if e['type'].endswith('::Link'):
            pide(e['target'] in hojas, d, 'enlaza un evento externo que no existe:', e['target']); enlazados.add(e['target'])
        escritas.update(e.get(k, '') + '.' for k in ('valueIteratorVariableName', 'keyIteratorVariableName') if e.get(k))  # lo que cuelga del valor de un bucle
        for k in ('conditions', 'actions'):
            for i in e.get(k, []): instruccion(i, d, k)
        for c in e.get('conditions', []):
            if not c['type']['value'].endswith('::Or'): continue
            ramas = [elegidos(s, True) for s in c['subInstructions']]
            for o in set().union(*(elegidos(s) for s in c['subInstructions'])):
                resto = {'conditions': [x for x in e['conditions'] if x is not c], 'actions': e.get('actions', []), 'events': e.get('events', [])}
                pide(all(o in r for r in ramas) or not usa(resto, o), d, 'el "O" tiene una rama sin', o + ': si se cumple esa rama, las acciones sobre', o, 'no hacen nada')
        revisar(e.get('events', []), d)

for l in p['layouts']: revisar(l['events'], l['name'])
for x in p['externalEvents']: revisar(x['events'], x['name'])
for x in sorted(set(hojas) - enlazados): pide(False, 'Evento externo sin enlazar:', x)
for r, d in sin_declarar.items(): pide(any((r + '.').startswith(e if e[-1] == '.' else e + '.') for e in escritas), d, 'variable sin declarar (se lee como 0):', r)
idiomas = {l: t for l, t in textos.items() if l != 'Activo'}
for k in sorted(set().union(*idiomas.values()) | set(citados)):
    faltan = [l for l, t in idiomas.items() if not t.get(k)]
    pide(not faltan or not (k in citados or len(faltan) < len(idiomas)), 'Texto', k, 'sin traducir en', faltan, 'usado en ' + citados[k] if k in citados else '')
dia, animaciones = datos['Dialogos'], {a['name'] for a in objetos['DialogoIcono']['animations']}
usados = {x for e in datos['Escenarios']['DB'].values() for x in [e.get('DialogoInicio')] + [b.get(k) for b in e.get('Bosses', []) for k in ('DialogoAntes', 'DialogoDespues')]} | {x.get('Coop') for x in dia['DB'].values()}
for x in usados - {None, ''}: pide(x in dia['DB'], 'Dialogo que no existe en Datos.Dialogos.DB:', x)
for x, e in dia['DB'].items():
    for l in e['Lineas']:
        pide(l['Personaje'] in dia['Personajes'], 'Dialogo', x, 'personaje que no existe:', l['Personaje'])
        for i, t in idiomas.items(): pide(t.get(l['Texto']), 'Dialogo', x, 'texto', l['Texto'], 'sin traducir en', i)
for x, e in dia['Personajes'].items(): pide(e['Anim'] in animaciones and e['Voz'] in dia['Voces'], 'Personaje de dialogo', x, 'con animacion o voz que no existe:', e['Anim'], e['Voz'])
for x in grupos['Grp_Enemigos']:  # igual que el aviso del juego; un Segmento es parte de otro enemigo
    ia = next(val(v) for v in objetos[x]['variables'] if v['name'] == 'Comportamientos').get('TipoIA')
    pide(ia == 'Segmento' or x in cfg['Combate']['Enemigos']['DB'], 'Enemigo', x, 'sin entrada en ConfigGame.Combate.Enemigos.DB')
# Imagenes por nivel: lo que crea un nivel por su nombre se carga a mano (Sistema_Transiciones 0); lo que crea un evento con nombre fijo, siempre.
fijos = set(re.findall(r'"value": "Create"\}, "parameters": \["", "(\w+)"', json.dumps([x['events'] for x in p['layouts'] + p['externalEvents']])))
for x in sorted({o for g in ('Grp_Enemigos', 'Grp_Bosses', 'Grp_FondoAmbiente') for o in grupos[g]}):
    manual = objetos[x].get('resourcesPreloading') == 'manually'
    pide(manual != (x in fijos), 'Objeto', x, 'lo crea un evento por su nombre: debe cargar sus imagenes con la escena' if manual else 'debe cargar sus imagenes con una accion ("Preload with an action"): si no, ocupan memoria en todos los niveles')
archivos = [r['file'] for r in p['resources']['resources']]
for x in sorted({a for a in archivos if archivos.count(a) > 1}): pide(False, 'Dos recursos usan el mismo archivo (al descargar uno se pierde el otro):', x)
con_ia = {o for g, l in grupos.items() if g.startswith('IA_') or g in ('Grp_Abrojos', 'Grp_OjoDelBosque', 'Grp_Caida') for o in l}
for x in sorted(set(grupos['Grp_Enemigos']) - con_ia - fijos): pide(False, 'Enemigo', x, 'sin comportamiento: metelo en un grupo IA_*')
# Lo que tienen todos los demas enemigos lo leen los eventos comunes; si falta, se lee "0" (un enemigo sin SufijoMuerte busca la animacion "Dead0" y no termina de morir).
def rutas_de(vs, antes=''): return {r for v in vs for r in {antes + v['name']} | (rutas_de(v.get('children', []), antes + v['name'] + '.') if v['type'] == 'structure' else set())}
con_rutas = {x: rutas_de(objetos[x]['variables']) for x in grupos['Grp_Enemigos']}
for x in con_rutas:
    for r in sorted(set.intersection(*(c for y, c in con_rutas.items() if y != x and not y.startswith('Enemigo_Plantilla'))) - con_rutas[x]): pide(False, 'Enemigo', x, 'sin la variable', r, 'que tienen todos los demas')
for x, e in cfg['Combate']['Enemigos']['DB'].items(): pide(not e['TipoProyectil'] or e['TipoProyectil'] in cfg['Combate']['Proyectiles']['DB'], 'Enemigo', x, 'proyectil que no existe:', e['TipoProyectil'])
raiz = os.path.dirname(os.path.abspath(ruta)); recursos = {r['name'] for r in p['resources']['resources']}
for r in p['resources']['resources']: pide(os.path.exists(os.path.join(raiz, r['file'])), 'Recurso', r['name'], 'sin archivo:', r['file'])
for o in objetos.values():
    for a in o.get('animations', []):
        for s in [s for x in a['directions'] for s in x['sprites']]: pide(s['image'] in recursos, 'Objeto', o['name'], 'animacion', a['name'], 'imagen que no es recurso:', s['image'])

print('\n'.join(errores) or 'OK contenido')
fallos = bool(errores)
for v in ('validar_fusiones.py', 'validar_niveles.py', 'validar_campos_opcionales.py', 'validar_guiones_enemigo.py', 'validar_coreografias.py'):
    print('--', v, flush=True); fallos |= subprocess.run([sys.executable, os.path.join(aqui, v), ruta]).returncode != 0
sys.exit(fallos)
