"""Comprueba los enemigos por guion y los peligros de nivel (Arquitectura, "Enemigo por guion (r89)"). Uso: python3 Herramientas/validar_guiones_enemigo.py [proyecto.json]"""
import json, os, sys
p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Astraflare.json'), encoding='utf-8'))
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
for n in sorted(set(guiones) & set(obj)):
    G = guiones[n]; V = {v['name']: val(v) for v in obj[n]['variables']}; campos = V['Stats']['Guion']['P']; an = {a['name'] for a in obj[n]['animations']}; res = db.get(n, {}).get('Resistencia', {}); usados = set()
    if db.get(n, {}).get('TipoIA') != 'Guion': err.append(f'{n}: TipoIA debe ser "Guion" en Enemigos.DB')
    if not G['Pasos'] or not 0 <= G['Bucle'] < len(G['Pasos']): err.append(f'{n}: Bucle fuera de Pasos')
    if 'Dead' not in an: err.append(f'{n}: falta la animacion Dead')
    for i, paso in enumerate(G['Pasos']):
        for q in (paso, paso.get('Elite', {})):
            d = f'{n} paso {i}'
            for k, x in q.items():
                if k == 'Elite': continue
                if k not in campos: err.append(f'{d}: campo desconocido {k}')
                elif isinstance(x, str) != isinstance(campos[k], str): err.append(f'{d}: {k} tiene el tipo equivocado')
            if q.get('Mov', '') not in ('', 'Ir', 'Recto', 'Seguir', 'Salto', 'Orbita', 'Cadena'): err.append(f'{d}: Mov {q["Mov"]}')
            if q.get('Ref', '') not in ('', 'Jugador', 'Propio', 'Previo'): err.append(f'{d}: Ref {q["Ref"]}')
            if q.get('Anim', 'Idle') not in an: err.append(f'{d}: animacion {q["Anim"]} no existe')
            if q.get('Tipo'): bala(d, q['Tipo'])
            if q.get('Crear') and q['Crear'] not in grupo: err.append(f'{d}: crea {q["Crear"]}, que no es IA_Guion')
        if paso.get('Dur', 1) == 0 and paso.get('Mov') != 'Ir': err.append(f'{n} paso {i}: Dur 0 solo vale con Mov Ir')
        usados.add(paso.get('Est', 'Activo'))
    for e in set(res) - usados - {'Solo'}: err.append(f'{n}: Resistencia.{e} no la usa ningun paso')
for n, e in D['Escenarios']['DB'].items():
    for i, q in enumerate(e.get('Peligros', [])):
        bala(f'{n} peligro {i}', q['Tipo'])
        if q['Cada'] <= 0 or q['Donde'] not in ('Azar', 'Jugador', 'Fijo'): err.append(f'{n} peligro {i}: Cada o Donde no valen')
print('\n'.join('ERROR ' + x for x in err) or f'OK ({len(guiones)} enemigos por guion)'); sys.exit(bool(err))
