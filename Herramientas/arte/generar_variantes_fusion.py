"""Recolorea sprites existentes para las fusiones (placeholder). Uso, desde la raiz:
python3 Herramientas/arte/generar_variantes_fusion.py  -> assets/sprites/Mejoras/Fusiones/<Animacion>_<n>.png
VARIANTES[animacion nueva] = (objeto, animacion original, tono 0-360).
AVISO: algunas imagenes en uso ya no son las que salen de aqui. Ejecutarlo las pisa: haz antes un commit y revisa git diff."""
import colorsys, json, os
from PIL import Image
VARIANTES = {
 'PrismaCian': ('ProyectilesJugador', 'Prismatico', 185), 'PrismaVioleta': ('ProyectilesJugador', 'Prismatico', 275),
 'PrismaRosa': ('ProyectilesJugador', 'Prismatico', 325), 'PrismaVerde': ('ProyectilesJugador', 'Prismatico', 130),
 'JauriaAstral': ('ProyectilesJugador', 'Perseguidor', 215), 'FisionCadena': ('ProyectilesJugador', 'Nuclear', 95),
 'SolRadiactivo': ('EsferaIgnea', 'Esfera', 105), 'Singularidad': ('MinaAbisal', 'Mina', 270), 'Festin': ('PlagaZona', 'Zona', 340)}
DESTINO = 'assets/sprites/Mejoras/Fusiones/'

def frames(p, objeto, animacion):
    objs = p['objects'] + [o for l in p['layouts'] for o in l['objects']]
    o = next(o for o in objs if o['name'] == objeto)
    return next(a for a in o['animations'] if a['name'] == animacion)['directions'][0]['sprites']

def recolorear(origen, tono, salida):
    im = Image.open(origen).convert('RGBA'); p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]
            if not a: continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            # el tono original (rojo a amarillo) se conserva como un pequeno giro, para no perder volumen
            giro = ((h * 360 + 180) % 360 - 180 - 30) * .5 if h < .25 else 0
            r, g, b = colorsys.hsv_to_rgb((tono + giro) % 360 / 360, s * .9, v); p[x, y] = (round(r * 255), round(g * 255), round(b * 255), a)
    im.save(salida)

if __name__ == '__main__':
    p = json.load(open('Astraflare.json', encoding='utf-8')); R = {r['name']: r['file'] for r in p['resources']['resources']}
    os.makedirs(DESTINO, exist_ok=True)
    for n, (o, a, t) in VARIANTES.items():
        for i, s in enumerate(frames(p, o, a)): recolorear(R[s['image']], t, f'{DESTINO}{n}_{i}.png')
    print(len(os.listdir(DESTINO)), 'imagenes')
