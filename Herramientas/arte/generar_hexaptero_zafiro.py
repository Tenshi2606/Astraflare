# Hexaptero_Zafiro: recolorea los sprites del Hexaptero_Esmeralda (verdes -> zafiro; fuego y blancos se conservan).
# Uso: python Herramientas/arte/generar_hexaptero_zafiro.py [carpeta con los PNG originales; por defecto Hexaptero_Esmeralda]
import colorsys, os, sys
from PIL import Image

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
ORIGEN = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'assets', 'sprites', 'Enemigos/Constelacion1/Bosque/Hexaptero_Esmeralda')
OUT = os.path.join(RAIZ, 'assets', 'sprites', 'Enemigos/Constelacion1/BosqueNoche/Hexaptero_Zafiro')
SPRITES = {'Idle': 3, 'Dead': 5}

os.makedirs(OUT, exist_ok=True)
for anim, total in SPRITES.items():
    for n in range(total):
        im = Image.open(os.path.join(ORIGEN, f'Hexaptero_Esmeralda_{anim}_{n + 1:02d}.png')).convert('RGBA')
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
                if a and 50 / 360 <= h <= 180 / 360 and s > 0.12:
                    r, g, b = (round(c * 255) for c in colorsys.hsv_to_rgb(0.605, min(1, s * 1.05), min(1, v * 1.15)))
                    px[x, y] = (r, g, b, a)
        im.save(os.path.join(OUT, f'Hexaptero_Zafiro_{anim}_{n}.png'))
