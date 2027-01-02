"""Lista unica de campos de pasos, guiones y tramos: se lee de gdjs.projectFireEsquema (Modulo_Esquema), la misma que usan el juego y el creador de mods. La importan los validadores."""
import json
def campos(p):
    t = next(e for h in p['externalEvents'] if h['name'] == 'Modulo_Esquema' for e in h['events'][0]['events'] if e['type'].endswith('JsCode'))['inlineCode']; t = t if isinstance(t, str) else '\n'.join(t)
    i = t.index('const CAMPOS = ') + 15; return json.JSONDecoder().raw_decode(t, i)[0]
num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
def revisar(E, clase, x, donde, balas, enemigos, err, extra=()):
    """Igual que revisar() del juego, campo a campo. extra = campos validos solo en ese sitio."""
    if not isinstance(x, dict): return err.append(f'{donde}: debe ser una ficha')
    for k, v in x.items():
        c, d = E[clase].get(k), f'{donde} {k}'
        if k == 'Elite' and clase == 'guion': revisar(E, clase, v, d, balas, enemigos, err, extra); continue
        if k in extra: continue
        if not c: err.append(f'{donde}: campo desconocido {k}'); continue
        t = c[0]; mal = lambda m: err.append(f'{d}: {m} ({v})')
        if t == 'num' and not (num(v) and c[1] <= v <= c[2]): mal(f'fuera de {c[1]}..{c[2]}')
        elif t == 'una' and v not in c[1]: mal('no es un valor valido')
        elif t == 'texto' and not isinstance(v, str): mal('debe ser texto')
        elif t == 'bala' and v:
            for n in [v[:-1] + 'D', v[:-1] + 'I'] if v.endswith('*') else [v + 'D', v + 'I'] if x.get('Giros') else [v]:
                if n not in balas: err.append(f'{d}: proyectil {n} no existe')
        elif t == 'enemigo' and v and v not in enemigos: mal('no es un enemigo por guion')
        elif t == 'nums' and not (isinstance(v, list) and all(map(num, v)) and (not c[1] or len(v) == c[1] or k == 'Orbita' and len(v) == 5)): mal(f'debe ser una lista de {c[1] or ""} numeros')
        elif t == 'puntos' and not (isinstance(v, list) and all(isinstance(q, list) and len(q) == 2 and all(map(num, q)) for q in v)): mal('debe ser una lista de puntos')
        elif t == 'ficha': revisar(E, c[1], v, d, balas, enemigos, err, extra)
        elif t in ('lista', 'varios'):
            L = v if isinstance(v, list) else [v] if t == 'varios' else None
            if L is None or len(L) > c[2]: mal(f'debe ser una lista de hasta {c[2]}')
            else: [revisar(E, c[1], q, f'{d} {i}', balas, enemigos, err, extra) for i, q in enumerate(L)]
        elif t == 'ordenes': [revisar(E, 'guion', q, f'{d} {i}', balas, enemigos, err, ('Sitio', 'Hacia', 'Desv', 'PorN')) for i, q in enumerate(v)]
