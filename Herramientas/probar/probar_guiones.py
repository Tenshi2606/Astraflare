"""Comprueba sin abrir el juego que cada guion de ataque (ConfigGame.Combate.Bosses.Guiones) se puede esquivar: simula sus
proyectiles con los datos del proyecto y busca un camino seguro para el jugador en una rejilla. No sustituye a jugarlo.
Uso (desde la raiz): python3 Herramientas/probar/probar_guiones.py [proyecto.json]"""
import json, math, sys
import numpy as np
p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'Astraflare.json', encoding='utf-8'))
def val(v):
    if v['type'] == 'structure': return {c['name']: val(c) for c in v['children']}
    if v['type'] == 'array': return [val(c) for c in v['children']]
    return v['value']
G = next(l for l in p['layouts'] if l['name'] == 'Game'); C = val(next(v for v in G['variables'] if v['name'] == 'ConfigGame'))['Combate']
O = {o['name']: o for o in G['objects']}; DB = C['Proyectiles']['DB']; GU = C['Bosses']['Guiones']
caja = {}
for a in O['ProyectilesEnemigos']['animations'] + O['MarcasProyectil']['animations']:
    s = a['directions'][0]['sprites'][0]; q = [(m['x'] - s['originPoint']['x'], m['y'] - s['originPoint']['y']) for c in s['customCollisionMask'] for m in c]
    caja[a['name']] = [min(x for x, _ in q), max(x for x, _ in q), min(y for _, y in q), max(y for _, y in q)]
PASO, DT, RADIO, VEL = 20, .05, 20, 420   # jugador: medio lado de su caja de golpe con margen y poco mas de la mitad de su velocidad maxima (750)
xs, ys = np.meshgrid(np.arange(40, 681, PASO), np.arange(80, 1221, PASO), indexing='ij')
def simular(pasos, escala, jug, jefe=(360, 290), espejo=1):
    vivos, t, cola, hueco = [], 0, [], None
    for i, s in enumerate(pasos):
        t += s['Espera'] / escala; x, y = 360 + espejo * s['X'], s['Y']
        if s['Base'] == 'Jefe': x, y = jefe[0] + espejo * s['X'], jefe[1] + s['Y']
        ang = 90 + espejo * (s['Angulo'] - 90)
        if s['Apuntar']: ang = math.degrees(math.atan2(jug[1] - y, jug[0] - x))
        if s['Fila'] > 1: hueco = 4 if hueco is None else max(1, min(s['Fila'] - 2, hueco + (3 if hueco < 4 else -3)))   # peor caso: el hueco salta lo maximo
        for r in range(int(s['Fila'])):
            if not s['Hueco'] or abs(r - hueco) >= s['Hueco']: cola.append((t, s['Tipo'], x + (r - (s['Fila'] - 1) / 2) * s['Separacion'], y, ang, s['Cantidad'], s['Cono']))
    fin = t + 2.5; alc = np.zeros(xs.shape, bool); alc[np.unravel_index(np.argmin((xs - jug[0]) ** 2 + (ys - jug[1]) ** 2), xs.shape)] = True; minimo = 1; libre = 1
    pasos_mov = 0; t = 0
    while t < fin:
        for c in [c for c in cola if c[0] <= t]:
            cola.remove(c); _, tipo, x, y, a, n, cono = c; sep = 360 / n if cono >= 360 else cono / max(n - 1, 1)
            for k in range(int(n)): vivos.append([tipo, x, y, a + (k - (n - 1) / 2) * sep, 0, DB[tipo]['Velocidad']])
        malo = np.hypot(xs - jefe[0], ys - jefe[1]) < 100 + RADIO; sig = []
        for v in vivos:
            d = DB[v[0]]; v[4] += DT; v[5] = max(0, v[5] + d['Aceleracion'] * DT); v[1] += math.cos(math.radians(v[3])) * v[5] * DT; v[2] += math.sin(math.radians(v[3])) * v[5] * DT
            if d['Giro']: v[3] = math.degrees(math.atan2(jug[1] - v[2], jug[0] - v[1]))
            r = d['Ruptura']
            if r['Edad'] and v[4] >= r['Edad']:
                cola.append((t, r['TipoHijo'], v[1], v[2], math.degrees(math.atan2(jug[1] - v[2], jug[0] - v[1])) if r['Apuntado'] else v[3], r['Cantidad'], r['Cono'])); continue
            if (d['VidaUtil'] and v[4] > d['VidaUtil']) or not (-100 <= v[1] <= 820 and -200 <= v[2] <= 1400): continue
            sig.append(v)
            if d['Inofensivo']: continue
            b = [k * d['Escala'] for k in caja[d['Animacion']]]; g = math.radians(v[3] - 90); dx, dy = xs - v[1], ys - v[2]; lx, ly = dx * math.cos(g) + dy * math.sin(g), -dx * math.sin(g) + dy * math.cos(g)
            malo |= (lx > b[0] - RADIO) & (lx < b[1] + RADIO) & (ly > b[2] - RADIO) & (ly < b[3] + RADIO)
        vivos = sig; pasos_mov += VEL * DT / PASO
        while pasos_mov >= 1:
            q = alc.copy(); q[1:] |= alc[:-1]; q[:-1] |= alc[1:]; q[:, 1:] |= alc[:, :-1]; q[:, :-1] |= alc[:, 1:]; alc = q; pasos_mov -= 1
        alc &= ~malo; libre = min(libre, 1 - malo.mean())
        if not alc.any(): return t, libre
        t += DT
    return None, libre
errores = []
ef = val(next(v for v in O['Matriarca_Naturaleza']['variables'] if v['name'] == 'Stats'))['Ataques']['EscalaFase']
for pool, fases in GU['Pools'].items():
    for i, f in enumerate(('F1', 'F2', 'F3')):
        for g in fases.get(f, []):
            peor = 1
            for jug in ((360, 1000), (120, 900), (600, 700)):
                for e in (1, -1):
                    t, l = simular(GU['DB'][g], 1 + ef * i, jug, espejo=e); peor = min(peor, l)
                    if t is not None: errores.append(f'{pool} {f} {g}: sin salida a los {t:.1f} s desde {jug} (espejo {e})')
            if '-v' in sys.argv: print(pool, f, g, f'pantalla libre minima {peor:.0%}')
print('\n'.join(errores) or f"OK ({len(GU['DB'])} guiones con salida)")
sys.exit(bool(errores))
