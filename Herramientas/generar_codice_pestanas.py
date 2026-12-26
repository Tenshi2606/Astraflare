# Pestañas del Códice: solo arte dibujado a mano, sin marcos generados. "Sel" es el dibujo tal cual y la normal, oscurecido.
# Pestaña nueva = una línea en ICONOS y ejecutar.
import os
from PIL import Image

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
SAL = os.path.join(RAIZ, 'sprites', 'Bestiario')
LADO = 64
ICONOS = {  # sección: imagen
    'CodiceCriaturas': 'sprites/Hexaptero_Esmeralda/Hexaptero_Esmeralda_Idle_01.png',
    'CodiceMejoras': 'iconos_mejoras/icono_FuegoVoraz.png',
    'CodiceFusiones': 'iconos_mejoras/icono_Supernova.png',
}

for seccion, ruta in ICONOS.items():
    arte = Image.open(os.path.join(RAIZ, ruta)).convert('RGBA')
    arte = arte.crop(arte.getbbox())
    f = LADO / max(arte.size)
    arte = arte.resize((round(arte.width * f), round(arte.height * f)), Image.LANCZOS if f < 1 else Image.NEAREST)
    im = Image.new('RGBA', (LADO, LADO))
    im.paste(arte, ((LADO - arte.width) // 2, (LADO - arte.height) // 2))
    im.save(os.path.join(SAL, f'Pestana_{seccion}Sel.png'))
    apagada = im.point([int(v * 0.45) for v in range(256)] * 3 + list(range(256)))
    apagada.save(os.path.join(SAL, f'Pestana_{seccion}.png'))
