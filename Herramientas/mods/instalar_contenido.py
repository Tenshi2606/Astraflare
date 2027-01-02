"""Instala un paquete de contenido (enemigos, niveles, mejoras, patrones, textos, imagenes y sonidos) sin abrir GDevelop.
Uso, desde la raiz y con GDevelop CERRADO: python3 Herramientas/mods/instalar_contenido.py <carpeta del paquete> [--probar]
Lee <carpeta>/contenido.json (formato en Documentacion/Paquetes.md, ejemplo en Herramientas/mods/paquete_ejemplo). Solo guarda si pasan todos los validadores;
con --probar no guarda nada. Para quitar un paquete, vuelve a la version anterior con git."""
import copy, json, os, re, shutil, subprocess, sys, uuid
from PIL import Image

RAICES = ('Datos.', 'ConfigGame.')  # lo unico que un paquete puede tocar: datos, nunca eventos ni guardado
TIPOS = {'.png': 'image', '.ogg': 'audio', '.wav': 'audio', '.mp3': 'audio', '.aac': 'audio'}

def fallo(*que): raise SystemExit('ERROR: ' + ' '.join(map(str, que)) + '. No se ha cambiado nada.')
def pide(ok, *que): ok or fallo(*que)

def variable(x, nombre=None):
    """Valor de JSON a variable de GDevelop."""
    if isinstance(x, dict): v = {'type': 'structure', 'children': [variable(b, a) for a, b in x.items()]}
    elif isinstance(x, list): v = {'type': 'array', 'children': [variable(b) for b in x]}
    elif isinstance(x, bool): v = {'type': 'number', 'value': int(x)}
    elif isinstance(x, (int, float)): v = {'type': 'number', 'value': x}
    elif isinstance(x, str): v = {'type': 'string', 'value': x}
    else: fallo('valor no valido en', nombre, x)
    if isinstance(x, dict):
        for k in x: pide(re.fullmatch(r'\w+', k, re.A), 'campo con espacios, tildes o simbolos:', k)
    return {**({'name': nombre} if nombre is not None else {}), **v}

def campos(v):
    """Nombres de campo de una variable, a cualquier nivel."""
    return {c['name'] for c in v.get('children', []) if 'name' in c}.union(*(campos(c) for c in v.get('children', [])))

def buscar(variables, ruta):
    v = {'type': 'structure', 'children': variables}
    for k in ruta.split('.'):
        h = v.get('children', [])
        v = h[int(k)] if v['type'] == 'array' and k.isdigit() and int(k) < len(h) else next((c for c in h if c.get('name') == k), None)
        pide(v, 'no existe la ruta', ruta)
    return v

def fundir(v, x, ruta):
    """Mezcla x dentro de la variable v: crea lo que falta y cambia lo que existe, sin borrar lo demas."""
    if not (isinstance(x, dict) and v['type'] == 'structure'):
        nueva = variable(x)
        pide(nueva['type'] == v['type'], ruta, 'es', v['type'], 'y el paquete trae', nueva['type'])
        print('  cambia', ruta); v.pop('value', None); v.pop('children', None); v.update(nueva); return
    for k, y in x.items():
        h = next((c for c in v['children'] if c['name'] == k), None)
        if h: fundir(h, y, ruta + '.' + k); continue
        conocidos, nueva = campos(v), variable({k: y})['children'][0]
        raros = campos(nueva) - conocidos if isinstance(y, dict) and v['children'] else set()
        if raros: print('  AVISO', ruta + '.' + k, 'usa campos que ninguna otra entrada tiene, revisa si estan bien escritos:', ', '.join(sorted(raros)))
        v['children'].append(nueva); print('  nuevo', ruta + '.' + k)

def sprite(ruta, archivo, esquina=False):
    """Origen en el centro (o en la esquina) y choque ajustado a lo que no es transparente, como los enemigos del juego."""
    with Image.open(ruta) as i: w, h = i.size; x0, y0, x1, y1 = i.convert('RGBA').getchannel('A').getbbox() or (0, 0, w, h)
    return {'hasCustomCollisionMask': True, 'image': archivo, 'points': [], 'originPoint': {'name': 'origine', 'x': 0 if esquina else w / 2, 'y': 0 if esquina else h / 2},
            'centerPoint': {'automatic': True, 'name': 'centre', 'x': 0, 'y': 0}, 'customCollisionMask': [[{'x': x0, 'y': y0}, {'x': x1, 'y': y0}, {'x': x1, 'y': y1}, {'x': x0, 'y': y1}]]}

def animar(o, a, d, imagenes):
    """Crea o cambia la animacion a de un objeto: {Archivos, Tiempo, Bucle}, o {Igual: otra animacion suya}."""
    anim = next((x for x in o['animations'] if x['name'] == a), None)
    if 'Igual' in d:
        otra = next((x for x in o['animations'] if x['name'] == d['Igual']), None); pide(otra and not anim, o['name'], 'no se puede copiar la animacion', d['Igual'], 'en', a)
        return o['animations'].append({**copy.deepcopy(otra), 'name': a})
    pide(d.get('Archivos'), o['name'], 'animacion sin Archivos:', a)
    for f in d['Archivos']: pide(f in imagenes, o['name'], a + ': falta la imagen', f)
    pivote = next((s['originPoint'] for x in o['animations'] for y in x['directions'] for s in y['sprites']), {'x': 1, 'y': 1})
    nueva = [{'looping': bool(d.get('Bucle', a != 'Dead')), 'timeBetweenFrames': d.get('Tiempo', 0.1), 'sprites': [sprite(imagenes[f], f, pivote['x'] == pivote['y'] == 0) for f in d['Archivos']]}]
    if anim: anim['directions'] = nueva
    else: o['animations'].append({'name': a, 'useMultipleDirections': False, 'directions': nueva})

def objeto(game, imagenes, nombre, e):
    """Copia un objeto: hereda comportamientos, variables, efectos y todos sus grupos (IA incluida)."""
    pide(re.fullmatch(r'[A-Za-z]\w*', nombre, re.A), 'nombre de objeto no valido:', nombre)
    pide(nombre not in {o['name'] for o in game['objects']}, 'ya existe el objeto', nombre)
    base = next((o for o in game['objects'] if o['name'] == e.get('Base')), None)
    pide(base, nombre + ': no existe el objeto Base', e.get('Base')); pide(base['type'] == 'Sprite', e['Base'], 'no es un Sprite')
    o = json.loads(re.sub(r'("persistentUuid": )"[^"]*"', lambda m: f'{m[1]}"{uuid.uuid4()}"', json.dumps(base)))
    o.update(name=nombre, resourcesPreloading='manually', preScale=e.get('Preescala', base.get('preScale', 1)))
    for a, d in e.get('Animaciones', {}).items(): animar(o, a, d, imagenes)
    for r, x in e.get('Variables', {}).items(): fundir(buscar(o['variables'], r), x, nombre + '.' + r)  # datos propios del objeto: ataques de un jefe
    game['objects'].append(o)
    grupos = {g['name']: g for g in game['objectsGroups']}
    for g in e.get('Grupos', []): pide(g in grupos, nombre + ': no existe el grupo', g)
    for g in grupos.values():
        if g['name'] in e.get('Grupos', []) or e['Base'] in {x['name'] for x in g['objects']}: g['objects'].append({'name': nombre})
    def junto(n):  # en la carpeta de su Base
        for c in n.get('children', []):
            if c.get('objectName') == e['Base']: n['children'].append({'objectName': nombre}); return True
            if junto(c): return True
    junto(game['objectsFolderStructure']); print('  objeto', nombre, '(copia de', e['Base'] + ')')

def instalar(carpeta, ruta='Astraflare.json', probar=False):
    with open(os.path.join(carpeta, 'contenido.json'), encoding='utf-8') as f: q = json.load(f)
    nombre = q.get('Nombre', ''); pide(re.fullmatch(r'\w+', nombre, re.A), 'Nombre de paquete no valido (solo letras, numeros y _):', nombre)
    sobra = set(q) - {'Nombre', 'Notas', 'Objetos', 'Dibujos', 'Copiar', 'Datos', 'Anadir', 'Textos'}; pide(not sobra, 'apartados desconocidos:', sobra)
    with open(ruta, encoding='utf-8') as f: p = json.load(f)
    game = next(l for l in p['layouts'] if l['name'] == 'Game'); todas = p['variables'] + game['variables']
    libre = lambda r: pide(r.startswith(RAICES), 'solo se pueden tocar', RAICES, 'y no', r)
    print('Paquete', nombre)
    destino, archivos = f'assets/contenido/{nombre}', sorted(f for f in os.listdir(carpeta) if os.path.splitext(f)[1].lower() in TIPOS)
    usados = {r['name'] for r in p['resources']['resources']}
    for f in archivos:
        pide(f not in usados, 'ya hay un recurso llamado', f)
        r = {'file': f'{destino}/{f}', 'kind': TIPOS[os.path.splitext(f)[1].lower()], 'metadata': '', 'name': f, 'userAdded': True}
        p['resources']['resources'].append({**r, **({'smoothed': False} if r['kind'] == 'image' else {'preloadAsMusic': False, 'preloadAsSound': False, 'preloadInCache': False})})
    raiz = os.path.dirname(os.path.abspath(ruta))
    imagenes = {r['name']: os.path.join(raiz, r['file']) for r in p['resources']['resources'] if r['kind'] == 'image'}
    imagenes.update({f: os.path.join(carpeta, f) for f in archivos})
    for n, e in q.get('Objetos', {}).items(): objeto(game, imagenes, n, e)
    for n, e in q.get('Dibujos', {}).items():  # animaciones nuevas en objetos que ya existen (Codice, cartas, mapa)
        o = next((o for l in [p] + p['layouts'] for o in l['objects'] if o['name'] == n and 'animations' in o), None); pide(o, 'Dibujos: no existe el objeto', n)
        for a, d in e.items(): pide(a not in {x['name'] for x in o['animations']}, 'Dibujos: ya existe', n, a); animar(o, a, d, imagenes); print('  dibujo', n, a)
    for r, origen in q.get('Copiar', {}).items():
        libre(r); padre, _, k = r.rpartition('.'); d = buscar(todas, padre)
        pide(d['type'] == 'structure' and k not in {c['name'] for c in d['children']}, 'Copiar: ya existe', r)
        variable({k: 0}); nueva = {**copy.deepcopy(buscar(todas, origen)), 'name': k}; d['children'].append(nueva)
        for b in next((c['children'] for c in nueva.get('children', []) if c['name'] == 'Bosses'), []):  # cada jefe de un nivel tiene su identificador
            for c in b['children']:
                if c['name'] == 'IdBoss': c['value'] = c['value'].replace(origen.split('.')[-1] + '_', k + '_', 1)
        print('  copia', origen, 'en', r)
    for r, x in q.get('Datos', {}).items(): libre(r + '.'); fundir(buscar(todas, r), x, r)
    for r, x in q.get('Anadir', {}).items():
        libre(r); v = buscar(todas, r); pide(v['type'] == 'array' and isinstance(x, list), 'Anadir: no es una lista:', r)
        v['children'] += [variable(y) for y in x]; print('  anade', len(x), 'a', r)
    textos = buscar(todas, 'Textos')
    for l, t in q.get('Textos', {}).items():
        pide(l in {c['name'] for c in textos['children']} - {'Activo'}, 'idioma desconocido:', l); d = buscar(todas, 'Textos.' + l)
        for k in t: pide(k not in {c['name'] for c in d['children']}, 'ya existe el texto', l + '.' + k)
        d['children'] += variable(t)['children']
    temporal, nuevos = ruta + '.tmp', os.path.join(raiz, destino)
    pide(not os.path.exists(nuevos), 'ya existe la carpeta', destino, '(el paquete esta instalado)')
    guardado = False
    try:
        if archivos: os.makedirs(nuevos)
        for f in archivos: shutil.copyfile(os.path.join(carpeta, f), os.path.join(nuevos, f))
        with open(temporal, 'w', encoding='utf-8', newline='\n') as f: f.write(json.dumps(p, indent=2, ensure_ascii=False) + '\n')
        mal = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'validar', 'validar_contenido.py'), temporal]).returncode
        if not mal and not probar: os.replace(temporal, ruta); guardado = True
    finally:
        if os.path.exists(temporal): os.remove(temporal)
        if not guardado and os.path.isdir(nuevos): shutil.rmtree(nuevos)
    if mal: fallo('los validadores han encontrado los problemas de arriba')
    print('Prueba correcta, sin guardar.' if probar else 'Instalado. Abre GDevelop y prueba el juego.')

if __name__ == '__main__':
    rutas = [a for a in sys.argv[1:] if not a.startswith('--')]
    pide(rutas, 'falta la carpeta del paquete'); instalar(rutas[0], *rutas[1:2], probar='--probar' in sys.argv)
