"""Comprueba que cada nivel (Datos.Escenarios.DB) y sus jefes estan bien montados: objeto, umbrales, jefe final, datos de
combate, animaciones, tiempo de entrada, tramos, enemigos, patrones, dialogos y musica. Ejecutar al anadir un jefe o cambiar un umbral.
Uso (desde la raiz): python3 Herramientas/validar/validar_niveles.py [proyecto.json]"""
import json, sys
p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'Astraflare.json', encoding='utf-8'))
def val(v):
    if v['type'] == 'structure': return {c['name']: val(c) for c in v.get('children', [])}
    if v['type'] == 'array': return [val(c) for c in v.get('children', [])]
    return v.get('value')
game = next(l for l in p['layouts'] if l['name'] == 'Game')
cfg = val(next(v for v in game['variables'] if v['name'] == 'ConfigGame')); datos = val(next(v for v in p['variables'] if v['name'] == 'Datos'))
obj = {o['name']: o for o in game['objects']}
grupo = {g['name']: {o['name'] for o in g['objects']} for g in game['objectsGroups']}
anims = {n: {a['name'] for a in o.get('animations', [])} for n, o in obj.items()}
errores, avisos, ids, vistos = [], [], {}, set()
pide = lambda ok, *que: ok or errores.append(' '.join(map(str, que)))
jefes, muerte, entrada = cfg['Combate']['Bosses'], cfg['Combate']['Bosses']['Muerte'], cfg['AudioCamara']['Cinematicas']['DB']['BossEntrada']
patrones = {n: d for f in cfg['Generador']['Patrones']['DB'].values() for n, d in f.items()}

proy, guiones = cfg['Combate']['Proyectiles']['DB'], jefes['Guiones']
for n, d in proy.items():
    for h in (d['Ruptura']['TipoHijo'] if d['Ruptura']['Edad'] else '', d['Emite']['Tipo']): pide(not h or h in proy, 'proyectil', n, 'suelta uno inexistente:', h)
    pide(d['Animacion'] in anims[d.get('Objeto', 'ProyectilesEnemigos')], 'proyectil', n, 'sin animacion', d['Animacion'])
for n, l in guiones['DB'].items():
    for s in l: pide(s['Tipo'] in proy, 'guion', n, 'proyectil inexistente', s['Tipo'])
for q in guiones['Pools'].values():
    for l in q.values():
        for n in l: pide(n in guiones['DB'], 'guion inexistente', n)

def jefe(n):
    """Lo que un jefe necesita en cualquier nivel."""
    v = {x['name']: val(x) for x in obj[n]['variables']}
    stats, tipo, m = v['Stats'], v['Comportamiento']['TipoIA'], v['Stats']['Movimiento']
    pide(v['Comportamiento']['Estado'] == 'Entrando', n, 'no empieza en Entrando')
    pide(m['VelocidadBase'] > 0 and m['SpawnY'] < m['PosYBase'], n, 'no puede bajar hasta PosYBase')
    if m['VelocidadBase'] > 0:
        t = (m['PosYBase'] - m['SpawnY']) / (m['VelocidadBase'] * entrada['Camara']['VelocidadEntrada']) + entrada['Camara']['Pausa'] + entrada['Camara']['TiempoAlejar']
        if t > entrada['DuracionMax']: avisos.append(f"{n}: entrada de {t:.1f} s, se corta a los {entrada['DuracionMax']} s (sube VelocidadBase o DuracionMax)")
    pool = jefes['PoolAtaques'].get(tipo, {}); pool = list(pool.values()) if isinstance(pool, dict) else pool
    pide(pool, n, 'sin PoolAtaques para', tipo)
    for a in pool: pide(a in stats['Ataques'], n, 'ataque del pool sin datos:', a)
    clave = stats['General']['Clave']; d = muerte['Jefes'].get(clave, {})
    for a in [d.get('Animacion', muerte['AnimacionDefecto'])] + ([d['PreAnimacion']] if 'PreAnimacion' in d else []): pide(a in anims[n], n, 'sin animacion de muerte', a)
    for i, x in enumerate(d.get('Pre', {}).get('Etapas', [])): pide(x['Duracion'] > 0 and (not x['Anim'] or x['Anim'] in anims[n]) and (not x['Cantidad'] or proy.get(x['Estallido'], {}).get('Inofensivo')), n, 'etapa de derrota', i, 'mal montada')
    f = jefes['Fases'].get(tipo, {})
    for k in ('F1', 'F2', 'F3') if f else ():  # cada estado visual existe en cada fase
        for a in ['Idle', 'Ataque'] + ['Preparar'] * ('Preparar' in f) + ['Golpe'] * ('Golpe' in f) + ['Cambio'] * ('Transicion' in f[k]) + sorted(set(f.get('Posturas', {}).values())): pide(a + f[k]['Sufijo'] in anims[n], n, 'sin animacion', a + f[k]['Sufijo'])
        if 'Transicion' in f[k]: pide(f[k]['Transicion']['Ataque'] in stats['Ataques'], n, 'transicion a un ataque inexistente')
    if 'Final' in f: pide(f['Final']['Ataque'] in stats['Ataques'], n, 'secuencia final inexistente')
    for a, x in stats['Ataques'].items():
        if isinstance(x, dict) and x.get('Primitiva') == 'Guion':
            for k in range(x['FaseMin'], 4): pide(guiones['Pools'].get(x['Guiones'], {}).get(f'F{k}'), n, a, 'sin guiones en la fase', k)
        for c in ('Tipo', 'TipoB', 'TipoProyectil'):
            if isinstance(x, dict) and x.get(c): pide(x[c] in proy, n, a, 'proyectil inexistente', x[c])
    pide(n in anims['IconoBossMarcador'], n, 'sin icono en IconoBossMarcador')

for nivel, e in datos['Escenarios']['DB'].items():
    bs, tr = e['Bosses'], e['Tiers']
    if not bs and not tr: continue
    dist = [t['DistanciaUmbral'] for t in tr]
    pide(dist and dist[0] == 0 and dist == sorted(set(dist)), nivel, 'tramos: deben empezar en 0 y subir', dist)
    umbral = [b['PuntuacionUmbral'] for b in bs]
    pide(umbral == sorted(set(umbral)), nivel, 'jefes: umbrales repetidos o desordenados', umbral)
    pide([b['EsFinal'] for b in bs] == [0] * (len(bs) - 1) + [1] * bool(bs), nivel, 'jefes: solo el ultimo lleva EsFinal = 1')
    if bs and umbral[-1] <= dist[-1]: avisos.append(f'{nivel}: el jefe final ({umbral[-1]}) llega antes del ultimo tramo ({dist[-1]}), que no se jugara')
    for b in bs:
        n = b['NombreBoss']; pide(b['IdBoss'] not in ids, 'IdBoss repetido', b['IdBoss'], nivel, ids.get(b['IdBoss'])); ids[b['IdBoss']] = nivel
        pide(b['Vida'] > 0, nivel, n, 'sin vida')
        for d in ('DialogoAntes', 'DialogoDespues'): pide(not b[d] or b[d] in datos['Dialogos']['DB'], nivel, n, d, 'no existe:', b[d])
        if n not in obj or n not in grupo['Grp_Bosses']: errores.append(f'{nivel}: el jefe {n} no existe o no esta en Grp_Bosses'); continue
        if n not in vistos: vistos.add(n); jefe(n)
    def enemigo(n, de): pide(n in grupo['Grp_Enemigos'] and n in cfg['Combate']['Enemigos']['DB'], nivel, de, 'enemigo sin objeto, grupo o datos:', n)
    for x in e['Enemigos']: enemigo(x['NombreObjeto'], 'Enemigos')
    for x in e['Patrones']:
        if not x['Peso']: continue  # sin peso no sale nunca
        if x['NombrePatron'] not in patrones: errores.append(f"{nivel}: patron inexistente {x['NombrePatron']}"); continue
        for m in patrones[x['NombrePatron']]['Miembros']: enemigo(m['Enemigo'], x['NombrePatron'])
    for i, t in enumerate(tr):
        hay = lambda l: any(x['TierMinimo'] <= i <= x['TierMaximo'] for x in l)
        if not (t['ProbabilidadEnemigo'] > 0 and hay(e['Enemigos'])) and not (t['ProbabilidadPatron'] > 0 and hay(e['Patrones'])): avisos.append(f'{nivel}: tramo {i} sin enemigos')
for a in avisos: print('AVISO', a)
print('\n'.join(errores) or f'OK ({len(ids)} jefes en niveles)')
sys.exit(bool(errores))
