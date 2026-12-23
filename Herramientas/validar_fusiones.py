"""Comprueba que cada receta de Mejoras.Fusiones esta completa: base y catalizador alcanzables, nivel 4 de datos,
carta, icono, perfiles de luz, animaciones y textos en todos los idiomas. Tambien el Codice (Datos.Bestiario.Lista:
una entrada por mejora, seccion, receta, animaciones y textos), los dialogos que piden los niveles, los pasos de los niveles guiados y las vistas previas.
Uso (desde la raiz): python3 Herramientas/validar_fusiones.py [proyecto.json]"""
import json, sys
p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'Astraflare.json', encoding='utf-8'))
def val(v):
    if v['type'] == 'structure': return {c['name']: val(c) for c in v.get('children', [])}
    if v['type'] == 'array': return [val(c) for c in v.get('children', [])]
    return v.get('value')
game = next(l for l in p['layouts'] if l['name'] == 'Game')
cfg = val(next(v for v in game['variables'] if v['name'] == 'ConfigGame')); textos = val(next(v for v in p['variables'] if v['name'] == 'Textos')); datos = val(next(v for v in p['variables'] if v['name'] == 'Datos'))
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
# Codice
menu = {o['name']: {a['name'] for a in o.get('animations', [])} for l in p['layouts'] if l['name'] == 'Menu Principal' for o in l['objects']}
lista, secciones = datos['Bestiario']['Lista'], datos['Bestiario']['Secciones']
claves = [e['Clave'] for e in lista]
pide(len(claves) == len(set(claves)), 'Codice: claves repetidas', {c for c in claves if claves.count(c) > 1})
# Una mejora con Peso 0 que no sea fusion esta desactivada: no se puede descubrir.
esperadas = {k for k, m in mej['DB'].items() if m['Categoria'] == 'Fusion' or float(m['Peso']) > 0}
en_codice = {e['Clave'] for e in lista if e['Seccion'] != 'CodiceCriaturas'}
pide(esperadas == en_codice, 'Codice: mejoras sin entrada o entradas sin mejora', esperadas ^ en_codice)
for x, sec in secciones.items():
    pide({x, x + 'Sel'} <= menu['CodicePestana'] and 'Orden' in sec, 'Codice: pestana sin icono u Orden', x)
for e in lista:
    i = 'Codice ' + e['Clave']
    pide(set(e) == set(lista[0]), i, 'campos distintos')
    pide(e['Seccion'] in secciones, i, 'seccion', e['Seccion'])
    pide(e['Clave'] in menu['BestiarioPrevia'], i, 'sin animacion en BestiarioPrevia')
    pide({e['Tipo'], e['Tipo'] + 'Sel'} <= menu['BestiarioCelda'], i, 'sin celda', e['Tipo'])
    receta = mej['Fusiones'].get(e['Clave'], {'Base': '', 'Catalizador': ''})
    pide((e['Base'], e['Catalizador']) == (receta['Base'], receta['Catalizador']), i, 'receta distinta de Mejoras.Fusiones')
    pide((e['Seccion'] == 'CodiceFusiones') == bool(receta['Base']), i, 'en la pestana equivocada')
    for l, t in textos.items():
        if l != 'Activo': pide(all(t.get(e[x]) for x in ('Nombre', 'Descripcion', 'Detalle') if e[x]), i, 'sin textos en', l)
pide(len({tuple(sorted(m)) for m in cfg['UI']['Modos'].values()}) == 1, 'ConfigGame.UI.Modos: filas con campos distintos')
# Dialogos pedidos por los niveles y sus tiers
for n, e in datos['Escenarios']['DB'].items():
    for d in [e.get('DialogoInicio')] + [t.get('Dialogo') for t in e.get('Tiers', [])]:
        pide(not d or d in datos['Dialogos']['DB'], 'Nivel', n, 'pide un dialogo que no existe:', d)
    for i, t in enumerate(e.get('Tiers', [])):  # el enemigo del que habla el dialogo tiene que salir en ese tier
        x = datos['Dialogos']['DB'].get(t.get('Dialogo'), {}).get('Enemigo')
        pide(not x or any(q['NombreObjeto'] == x and q['TierMinimo'] <= i <= q['TierMaximo'] for q in e['Enemigos']), 'Nivel', n, 'tier', i, 'su dialogo espera a', x, 'y no aparece')
    if 'Guiado' in e:
        metas = [t.get('Meta', {}) for t in e['Tiers']]
        pide(all(set(m) == {'Tipo', 'Cantidad', 'Espera'} for m in metas), 'Nivel', n, 'tiene un paso sin Meta {Tipo, Cantidad, Espera}')
        pide([i for i, m in enumerate(metas) if m.get('Tipo') == 'Fin'] == [len(metas) - 1], 'Nivel', n, 'debe acabar en un unico paso Fin')
    pide(float(e.get('SoloAviso', 0)) or n in menu['VistaPreviaNivel'], 'Nivel', n, 'sin animacion en VistaPreviaNivel')
pide('Guiado' in datos['Escenarios']['DB'].get(datos['Tutorial']['Nivel'], {}), 'Datos.Tutorial.Nivel no es un nivel guiado')
for i, n in enumerate(mej['DB']['ExplosionNuclear']['Niveles']):
    pide(n['SeekAnim'] in anims['ProyectilesJugador'], 'Explosion Nuclear', i, 'animacion', n['SeekAnim'])
print('\n'.join(errores) or f'OK ({len(mej["Fusiones"])} fusiones, {len(lista)} entradas del Codice)'); sys.exit(bool(errores))
