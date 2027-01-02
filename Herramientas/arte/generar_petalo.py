# Placeholder del proyectil Petalo de la Flor explosiva (paleta tomada de sus sprites).
# Punta hacia abajo (el motor gira el proyectil con Angulo - 90). Salida: assets/sprites/Proyectiles/ProyectilesEnemigos/Petalo_*.png
from PIL import Image
import math, os
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'assets/sprites/Proyectiles/ProyectilesEnemigos')
ROSA, ROSA2, MORADO, BRILLO, ORO = (249,61,177,255), (254,63,190,255), (154,29,182,255), (255,170,225,255), (250,220,71,255)
def petalo(escala=1.0, giro=0.0, alfa=255, chispas=0):
    im = Image.new('RGBA', (32, 32), (0,0,0,0)); px = im.load()
    for y in range(32):
        for x in range(32):
            # gota: ancha arriba, punta abajo; coordenadas locales giradas
            dx, dy = x - 15.5, y - 15.5
            c, s = math.cos(giro), math.sin(giro)
            u, v = (dx*c + dy*s) / escala, (-dx*s + dy*c) / escala
            t = (v + 9) / 18.0  # 0 arriba, 1 punta
            if not (0 <= t <= 1): continue
            ancho = 5.2 * math.sin(math.pi * min(1, t * 1.25)) * (1 - 0.55 * t)
            if abs(u) > ancho: continue
            borde = abs(u) > ancho - 1.2 or t > 0.93
            col = MORADO if borde else (BRILLO if (abs(u) < 1.2 and t < 0.6) else (ROSA2 if u < 0 else ROSA))
            px[x, y] = col[:3] + (alfa,)
    for i in range(chispas):
        a = i * 2 * math.pi / chispas + giro
        x, y = int(15.5 + math.cos(a) * 11 * escala), int(15.5 + math.sin(a) * 11 * escala)
        if 0 <= x < 32 and 0 <= y < 32: px[x, y] = ORO[:3] + (alfa,)
    return im
os.makedirs(OUT, exist_ok=True)
frames = {'Petalo_0': petalo(), 'Petalo_1': petalo(0.92, 0.18),
          'PetaloImpacto_0': petalo(0.8, 0.5, 220, 4), 'PetaloImpacto_1': petalo(0.55, 1.0, 160, 6), 'PetaloImpacto_2': petalo(0.3, 1.5, 90, 6)}
for n, im in frames.items():
    im.save(os.path.join(OUT, n + '.png'))
assert all(im.getbbox() for im in frames.values()), 'frame vacio'
print('ok', list(frames))
