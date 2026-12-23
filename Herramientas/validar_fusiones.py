"""Comprueba que cada receta de Mejoras.Fusiones esta completa: base y catalizador alcanzables, nivel 4 de datos,
carta, icono, perfiles de luz, animaciones y textos en todos los idiomas.
Uso (desde la raiz): python3 Herramientas/validar_fusiones.py [proyecto.json]"""
import json, sys
p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'Astraflare.json', encoding='utf-8'))
def val(v):
    if v['type'] == 'structure': return {c['name']: val(c) for c in v.get('children', [])}
    if v['type'] == 'array': return [val(c) for c in v.get('children', [])]
    return v.get('value')
game = next(l for l in p['layouts'] if l['name'] == 'Game')
cfg = val(next(v for v in game['variables'] if v['name'] == 'ConfigGame')); textos = val(next(v for v in p['variables'] if v['name'] == 'Textos'))
anims = {o['name']: {a['name'] for a in o.get('animations', [])} for o in game['objects'] + p['objects']}
mej, luces, errores, bases = cfg['Combate']['Mejoras'], cfg['AudioCamara']['Luces'], [], set()
pide = lambda ok, *que: ok or errores.append(' '.join(map(str, que)))
pide({k for k, m in mej['DB'].items() if m['Categoria'] == 'Fusion'} == set(mej['Fusiones']), 'fusiones sin receta o recetas sin mejora')
for i, r in mej['Fusiones'].items():
    f, b, c = mej['DB'][i], mej['DB'][r['Base']], mej['DB'][r['Catalizador']]
    pide(r['Base'] not in bases, i, 'repite base', r['Base']); bases.add(r['Base'])
    pide(r['NivelBase'] <= b['MaxNivel'] and r['NivelCatalizador'] <= c['MaxNivel'], i, 'pide un nivel inalcanzable')
    pide(f['Stat'] == b['Stat'] and f['HabilidadReq'] == b['HabilidadReq'], i, 'Stat/HabilidadReq distinto al de su base')
    niveles = cfg['Combate']['Disparos']['Patrones'][b['PatronDisparo']]['Niveles'] if b['PatronDisparo'] else b['Niveles']
    pide(len(niveles) == r['NivelBase'] + 1, i, 'sin nivel de fusion en los datos')
    pide(all(set(n) == set(niveles[0]) for n in niveles), i, 'niveles con campos distintos')
    for a in niveles[-1].get('Animaciones', []): pide(a in anims['ProyectilesJugador'], i, 'animacion', a)
    objeto = {'HojasHades': 'HojaHades', 'EsferasIgneas': 'EsferaIgnea', 'DetonadorAbisal': 'MinaAbisal', 'PlagaInfernal': 'PlagaZona'}.get(r['Base'])
    for n in niveles:
        if objeto: pide(n['Animacion'] in anims[objeto], i, 'animacion', n['Animacion'])
        if 'LuzPerfil' in n: pide(n['LuzPerfil'] in luces['Habilidades'], i, 'luz', n['LuzPerfil'])
    for o in ('CartaMejora', 'IconoMejora'): pide(f['Icono'] in anims[o], i, 'sin animacion en', o)
    for l, t in textos.items():
        if l != 'Activo': pide(all(t.get(f'Mejora_{i}_{x}') for x in ('Nombre', 'Descripcion', 'Nivel1')), i, 'sin textos en', l)
print('\n'.join(errores) or f'OK ({len(mej["Fusiones"])} fusiones)'); sys.exit(bool(errores))
