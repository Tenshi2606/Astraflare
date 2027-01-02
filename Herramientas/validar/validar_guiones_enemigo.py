"""Comprueba los enemigos por guion, las maniobras, las ayudas y los peligros de nivel (Arquitectura, "Enemigo por guion (r89)"). Uso: python3 Herramientas/validar/validar_guiones_enemigo.py [proyecto.json]"""
import json, os, sys
p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Astraflare.json'), encoding='utf-8'))
def val(v): return {c['name']: val(c) for c in v.get('children', [])} if v['type'] == 'structure' else [val(c) for c in v.get('children', [])] if v['type'] == 'array' else v['value']
g = next(l for l in p['layouts'] if l['name'] == 'Game'); S = {v['name']: val(v) for v in g['variables'] if v['name'] == 'ConfigGame'}; D = next(val(v) for v in p['variables'] if v['name'] == 'Datos')
obj = {o['name']: o for o in g['objects']}; C = S['ConfigGame']['Combate']; balas, db, guiones = C['Proyectiles']['DB'], C['Enemigos']['DB'], C['Enemigos']['Guiones']
grupo = {x['name'] for q in g['objectsGroups'] if q['name'] == 'IA_Guion' for x in q['objects']}; err = []
grupo = {n for n in grupo if n in guiones or db.get(n, {}).get('TipoIA', 'Compuesto') == 'Guion'} # los enemigos a medida (Enemigo_Plantilla) solo van por pasos dentro de un mod
if set(guiones) != grupo: err.append(f'IA_Guion y Guiones no coinciden: {sorted(set(guiones) ^ grupo)}')
def bala(donde, t, visto=()):
    if t not in balas: return err.append(f'{donde}: proyectil {t} no existe')
    b = balas[t]
    if t in visto: return err.append(f'{donde}: {t} se crea a si mismo sin fin')
    for h in (b.get('Ruptura', {}).get('TipoHijo'), b.get('Emite', {}).get('Tipo')):
        if h: bala(donde, h, (*visto, t))
from esquema import campos as lista, revisar
E, MAN = lista(p), C['Maniobras']['DB']; suelto = {k: [] for k in guiones} # pasos que llegan de fuera del guion
for n, G in guiones.items(): suelto[n] += [q for L in G.get('Ordenes', {}).values() for q in L]
for r_ in MAN.values():
    for o, L in ((r_['A'], r_['PasosA'] + r_.get('CorteA', [])), (r_['B'], r_['PasosB'] + r_.get('CorteB', [])), (r_.get('Hijos', {}).get('Objeto'), r_.get('Hijos', {}).get('Pasos', []) + r_.get('Hijos', {}).get('Corte', []))):
        if o in suelto: suelto[o] += L
        elif o: err.append(f'maniobra: {o} no es IA_Guion')
for n in sorted(set(guiones) & set(obj)):
    G = guiones[n]; V = {v['name']: val(v) for v in obj[n]['variables']}; campos = V['Stats']['Guion']['P']; an = {a['name'] for a in obj[n]['animations']}; res = db.get(n, {}).get('Resistencia', {}); usados = set()
    if db.get(n, {}).get('TipoIA') != 'Guion': err.append(f'{n}: TipoIA debe ser "Guion" en Enemigos.DB')
    if not G['Pasos'] or not 0 <= G['Bucle'] < len(G['Pasos']): err.append(f'{n}: Bucle fuera de Pasos')
    if 'Dead' not in an: err.append(f'{n}: falta la animacion Dead')
    if set(campos) != set(E['guion']): err.append(f'{n}: Stats.Guion.P y Modulo_Esquema no coinciden: {sorted(set(campos) ^ set(E["guion"]))}')
    for i, paso in enumerate(G['Pasos'] + suelto[n]):
        d = f'{n} paso {i}'; revisar(E, 'guion', paso, d, balas, grupo, err)
        for q in (paso, paso.get('Elite', {})):
            if q.get('Anim', 'Idle') not in an: err.append(f'{d}: animacion {q["Anim"]} no existe')
            for x in filter(None, (q.get('Tipo'), q.get('TipoC'), q.get('TipoR'))): [bala(d, y) for y in ([x[:-1] + 'D', x[:-1] + 'I'] if x.endswith('*') else [x])]
            if q.get('Ordena') and not any(q['Ordena'] in guiones[h].get('Ordenes', {}) for h in {z.get('Crear') for z in G['Pasos']} - {None, ''}): err.append(f'{d}: Ordena {q["Ordena"]}, que no conoce ningun hijo suyo')
        if i < len(G['Pasos']) and paso.get('Corta') and not 0 <= paso.get('CortaA', 0) < len(G['Pasos']): err.append(f'{d}: CortaA sale de la lista')
        if paso.get('Dur', 1) == 0 and paso.get('Mov') != 'Ir': err.append(f'{n} paso {i}: Dur 0 solo vale con Mov Ir')
        usados.add(paso.get('Est', 'Activo'))
    for e in set(res) - usados - {'Solo'}: err.append(f'{n}: Resistencia.{e} no la usa ningun paso')
for k, r in MAN.items():
    d = f'maniobra {k}'
    if r['A'] == r['B'] or r['Dura'] <= 0: err.append(f'{d}: A y B distintos y Dura mayor que 0')
    if sum(q.get('Dur', 1) for q in r['PasosB']) > r['Dura'] + 2: err.append(f'{d}: los pasos de B duran mas que Dura')
    if r.get('Cerca'): bala(d, r['Cerca']['Tipo'])
    if r.get('Hijos') and not r['Hijos']['Pasos'][-1].get('Muere'): err.append(f'{d}: los pasos de los hijos no acaban en Muere')
hadas = C['Colectables']['DB']['Espiritu']['Variantes']; efectos = next(val(v) for v in g['variables'] if v['name'] == 'Temporal')['Jugador']['Efectos']
for k, h in hadas.items():
    if h['Efecto'] not in efectos or h['Anim'] not in {a['name'] for a in obj['Espiritu']['animations']}: err.append(f'espiritu {k}: Efecto o Anim no existe')
    if set(h) - {'Cuerpo', 'Condicion'} != set(next(iter(hadas.values()))) - {'Cuerpo', 'Condicion'}: err.append(f'espiritu {k}: le faltan o sobran campos')
    if not h['Entradas'] or set(h['Entradas']) - {'Arriba', 'Abajo', 'Lados', 'Diagonal', 'DiagonalAbajo'} or min(h['Entradas'].values()) <= 0: err.append(f'espiritu {k}: Entradas')
    if h['Perfil'] not in ('Nado', 'Pulso', 'Nervio', 'Hoja') or h['Permanencia']['Tipo'] not in ('Vuelta', 'Flota', 'Quiebros', 'Hoja') or h['Salida']['Tipo'] not in ('Coletazo', 'Disparo', 'Sube', 'Posa'): err.append(f'espiritu {k}: Perfil, Permanencia o Salida')
    if h['Velocidad'] <= 0 or h['Permanencia']['Tiempo'] <= 0 or h['Salida']['Tiempo'] <= 0 or not 0 < h['Cada']['Min'] <= h['Cada']['Max'] or h['Permanencia']['Tipo'] != 'Hoja' and h['Permanencia']['Radio'] < 125: err.append(f'espiritu {k}: tiempos, Cada o Radio (minimo 125)')
    for i in range(1, h.get('Cuerpo', {}).get('N', 0) + 1):
        if f"{h['Anim']}_{i}" not in {a['name'] for a in obj['EspirituCuerpo']['animations']}: err.append(f'espiritu {k}: EspirituCuerpo no tiene {h["Anim"]}_{i}')
for n, e in D['Escenarios']['DB'].items():
    for k in e.get('Maniobras', {}):
        if k not in MAN: err.append(f'{n}: maniobra {k} no existe')
    for k in e.get('Espiritus', {}):
        if k not in hadas: err.append(f'{n}: espiritu {k} no existe')
    for i, q in enumerate(e.get('Peligros', [])):
        bala(f'{n} peligro {i}', q['Tipo'])
        if q['Cada'] <= 0 or q['Donde'] not in ('Azar', 'Jugador', 'Fijo'): err.append(f'{n} peligro {i}: Cada o Donde no valen')
print('\n'.join('ERROR ' + x for x in err) or f'OK ({len(guiones)} enemigos por guion, {len(MAN)} maniobras)'); sys.exit(bool(err))
