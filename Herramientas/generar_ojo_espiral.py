# Genera los fotogramas de OjoDelBosqueEspiral: los del OjoDelBosque con el tono girado (hojas verdes -> magenta, cuerpo morado -> dorado).
# Uso: python3 Herramientas/generar_ojo_espiral.py  (desde la raiz del proyecto)
import colorsys, os
from PIL import Image
GIRO = 150 / 360  # giro de tono
ORIGEN = {
    'Idle': ['680 sin título2_20261215161726.png', '680 sin título2_20261215161719.png', '680 sin título2_20261215161712.png', '680 sin título2_20261215161706.png'],
    'Dead': ['680 sin título2_20261215161804.png', '680 sin título2_20261215161759.png', '680 sin título2_20261215161751.png', '680 sin título2_20261215161747.png', '680 sin título2_20261215161741.png', '680 sin título2_20261215161732.png'],
}
SALIDA = 'assets/sprites/OjoDelBosqueEspiral'
os.makedirs(SALIDA, exist_ok=True)
for anim, archivos in ORIGEN.items():
    for i, f in enumerate(archivos):
        im = Image.open(f).convert('RGBA')
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a == 0: continue
                h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
                if s < 0.12: continue  # blancos y grises (pupila) se quedan
                s2 = min(1, s * 1.1 if s > 0.5 else s * 2.4)  # el cuerpo (poco saturado) se aviva para que se lea dorado
                r2, g2, b2 = colorsys.hsv_to_rgb((h + GIRO) % 1, s2, min(1, v * 1.15))
                px[x, y] = (round(r2 * 255), round(g2 * 255), round(b2 * 255), a)
        im.save(f'{SALIDA}/OjoEspiral_{anim}_{i}.png')
print('ok')
