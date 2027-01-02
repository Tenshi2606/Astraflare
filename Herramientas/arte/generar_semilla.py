# Placeholder del proyectil Semilla del Ojo del Bosque: semilla con nucleo brillante y halo.
# Punta hacia abajo (el motor gira el proyectil con Angulo - 90). Salida: assets/sprites/Proyectiles/ProyectilesEnemigos/Semilla_*.png
from PIL import Image
import math, os
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'assets/sprites/Proyectiles/ProyectilesEnemigos')
CASCARA, CASCARA2, BORDE = (40, 160, 70), (70, 205, 95), (20, 70, 45)
NUCLEO, BRILLO = (235, 255, 140), (255, 255, 235)
def semilla(halo, alfa_halo, chispa):
    im = Image.new('RGBA', (32, 32), (0, 0, 0, 0)); px = im.load()
    for y in range(32):
        for x in range(32):
            dx, dy = x - 15.5, y - 15.5
            r = math.hypot(dx, dy)
            if r < halo:  # halo suave (el brillo que se lee sobre el fondo)
                a = int(alfa_halo * (1 - r / halo) ** 1.6)
                if a > 0: px[x, y] = (200, 255, 120, a)
            t = (dy + 7) / 14.0  # gota: redonda arriba, punta abajo
            if 0 <= t <= 1:
                ancho = 4.6 * math.sin(math.pi * min(1, t * 1.15)) * (1 - 0.45 * t)
                if abs(dx) <= ancho:
                    borde = abs(dx) > ancho - 1.1 or t > 0.92 or t < 0.06
                    col = BORDE if borde else (CASCARA2 if dx < 0 else CASCARA)
                    if not borde and math.hypot(dx, dy + 1.5) < 2.4: col = NUCLEO
                    if not borde and math.hypot(dx + 0.6, dy + 2.2) < 1.0: col = BRILLO
                    px[x, y] = col + (255,)
    for i in range(chispa):
        a = i * 2 * math.pi / max(chispa, 1) + 0.4
        x, y = int(15.5 + math.cos(a) * 11), int(15.5 + math.sin(a) * 11)
        px[x, y] = BRILLO + (220,)
    return im
os.makedirs(OUT, exist_ok=True)
frames = {'Semilla_0': semilla(13, 150, 0), 'Semilla_1': semilla(15, 190, 4)}
for n, im in frames.items(): im.save(os.path.join(OUT, n + '.png'))
assert all(im.getbbox() for im in frames.values())
print('ok')
