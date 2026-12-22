# Tronco Aeronautico: fotogramas de muerte (PreDead y Dead) con el canon ya destruido, y Idle con canon para el Bestiario.
# El canon intacto, el destruido y el Tronco Aeronautico comparten lienzo (256x256) y silueta: basta cambiar sus pixeles.
import os
import numpy as np
from PIL import Image

SPR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sprites')
P = '595 sin título_20261112'
PRE = ['185248', '185255', '185302']
DEAD = ['185319', '185323', '185328', '185335', '185340', '185536', '185547', '185553', '185558', '185603']
IDLE = ['185215', '185222', '185227']

leer = lambda *r: np.array(Image.open(os.path.join(SPR, *r)).convert('RGBA'))
guardar = lambda a, *r: Image.fromarray(a).save(os.path.join(SPR, *r))

canon, roto = leer('PiezaBoss', P + '185205.png'), leer('VFX', '595 sin título_20261215163809.png')
forma = canon[..., 3] > 0
assert (forma == (roto[..., 3] > 0)).all(), 'el canon destruido debe tener la misma silueta'
# Colores propios del canon (no los usa el casco): sirven para reconocer sus trozos en la explosion.
casco = {tuple(c) for c in leer('TroncoAeronautico', P + IDLE[0] + '.png').reshape(-1, 4)}
propios = {tuple(c) for c in canon[forma]} - casco

for i, n in enumerate(PRE + DEAD):
    img = leer('TroncoAeronautico', P + n + '.png')
    sal = img.copy()
    entera = i < len(PRE) + 5
    if entera:
        # Los pixeles que siguen siendo canon pasan a destruido; grietas y fuego se quedan encima.
        m = forma & (np.abs(img.astype(int) - canon).max(2) <= 6)
        sal[m] = roto[m]
    else:
        m = np.array([tuple(c) in propios for c in img.reshape(-1, 4)]).reshape(img.shape[:2])
        sal[m, :3] = (sal[m, :3] * 0.28).astype('uint8')
    guardar(sal, 'TroncoAeronautico', f'TroncoAeronautico_{"PreDead" if i < 3 else "Dead"}_SinCanon_{i if i < 3 else i - 3}.png')

os.makedirs(os.path.join(SPR, 'Bestiario'), exist_ok=True)
for i, n in enumerate(IDLE):
    nave = Image.open(os.path.join(SPR, 'TroncoAeronautico', P + n + '.png')).convert('RGBA')
    nave.alpha_composite(Image.fromarray(canon))
    nave.save(os.path.join(SPR, 'Bestiario', f'TroncoAeronautico_Idle_{i}.png'))
