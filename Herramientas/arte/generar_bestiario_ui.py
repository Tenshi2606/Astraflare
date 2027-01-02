# Celdas del Bestiario (104x75, se muestran a escala 2): borde azul = enemigo, dorado = jefe, brillante = elegida.
import os
from PIL import Image, ImageDraw

SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sprites', 'Interfaz/Bestiario')
W, H = 104, 75
BORDES = {'Enemigo': ((74, 88, 140), (150, 170, 235)), 'Jefe': ((166, 118, 38), (255, 214, 92))}

for tipo, (normal, elegido) in BORDES.items():
    for sufijo, borde in (('', normal), ('Sel', elegido)):
        im = Image.new('RGBA', (W, H))
        d = ImageDraw.Draw(im)
        for y in range(2, H - 2):  # fondo claro arriba para que las siluetas negras se lean
            t = y / H
            d.line((2, y, W - 3, y), fill=(int(92 - 52 * t), int(104 - 58 * t), int(150 - 72 * t), 235))
        d.rectangle((2, H - 21, W - 3, H - 3), fill=(20, 20, 38, 235))
        for g in range(3 if sufijo else 2):
            d.rectangle((g, g, W - 1 - g, H - 1 - g), outline=borde + (255,))
        for x, y in ((0, 0), (W - 5, 0), (0, H - 5), (W - 5, H - 5)):  # remaches de las esquinas
            d.rectangle((x, y, x + 4, y + 4), fill=borde + (255,))
        im.save(os.path.join(SAL, f'Celda_{tipo}{sufijo}.png'))
