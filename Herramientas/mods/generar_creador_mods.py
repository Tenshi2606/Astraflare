"""Pone al dia los datos del juego dentro de Herramientas/mods/creador_mods.html. Uso, desde la raiz: python3 Herramientas/mods/generar_creador_mods.py
Ejecutalo despues de anadir enemigos, jefes, niveles o proyectiles. El HTML resultante es un solo archivo que se puede dar a los jugadores."""
import base64, io, json, re
from PIL import Image

HTML = 'Herramientas/mods/creador_mods.html'
FUERA = {'EnemigoDorado', 'Ciempies_Segmento', 'Enemigo_Plantilla2', 'Enemigo_Plantilla3'}  # no funcionan como base de un enemigo nuevo

def valor(v):
    if v['type'] == 'structure': return {c['name']: valor(c) for c in v.get('children', [])}
    return [valor(c) for c in v.get('children', [])] if v['type'] == 'array' else v.get('value')
def plano(x, antes=''):
    r = {}
    for k, v in x.items():
        if isinstance(v, dict): r.update(plano(v, antes + k + '.'))
        elif isinstance(v, (int, float)) and not isinstance(v, bool): r[antes + k] = v
    return r

p = json.load(open('Astraflare.json', encoding='utf-8')); game = next(l for l in p['layouts'] if l['name'] == 'Game')
datos, textos = (valor(next(v for v in p['variables'] if v['name'] == n)) for n in ('Datos', 'Textos')); cfg = valor(next(v for v in game['variables'] if v['name'] == 'ConfigGame'))
archivo = {r['name']: r['file'] for r in p['resources']['resources']}; t = textos['es']; objetos = {o['name']: o for o in game['objects']}
grupo = lambda n: [o['name'] for g in game['objectsGroups'] if g['name'] == n for o in g['objects']]
niveles = {k: n for k, n in datos['Escenarios']['DB'].items() if not (n['OcultoBase'] or n['Prueba'] or n['SoloAviso'])}
# Lo que solo sale en niveles de prueba u ocultos aun no se ha publicado.
de = lambda L: {e['NombreObjeto'] for n in L for e in n['Enemigos']} | {b['NombreBoss'] for n in L for b in n['Bosses']}
sin_publicar = de(datos['Escenarios']['DB'][k] for k in datos['Escenarios']['DB'] if k not in niveles and k.startswith('Test') and k not in ('Test', 'TestNoche')) - de(niveles.values())

def ficha(n):
    o = objetos[n]; f = o['animations'][0]['directions'][0]['sprites'][0]['image']
    with Image.open(archivo[f]) as i: w = i.width; i = i.convert('RGBA'); i.thumbnail((56, 56), Image.NEAREST); b = io.BytesIO(); i.save(b, 'PNG', optimize=True)
    return {'w': round(w * (o.get('preScale') or 1)), 'a': ['Idle', 'Aviso', 'Dead'] if n == 'Enemigo_Plantilla' else [a['name'] for a in o['animations']], 'i': 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()}

db = cfg['Combate']['Enemigos']['DB']
enemigos = {n: {'n': 'Enemigo a medida' if n == 'Enemigo_Plantilla' else t.get(f'Bestiario_{n}_Nombre', n), 's': plano(db[n]['Stats']), **ficha(n)} for n in sorted(grupo('Grp_Enemigos'), key=lambda n: n != 'Enemigo_Plantilla') if n in db and n not in FUERA | sin_publicar}
jefes = {n: {'n': t[f'Boss_{n}_Nombre'], 's': plano(valor(next(v for v in objetos[n]['variables'] if v['name'] == 'Stats'))['Ataques']), 'b': next(b for e in datos['Escenarios']['DB'].values() for b in e['Bosses'] if b['NombreBoss'] == n), **ficha(n)} for n in grupo('Grp_Bosses') if n not in sin_publicar}
d = {'enemigos': enemigos, 'jefes': jefes, 'niveles': {k: {'n': t[f'Escenario_{k}_Nombre'], 't': n['Tiers'], 'e': n['Enemigos'], 'b': n['Bosses']} for k, n in niveles.items()},
     'proyectiles': [k for k in cfg['Combate']['Proyectiles']['DB'] if not re.search('Marca|Aviso|Adorno|Entra$|Carga$', k)], 'iconos': [a['name'] for a in objetos['IconoMejora']['animations']]}
s = open(HTML, encoding='utf-8').read(); texto = json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
s, n = re.subn(r'(<script id="datos" type="application/json">).*?(</script>)', lambda m: m[1] + texto + m[2], s, flags=re.S); assert n == 1
open(HTML, 'w', encoding='utf-8', newline='\n').write(s); print('OK', len(enemigos), 'enemigos,', len(jefes), 'jefes,', len(niveles), 'niveles,', len(s) // 1000, 'KB')
