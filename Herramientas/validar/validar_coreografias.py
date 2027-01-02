"""Comprueba coreografias de jefe, balas con Tramos y elementos (Arquitectura, "Coreografias (r90)"). Uso: python3 Herramientas/validar/validar_coreografias.py [proyecto.json]"""
import json, os, sys
p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Astraflare.json'), encoding='utf-8'))
def val(v): return {c['name']: val(c) for c in v.get('children', [])} if v['type'] == 'structure' else [val(c) for c in v.get('children', [])] if v['type'] == 'array' else v['value']
g = next(l for l in p['layouts'] if l['name'] == 'Game'); C = next(val(v) for v in g['variables'] if v['name'] == 'ConfigGame')['Combate']
obj = {o['name']: o for o in g['objects']}; balas, db, K = C['Proyectiles']['DB'], C['Enemigos']['DB'], C['Bosses']['Coreografias']; err = []
pide = lambda ok, *que: ok or err.append(' '.join(map(str, que)))
anim = lambda o: {a['name'] for a in obj[o].get('animations', [])}
from esquema import campos, revisar
E, guion = campos(p), set(C['Enemigos']['Guiones'])
def coreo(d, n, o, ataque):
    L = K['DB'][n]; ids = {q.get('Id') for q in L}
    for i, q in enumerate(L):
        e = f'{d} {n} paso {i}'; revisar(E, 'paso', q, e, balas, guion, err)
        pide(q.get('Dur', 0) > 0, e, 'sin Dur'); pide(not q.get('Anim') or anim(o) & {q['Anim'], q['Anim'] + '_F2', q['Anim'] + '_F3'}, e, 'animacion', q.get('Anim'), 'no existe en', o)
        pide(not q.get('Si') or i == 0, e, 'Si solo vale en el primer paso')
        for a in [q.get('A')] + [c.get('A') for c in ([q['Corta']] if isinstance(q.get('Corta'), dict) else q.get('Corta', []))]: pide(not a or a in ids, e, 'salta a', a, 'y ningun paso lo lleva en Id')
        pide(q.get('Mov') not in ('Orbita', 'Pendulo', 'Martillo') or q.get(q['Mov']), e, 'falta la ficha', q.get('Mov')); pide(q.get('Mov') not in ('Rastro', 'Perseguir') or q.get('Vel'), e, 'falta Vel')
        n_ = sum(s.get('Cant', 1) * s.get('N', 1) for s in q.get('D', []) if balas.get(s['Tipo'], balas.get(s['Tipo'] + 'D', {})).get('Inofensivo') != 1); pide(n_ <= E['limites']['balasPaso'], e, 'suelta', n_, 'balas')
usadas = set()
def marcha(o, M): # Marcha Coreo: un pool que se repite entre ataques
    return [(f, m['Coreo']) for f, m in M.items() if isinstance(m, dict) and m.get('Tipo') == 'Coreo']
for o in obj:
    Z = next((val(v) for v in obj[o].get('variables', []) if v['name'] == 'Stats'), {}); A = Z.get('Ataques', {}) if isinstance(Z, dict) else {}
    for f, c in marcha(o, (Z.get('Movimiento') or {}).get('Marcha') or {} if isinstance(A, dict) and isinstance(Z.get('Movimiento'), dict) else {}):
        pide(K['Pools'].get(c, {}).get(f), o, 'Marcha', f, 'Coreo', c, 'no existe')
        for n in K['Pools'].get(c, {}).get(f, []): usadas.add(n); coreo(f'{o} Marcha', n, o, {})
    for a, q in A.items() if isinstance(A, dict) else ():
        if not isinstance(q, dict) or q.get('Primitiva') != 'Coreografia': continue
        pool = K['Pools'].get(q.get('Coreo')); pide(pool, o, a, 'Coreo', q.get('Coreo'), 'no existe')
        for f in ('F1', 'F2', 'F3') if pool else ():
            pide(pool.get(f), o, a, 'sin lista en', f)
            for n in pool.get(f, []):
                usadas.add(n)
                if n in K['DB']: coreo(f'{o} {a}', n, o, q)
                else: pide(0, o, a, n, 'no existe')
pide(not (z := set(K['DB']) - usadas), 'coreografias sin usar', *sorted(z))
for t, b in balas.items():
    T = b.get('Tramos', []); pide([x.get('T', 0) for x in T] == sorted(x.get('T', 0) for x in T), t, 'Tramos sin ordenar por T')
    for x in T: revisar(E, 'tramo', x, f'{t} Tramos', balas, guion, err)
    pide('Elemento' not in b or b['Elemento'] in C['Jugador']['Elementos'], t, 'Elemento sin entrada en Jugador.Elementos'); pide(0 <= b.get('Fisico', 0) <= 1, t, 'Fisico fuera de 0..1')
for n, e in db.items(): pide(e.get('Categoria') in ('Basico', 'Defensivo', 'Elite', 'Ofensivo'), n, 'Categoria', e.get('Categoria'), ': con otra nace sin vida')
print('\n'.join('ERROR ' + x for x in dict.fromkeys(err)) or f'OK ({len(K["DB"])} coreografias, {sum("Tramos" in b for b in balas.values())} balas con tramos)'); sys.exit(bool(err))
