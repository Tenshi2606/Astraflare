# Pestañas del Códice: el dibujo a mano sobre un fondo como el de las celdas (generar_bestiario_ui.py).
# "Sel" lleva borde dorado; la normal, borde azul y el dibujo apagado.
# Pestaña nueva = una línea en ICONOS y ejecutar.
import os
from PIL import Image, ImageDraw

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets')
SAL = os.path.join(RAIZ, 'sprites', 'Interfaz/Bestiario')
LADO, MARCO = 64, 76
BORDES = {'': ((74, 88, 140), 2), 'Sel': ((255, 214, 92), 3)}
ICONOS = {  # sección: imagen
    'CodiceCriaturas': 'sprites/Enemigos/Constelacion1/Bosque/Hexaptero_Esmeralda/Hexaptero_Esmeralda_Idle_01.png',
    'CodiceMejoras': 'sprites/Interfaz/IconosMejoras/icono_FuegoVoraz.png',
    'CodiceFusiones': 'sprites/Interfaz/IconosMejoras/icono_Supernova.png',
}

for seccion, ruta in ICONOS.items():
    arte = Image.open(os.path.join(RAIZ, ruta)).convert('RGBA')
    arte = arte.crop(arte.getbbox())
    f = LADO / max(arte.size)
    arte = arte.resize((round(arte.width * f), round(arte.height * f)), Image.LANCZOS if f < 1 else Image.NEAREST)
    im = Image.new('RGBA', (LADO, LADO))
    im.paste(arte, ((LADO - arte.width) // 2, (LADO - arte.height) // 2))
    for sufijo, (borde, grosor) in BORDES.items():
        fondo = Image.new('RGBA', (MARCO, MARCO))
        d = ImageDraw.Draw(fondo)
        for y in range(2, MARCO - 2):
            t = y / MARCO
            d.line((2, y, MARCO - 3, y), fill=(int(92 - 52 * t), int(104 - 58 * t), int(150 - 72 * t), 235))
        for g in range(grosor):
            d.rectangle((g, g, MARCO - 1 - g, MARCO - 1 - g), outline=borde + (255,))
        for x, y in ((0, 0), (MARCO - 5, 0), (0, MARCO - 5), (MARCO - 5, MARCO - 5)):
            d.rectangle((x, y, x + 4, y + 4), fill=borde + (255,))
        dibujo = im if sufijo else im.point([int(v * 0.6) for v in range(256)] * 3 + list(range(256)))
        fondo.alpha_composite(dibujo, ((MARCO - LADO) // 2,) * 2)
        fondo.save(os.path.join(SAL, f'Pestana_{seccion}{sufijo}.png'))
