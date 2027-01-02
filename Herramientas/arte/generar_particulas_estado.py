"""Particulas provisionales de los estados (VFX_Estado): llama, burbuja de veneno y gota de sangre, 12x12, 3 fotogramas.
Uso (desde la raiz): python3 Herramientas/arte/generar_particulas_estado.py  -> assets/sprites/Efectos/VFX_Estado/VFX_Estado_<Estado>_<nn>.png
Pisa las imagenes: no ejecutarlo si ya hay arte definitivo."""
import os
from PIL import Image
DESTINO = 'assets/sprites/Efectos/VFX_Estado/'
PALETA = {'Quemadura': {'o': (150, 30, 20), 'm': (255, 120, 20), 'c': (255, 225, 90)}, 'Veneno': {'o': (30, 90, 30), 'm': (90, 200, 60), 'c': (215, 255, 150)}, 'Sangrado': {'o': (90, 5, 20), 'm': (205, 20, 40), 'c': (255, 130, 130)}}
FORMAS = {
 'Quemadura': ['...o....|..om....|..omo...|.omcmo..|.omccmo.|.omccmo.|..ommo..|...oo...', '....o...|...mo...|..omo...|..omcmo.|.omccmo.|.omccmo.|..ommo..|...oo...', '........|...o....|...mo...|..omo...|..omcmo.|..omcmo.|...omo..|....o...'],
 'Veneno': ['........|..oooo..|.ommmmo.|.omccmo.|.omcmmo.|.ommmmo.|..oooo..|........', '..oooo..|.ommmmo.|ommccmmo|ommcmmmo|ommmmmmo|ommmmmmo|.ommmmo.|..oooo..', '..o..o..|.o....o.|o..cc..o|...c....|........|o......o|.o....o.|..o..o..'],
 'Sangrado': ['...oo...|...mo...|..ommo..|..omco..|.ommcmo.|.ommmmo.|.ommmmo.|..oooo..', '........|...oo...|..ommo..|..omco..|.ommcmo.|.ommmmo.|..oooo..|........', '........|........|...oo...|..ommo..|..omco..|..ommo..|...oo...|........']}
os.makedirs(DESTINO, exist_ok=True)
for n, cuadros in FORMAS.items():
    for i, f in enumerate(cuadros):
        im = Image.new('RGBA', (12, 12))
        for y, fila in enumerate(f.split('|')):
            for x, c in enumerate(fila):
                if c != '.': im.putpixel((x + 2, y + 2), PALETA[n][c] + (255,))
        im.save(f'{DESTINO}VFX_Estado_{n}_{i + 1:02}.png')
