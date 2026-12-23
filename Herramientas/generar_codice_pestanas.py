# Pestañas del Códice (104x52, se muestran a escala 2): una imagen normal y otra "Sel" por sección de Datos.Bestiario.Secciones.
# Pestaña nueva = una línea en ICONOS y ejecutar.
import os
from PIL import Image, ImageDraw

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
SAL = os.path.join(RAIZ, 'sprites', 'Bestiario')
W, H = 104, 52
ICONOS = {  # sección: (imagen, borde normal, borde elegida)
    'CodiceCriaturas': ('sprites/Hexaptero_Esmeralda/503 sin título_20261206173116.png', (58, 104, 64), (164, 240, 120)),
    'CodiceMejoras': ('iconos_mejoras/icono_FuegoVoraz.png', (140, 84, 36), (255, 176, 84)),
    'CodiceFusiones': ('iconos_mejoras/icono_InfiernoEterno.png', (112, 66, 140), (226, 150, 255)),
}

for seccion, (ruta, normal, elegida) in ICONOS.items():
    icono = Image.open(os.path.join(RAIZ, ruta)).convert('RGBA')
    icono = icono.crop(icono.getbbox())
    f = min((W - 16) / icono.width, (H - 12) / icono.height)
    icono = icono.resize((round(icono.width * f), round(icono.height * f)), Image.LANCZOS if f < 1 else Image.NEAREST)
    for sufijo, borde, alto in (('', normal, 40), ('Sel', elegida, 78)):
        im = Image.new('RGBA', (W, H))
        d = ImageDraw.Draw(im)
        for y in range(2, H - 2):
            t = 1 - y / H * 0.6
            d.line((2, y, W - 3, y), fill=(int(alto * t), int(alto * 1.1 * t), int(alto * 1.6 * t), 235))
        d.rectangle((0, 0, W - 1, H - 1), outline=borde + (255,), width=3 if sufijo else 2)
        for x, y in ((0, 0), (W - 5, 0), (0, H - 5), (W - 5, H - 5)):
            d.rectangle((x, y, x + 4, y + 4), fill=borde + (255,))
        dibujo = icono if sufijo else Image.blend(Image.new('RGBA', icono.size, (24, 26, 44, 0)), icono, 0.6)
        if not sufijo:
            dibujo.putalpha(icono.getchannel('A'))
        im.alpha_composite(dibujo, ((W - icono.width) // 2, (H - icono.height) // 2))
        im.save(os.path.join(SAL, f'Pestana_{seccion}{sufijo}.png'))
