"""Comprueba coreografias de jefe, balas con Tramos y elementos (Arquitectura, "Coreografias (r90)"). Uso: python3 Herramientas/validar/validar_coreografias.py [proyecto.json]"""
import json, os, sys
p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Astraflare.json'), encoding='utf-8'))
def val(v): return {c['name']: val(c) for c in v.get('children', [])} if v['type'] == 'structure' else [val(c) for c in v.get('children', [])] if v['type'] == 'array' else v['value']
g = next(l for l in p['layouts'] if l['name'] == 'Game'); C = next(val(v) for v in g['variables'] if v['name'] == 'ConfigGame')['Combate']
obj = {o['name']: o for o in g['objects']}; balas, db, K = C['Proyectiles']['DB'], C['Enemigos']['DB'], C['Bosses']['Coreografias']; err = []
pide = lambda ok, *que: ok or err.append(' '.join(map(str, que)))
anim = lambda o: {a['name'] for a in obj[o].get('animations', [])}
CAMPOS = {
    'paso': 'Dur Mov X Y Ref Arco Perfil Ang Mira Vueltas Lateral Orbita Vel Gira Frena Anim Golpe Garra Coraza Vibra Flash Temblor Son Fija ZonaEn Abre Libre Espejo Traza G1 G2 D Nodos Cuenta',
    'disparo': 'T De X Y VX VY Tipo Ang Apunta Rel Giro Cant Cono Hueco HAng N Cada Vel VelN Corona Arco Fuera Salta Hasta HastaRef En Alza I Dano Mas Giros',
    'garra': 'X Y A E Ref Orb Perfil Dur Curva Tiembla Abre', 'tramo': 'T Vel En Giro GiroFin Gira Apunta Arma Rebota'}
def campos(donde, x, clase): pide(not (z := set(x) - set(CAMPOS[clase].split())), donde, 'campo desconocido', *sorted(z))
def coreo(d, n, o, ataque):
    for i, q in enumerate(K['DB'][n]):
        e = f'{d} {n} paso {i}'
        campos(e, q, 'paso'); pide(q.get('Dur', 0) > 0, e, 'sin Dur'); pide(not q.get('Anim') or anim(o) & {q['Anim'], q['Anim'] + '_F2', q['Anim'] + '_F3'}, e, 'animacion', q.get('Anim'), 'no existe en', o)
        pide(q.get('Mov', '') in ('', 'Ir', 'Ruta', 'Perseguir', 'Orbita'), e, 'Mov', q.get('Mov')); pide(q.get('Ref', '') in ('', 'Jugador', 'Propio', 'Zona'), e, 'Ref', q.get('Ref'))
        for k in ('G1', 'G2'): campos(f'{e} {k}', q.get(k, {}), 'garra'); pide(q.get(k, {}).get('Ref', '') in ('', 'Zona', 'Jugador', 'Borde'), e, k, 'Ref')
        for s in q.get('D', []):
            campos(e, s, 'disparo'); pide(s.get('De', 'Nucleo') in ('Nucleo', 'G1', 'G2', 'Zona', 'ZonaY', 'Pantalla', 'Jugador', 'Nodos'), e, 'De', s.get('De'))
            for t in ([s['Tipo'] + 'D', s['Tipo'] + 'I'] if s.get('Giros') else [s['Tipo']]): pide(t in balas, e, 'proyectil', t, 'no existe')
        c = q.get('Nodos', {}).get('Crear')
        if c: pide(c in obj and c in db, e, 'nodo', c, 'sin objeto o sin Enemigos.DB')
usadas = set()
for o in obj:
    A = next((val(v) for v in obj[o].get('variables', []) if v['name'] == 'Stats'), {}).get('Ataques', {})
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
    for x in T: campos(f'{t} Tramos', x, 'tramo')
    pide('Elemento' not in b or b['Elemento'] in C['Jugador']['Elementos'], t, 'Elemento sin entrada en Jugador.Elementos'); pide(0 <= b.get('Fisico', 0) <= 1, t, 'Fisico fuera de 0..1')
for n, e in db.items(): pide(e.get('Categoria') in ('Basico', 'Defensivo', 'Elite', 'Ofensivo'), n, 'Categoria', e.get('Categoria'), ': con otra nace sin vida')
print('\n'.join('ERROR ' + x for x in dict.fromkeys(err)) or f'OK ({len(K["DB"])} coreografias, {sum("Tramos" in b for b in balas.values())} balas con tramos)'); sys.exit(bool(err))
