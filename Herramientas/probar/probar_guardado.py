"""Ejecuta los eventos reales de Sistema_Guardado (sin el motor) y comprueba cargar, migrar y guardar.
No sustituye una prueba en el juego: solo cubre las instrucciones que usa ese evento externo.
Uso (desde la raiz del proyecto): python3 Herramientas/probar/probar_guardado.py [proyecto.json]
"""
import json, math, re, sys

p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'Astraflare.json', encoding='utf-8'))
EVENTOS = next(x for x in p['externalEvents'] if x['name'] == 'Sistema_Guardado')['events']

def valor(v):
    if v['type'] == 'structure': return {c['name']: valor(c) for c in v.get('children', [])}
    if v['type'] == 'array': return [valor(c) for c in v.get('children', [])]
    return v['value']

def pasos(ruta):
    """'A.B[expr].C' -> ['A', 'B', <valor de expr>, 'C']"""
    out, i = [], 0
    while i < len(ruta):
        if ruta[i] == '[':
            j, n = i + 1, 1
            while n: n += {'[': 1, ']': -1}.get(ruta[j], 0); j += 1
            out.append(ev(ruta[i + 1:j - 1])); i = j
        elif ruta[i] == '.': i += 1
        else:
            m = re.compile(r'\w+').match(ruta, i); out.append(m.group()); i = m.end()
    return out

def leer(ruta, falta=0):
    n = G
    for s in pasos(ruta):
        if isinstance(n, list): n = n[int(s)] if int(s) < len(n) else falta
        elif isinstance(n, dict) and str(s) in n: n = n[str(s)]
        else: return falta
    return n

def poner(ruta, val):
    n, ss = G, [str(s) for s in pasos(ruta)]
    for s in ss[:-1]:
        if not isinstance(n.get(s), dict): n[s] = {}
        n = n[s]
    n[ss[-1]] = val

FUNCIONES = dict(max=max, min=min, floor=math.floor, ToString=str, TimeDelta=lambda: 1 / 60,
                 StrReplaceAll=lambda t, a, b: str(t).replace(a, b))

def es_coleccion(ruta):
    n = {'children': p['variables']}
    for s in ruta.split('.'):
        n = next((c for c in n.get('children', []) if c.get('name') == s), None)
        if not n: return False
    return n['type'] in ('structure', 'array')

def ev(e):
    out, i = '', 0
    while i < len(e):
        if e[i] == '"':
            j = e.index('"', i + 1); out += repr(e[i + 1:j]); i = j + 1; continue
        m = re.compile(r'[A-Za-z_]\w*').match(e, i)
        if not m: out += e[i]; i += 1; continue
        j = m.end()
        if e[j:j + 1] == '(':
            if m.group() in ('ToJSON', 'VariableChildCount'):
                k = e.index(')', j); v = leer(e[j + 1:k].strip())
                out += repr(json.dumps(v, ensure_ascii=False) if m.group() == 'ToJSON' else len(v)); i = k + 1
            else: out += m.group(); i = j
            continue
        n = 0
        while j < len(e) and (n or e[j] == '.' or e[j] == '[' or e[j].isalnum() or e[j] == '_'):
            n += {'[': 1, ']': -1}.get(e[j], 0); j += 1
        # una ruta declarada como estructura no vale como numero en una expresion (asi se perdia el Bestiario)
        v = 0 if es_coleccion(e[i:j]) else leer(e[i:j]); out += repr(v if not isinstance(v, (dict, list)) else 0); i = j
    return eval(out, {'__builtins__': {}}, FUNCIONES)

OPS = {'=': lambda a, b: a == b, '!=': lambda a, b: a != b, '<': lambda a, b: a < b,
       '>': lambda a, b: a > b, '<=': lambda a, b: a <= b, '>=': lambda a, b: a >= b}

def cumple(c):
    t, a = c['type']['value'], c['parameters']
    if t == 'NumberVariable': r = OPS[a[1]](float(leer(a[0]) or 0), float(ev(a[2])))
    elif t == 'StringVariable': r = OPS[a[1]](str(leer(a[0])), str(ev(a[2])))
    elif t.endswith('CompareNumbers'): r = OPS[a[1]](ev(a[0]), ev(a[2]))
    elif t == 'VariableChildExists2':
        v = leer(a[0]); r = isinstance(v, dict) and str(ev(a[1])) in v
    elif t == 'GroupExists': r = ev(a[1]) in DISCO
    else: raise SystemExit('condicion sin cubrir: ' + t)
    return r != bool(c['type'].get('inverted'))

def hacer(x):
    t, a = x['type']['value'], x['parameters']
    if t in ('SetNumberVariable', 'SetStringVariable'):
        v = ev(a[2]); poner(a[0], v if a[1] == '=' else leer(a[0]) + (v if a[1] == '+' else -v))
    elif t == 'ReadStringFromStorage': poner(a[3], DISCO[ev(a[1])])
    elif t == 'EcrireFichierTxt': DISCO[ev(a[1])] = ev(a[2])
    elif t == 'JSONToVariableStructure2':
        try: poner(a[1], json.loads(ev(a[0])))
        except ValueError: pass
    elif t == 'ClearVariableChildren': poner(a[0], {})
    else: raise SystemExit('accion sin cubrir: ' + t)

def correr(eventos):
    for e in eventos:
        t = e['type'].split('::')[-1]
        if e.get('disabled') or t in ('Comment', 'JsCode'): continue # el JsCode (partida en curso) se prueba en probar_partida.js
        if t == 'Group': correr(e['events']); continue
        vueltas = [None]
        if t == 'ForEachChildVariable':
            v = leer(e['iterableVariableName'])
            vueltas = list(v.items() if isinstance(v, dict) else enumerate(v) if isinstance(v, list) else [])
        elif t != 'Standard': raise SystemExit('evento sin cubrir: ' + t)
        for w in vueltas:
            if w:
                if e.get('keyIteratorVariableName'): poner(e['keyIteratorVariableName'], w[0])
                if e.get('valueIteratorVariableName'): poner(e['valueIteratorVariableName'], w[1])
            if all(cumple(c) for c in e.get('conditions', [])):
                for x in e.get('actions', []): hacer(x)
                correr(e.get('events', []))

def arrancar(disco, fotogramas=2):
    global G, DISCO
    G, DISCO = {v['name']: valor(v) for v in p['variables']}, disco
    G['Textos'].setdefault('Activo', {})
    for _ in range(fotogramas): correr(EVENTOS)

guardado = lambda: json.loads(DISCO['MiProgreso'])
ACTUAL = {v['name']: valor(v) for v in p['variables']}['Guardado']['Config']['VersionActual']

if __name__ == '__main__':
    # partida nueva: se crea y se escribe
    arrancar({})
    assert guardado()['Version'] == ACTUAL and guardado()['Progreso']['Habilidades']
    # bajas: se escriben solas en AutoguardadoSegundos y siguen ahi al reabrir
    G['Perfil']['Progreso']['Bestiario']['OjoDelBosque'] = 15; G['Guardado']['Pendiente'] = 1
    for _ in range(60 * (G['Guardado']['Config']['AutoguardadoSegundos'] + 1)): correr(EVENTOS)
    assert guardado()['Progreso']['Bestiario']['OjoDelBosque'] == 15 and G['Guardado']['Pendiente'] == 0
    arrancar(DISCO)
    assert G['Perfil']['Progreso']['Bestiario']['OjoDelBosque'] == 15
    # todo Perfil sobrevive a guardar y cargar (un campo nuevo sin su carga falla aqui)
    P = G['Perfil']
    P['Audio'].update(General=33, Musica=11, SFX=22, Silencio=1); P['Opciones'] = {k: 0 for k in P['Opciones']}
    P['Economia'] = {k: 7 for k in P['Economia']}; P['Universos']['EnMapa'] = 1
    P['Progreso']['Bestiario'] = {'TroncoAeronautico': 2}; P['Progreso']['BestiarioVisto'] = {'TroncoAeronautico': 1}
    P['Progreso']['Dialogos'] = {'X': 1}; P['Anuncios'] = {'Revivir': {'Dia': 3, 'Usos': 2, 'Ultimo': 9}}
    G['Guardado']['SolicitudGuardado'] = 1; correr(EVENTOS); antes = guardado()
    arrancar(DISCO, 1); G['Perfil'].update(Version=ACTUAL, Idioma=antes['Idioma'])
    assert G['Perfil'] == antes, [k for k in antes if G['Perfil'].get(k) != antes[k]]
    # partida v1 real (la forma actual con Version 1) y clave vieja del jefe: migra sin perder nada
    viejo = json.loads(json.dumps(antes).replace('TroncoAeronautico', 'Nave')); viejo['Version'] = 1
    viejo['Progreso']['Mejoras']['Suerte']['NivelActual'] = 2
    arrancar({'MiProgreso': json.dumps(viejo)})
    n = guardado()
    assert n['Version'] == ACTUAL and n['Progreso']['Bestiario']['TroncoAeronautico'] == 2
    assert n['Progreso']['Mejoras']['Suerte']['NivelActual'] == 2 and n['Economia'] == antes['Economia']
    assert 'MiProgreso_Backup_Migrado_v1' in DISCO
    # texto roto: copia aparte y partida nueva
    arrancar({'MiProgreso': '{roto'})
    assert guardado()['Version'] == ACTUAL and any('Danado' in k for k in DISCO)
    print('OK')
