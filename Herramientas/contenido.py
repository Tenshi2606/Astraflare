"""Lee el proyecto y completa mejoras, fusiones y Codice igual que el juego (evento externo Sistema_Contenido),
para que los validadores vean los mismos datos. Lo usan validar_fusiones.py y validar_contenido.py."""
import json

def val(v):
    if v['type'] == 'structure': return {c['name']: val(c) for c in v.get('children', [])}
    if v['type'] == 'array': return [val(c) for c in v.get('children', [])]
    return v.get('value')

def cargar(ruta='Astraflare.json'):
    p = json.load(open(ruta, encoding='utf-8'))
    game = next(l for l in p['layouts'] if l['name'] == 'Game')
    cfg = val(next(v for v in game['variables'] if v['name'] == 'ConfigGame'))
    datos, textos = (val(next(v for v in p['variables'] if v['name'] == n)) for n in ('Datos', 'Textos'))
    m = datos['Mejoras']; db, fus = m['DB'], m['Fusiones']
    for i in set(db) - set(fus): db[i] = {**m['Plantilla'], **db[i]}; db[i]['Icono'] = db[i]['Icono'] or i
    for i, r in fus.items():
        if not {r['Base'], r['Catalizador']} <= set(db): raise SystemExit(f'Fusion {i}: pide una mejora que no existe: {r}')
        b, c = db[r['Base']], db[r['Catalizador']]
        db[i] = {**m['Plantilla'], 'Categoria': 'Fusion', 'MaxNivel': 1, 'Peso': 0, **{k: b[k] for k in ('Stat', 'HabilidadReq', 'TipoEfecto', 'Valor')}, **db.get(i, {})}
        db[i]['Icono'] = db[i]['Icono'] or i
        fus[i] = {'NivelBase': b['MaxNivel'], 'NivelCatalizador': c['MaxNivel'], 'Pista': 0, **r}
    orden = ['Habilidad', 'Pasiva', 'Instantaneo']
    clave = lambda i: '9' + fus[i]['Base'] if i in fus else str(orden.index(db[i]['Categoria']) if db[i]['Categoria'] in orden else 8) + i
    for i in sorted(db, key=clave):
        d = db[i]
        f, n = fus.get(i), 'Mejora_' + i
        if not f and d['Peso'] <= 0: continue
        datos['Bestiario']['Lista'].append({'Clave': i, 'Nombre': n + '_Nombre', 'Descripcion': n + '_Descripcion', 'Detalle': n + '_Nivel1' if d['MaxNivel'] > 0 else '',
            'Tipo': 'Fusion' if f else 'Mejora', 'Seccion': 'CodiceFusiones' if f else 'CodiceMejoras', 'Base': f['Base'] if f else '', 'Catalizador': f['Catalizador'] if f else '', 'Escala': 1, 'Requeridas': 1, 'Oculto': 0})
    return p, cfg, datos, textos
