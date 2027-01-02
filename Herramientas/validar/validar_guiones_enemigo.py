"""Comprueba los enemigos por guion, las sinergias, las ayudas y los peligros de nivel (Arquitectura, "Enemigo por guion (r89)"). Uso: python3 Herramientas/validar/validar_guiones_enemigo.py [proyecto.json]"""
import json, os, sys
p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Astraflare.json'), encoding='utf-8'))
def val(v): return {c['name']: val(c) for c in v.get('children', [])} if v['type'] == 'structure' else [val(c) for c in v.get('children', [])] if v['type'] == 'array' else v['value']
g = next(l for l in p['layouts'] if l['name'] == 'Game'); S = {v['name']: val(v) for v in g['variables'] if v['name'] == 'ConfigGame'}; D = next(val(v) for v in p['variables'] if v['name'] == 'Datos')
obj = {o['name']: o for o in g['objects']}; C = S['ConfigGame']['Combate']; balas, db, guiones = C['Proyectiles']['DB'], C['Enemigos']['DB'], C['Enemigos']['Guiones']
grupo = {x['name'] for q in g['objectsGroups'] if q['name'] == 'IA_Guion' for x in q['objects']}; err = []
if set(guiones) != grupo: err.append(f'IA_Guion y Guiones no coinciden: {sorted(set(guiones) ^ grupo)}')
def bala(donde, t, visto=()):
    if t not in balas: return err.append(f'{donde}: proyectil {t} no existe')
    b = balas[t]
    if t in visto: return err.append(f'{donde}: {t} se crea a si mismo sin fin')
    for h in (b.get('Ruptura', {}).get('TipoHijo'), b.get('Emite', {}).get('Tipo')):
        if h: bala(donde, h, (*visto, t))
SIN = C['Sinergias']['DB']; elementos = {r['Con'] for r in SIN.values()}
for n in sorted(set(guiones) & set(obj)):
    G = guiones[n]; V = {v['name']: val(v) for v in obj[n]['variables']}; campos = V['Stats']['Guion']['P']; an = {a['name'] for a in obj[n]['animations']}; res = db.get(n, {}).get('Resistencia', {}); usados = set()
    if db.get(n, {}).get('TipoIA') != 'Guion': err.append(f'{n}: TipoIA debe ser "Guion" en Enemigos.DB')
    if not G['Pasos'] or not 0 <= G['Bucle'] < len(G['Pasos']): err.append(f'{n}: Bucle fuera de Pasos')
    if 'Dead' not in an: err.append(f'{n}: falta la animacion Dead')
    for i, paso in enumerate(G['Pasos'] + [q for r in SIN.values() for q in r.get('Ordenes', {}).get(n, [])]):
        for q in (paso, paso.get('Elite', {})):
            d = f'{n} paso {i}'
            for k, x in q.items():
                if k == 'Elite': continue
                if k not in campos: err.append(f'{d}: campo desconocido {k}')
                elif isinstance(x, str) != isinstance(campos[k], str): err.append(f'{d}: {k} tiene el tipo equivocado')
            if q.get('Mov', '') not in ('', 'Ir', 'Recto', 'Seguir', 'Salto', 'Orbita', 'Cadena'): err.append(f'{d}: Mov {q["Mov"]}')
            if q.get('Ref', '') not in ('', 'Jugador', 'Propio', 'Previo', 'Grupo'): err.append(f'{d}: Ref {q["Ref"]}')
            if q.get('Anim', 'Idle') not in an: err.append(f'{d}: animacion {q["Anim"]} no existe')
            for t in filter(None, (q.get('Tipo'), q.get('TipoB'))): [bala(d, x) for x in ([t[:-1] + 'D', t[:-1] + 'I'] if t.endswith('*') else [t])]
            if q.get('Busca') and q['Busca'] not in elementos: err.append(f'{d}: Busca {q["Busca"]}, que no provoca ninguna sinergia')
            if q.get('Crear') and q['Crear'] not in grupo: err.append(f'{d}: crea {q["Crear"]}, que no es IA_Guion')
        if paso.get('Dur', 1) == 0 and paso.get('Mov') != 'Ir': err.append(f'{n} paso {i}: Dur 0 solo vale con Mov Ir')
        usados.add(paso.get('Est', 'Activo'))
    for e in set(res) - usados - {'Solo'}: err.append(f'{n}: Resistencia.{e} no la usa ningun paso')
for k, r in SIN.items():
    d = f'sinergia {k}'
    if r['Max'] < 1 or r['Cada'] <= 0 or not (r.get('Cambia') or r.get('Ordenes')): err.append(f'{d}: sin limite (Max, Cada) o sin nada que cambiar')
    if not any(b.get('Elemento') == r['Con'] for b in balas.values()): err.append(f'{d}: ninguna bala lleva Elemento {r["Con"]}')
    for a, b in r.get('Cambia', {}).items():
        bala(d, a); bala(d, b)
        if not balas.get(a, {}).get('Elemento'): err.append(f'{d}: {a} no tiene Elemento, asi que nunca reacciona')
    for a, L in r.get('Ordenes', {}).items():
        if a not in grupo: err.append(f'{d}: {a} no es IA_Guion')
        if not L[-1].get('Muere'): err.append(f'{d}: las ordenes de {a} no acaban en Muere')
hadas = C['Colectables']['DB']['Espiritu']['Variantes']; efectos = next(val(v) for v in g['variables'] if v['name'] == 'Temporal')['Jugador']['Efectos']
for k, h in hadas.items():
    if h['Efecto'] not in efectos or h['Anim'] not in {a['name'] for a in obj['Espiritu']['animations']}: err.append(f'hada {k}: Efecto o Anim no existe')
    if set(h) != set(next(iter(hadas.values()))): err.append(f'hada {k}: le faltan o sobran campos')
for n, e in D['Escenarios']['DB'].items():
    for k in e.get('Sinergias', {}):
        if k not in SIN: err.append(f'{n}: sinergia {k} no existe')
    for k in e.get('Espiritus', {}):
        if k not in hadas: err.append(f'{n}: hada {k} no existe')
    for i, q in enumerate(e.get('Peligros', [])):
        bala(f'{n} peligro {i}', q['Tipo'])
        if q['Cada'] <= 0 or q['Donde'] not in ('Azar', 'Jugador', 'Fijo'): err.append(f'{n} peligro {i}: Cada o Donde no valen')
print('\n'.join('ERROR ' + x for x in err) or f'OK ({len(guiones)} enemigos por guion, {len(SIN)} sinergias)'); sys.exit(bool(err))
