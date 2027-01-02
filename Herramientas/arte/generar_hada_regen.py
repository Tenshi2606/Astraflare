"""Variante de Hada de regeneracion: mismos 4 cuadros que Hada_*.png con el tono girado a verde.
Uso: python Herramientas/arte/generar_hada_regen.py (desde la raiz). Salida: assets/sprites/Colectables/Espiritus/Hada_Regen_{0..3}.png"""
import colorsys
from PIL import Image
GIRO = 0.30  # +108 grados: dorado/rosa -> verde/turquesa
for i in range(4):
    im = Image.open(f'assets/sprites/Colectables/Espiritus/Hada_{i}.png').convert('RGBA')
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0: continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            r2, g2, b2 = colorsys.hsv_to_rgb((h + GIRO) % 1, min(1, s * 1.15), v)
            px[x, y] = (int(r2 * 255), int(g2 * 255), int(b2 * 255), a)
    im.save(f'assets/sprites/Colectables/Espiritus/Hada_Regen_{i}.png')
print('ok')
