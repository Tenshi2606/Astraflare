# Tronco Aeronautico: fotogramas de muerte (PreDead y Dead) con el canon ya destruido, y Idle con canon para el Bestiario.
# El canon intacto, el destruido y el Tronco Aeronautico comparten lienzo (256x256) y silueta: basta cambiar sus pixeles.
import os
import numpy as np
from PIL import Image

SPR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sprites')
P = 'TroncoAeronautico_'
PRE = [f'PreDead_{i:02d}' for i in range(1, 4)]
DEAD = [f'Dead_{i:02d}' for i in range(1, 11)]
IDLE = [f'Idle_{i:02d}' for i in range(1, 4)]

leer = lambda *r: np.array(Image.open(os.path.join(SPR, *r)).convert('RGBA'))
guardar = lambda a, *r: Image.fromarray(a).save(os.path.join(SPR, *r))

canon, roto = leer('Jefes/Comunes/PiezaBoss', 'PiezaBoss_CanonTroncoAeronautico_01.png'), leer('Jefes/Constelacion1/Bosque/VFX_DestruccionCanonGrandeTroncoAeronautico', 'VFX_DestruccionCanonGrandeTroncoAeronautico_01.png')
forma = canon[..., 3] > 0
assert (forma == (roto[..., 3] > 0)).all(), 'el canon destruido debe tener la misma silueta'
# Colores propios del canon (no los usa el casco): sirven para reconocer sus trozos en la explosion.
casco = {tuple(c) for c in leer('Jefes/Constelacion1/Bosque/TroncoAeronautico', P + IDLE[0] + '.png').reshape(-1, 4)}
propios = {tuple(c) for c in canon[forma]} - casco

for i, n in enumerate(PRE + DEAD):
    img = leer('Jefes/Constelacion1/Bosque/TroncoAeronautico', P + n + '.png')
    sal = img.copy()
    entera = i < len(PRE) + 5
    if entera:
        # Los pixeles que siguen siendo canon pasan a destruido; grietas y fuego se quedan encima.
        m = forma & (np.abs(img.astype(int) - canon).max(2) <= 6)
        sal[m] = roto[m]
    else:
        m = np.array([tuple(c) in propios for c in img.reshape(-1, 4)]).reshape(img.shape[:2])
        sal[m, :3] = (sal[m, :3] * 0.28).astype('uint8')
    guardar(sal, 'Jefes/Constelacion1/Bosque/TroncoAeronautico', f'TroncoAeronautico_{"PreDead" if i < 3 else "Dead"}_SinCanon_{i if i < 3 else i - 3}.png')

os.makedirs(os.path.join(SPR, 'Interfaz/Bestiario'), exist_ok=True)
for i, n in enumerate(IDLE):
    nave = Image.open(os.path.join(SPR, 'Jefes/Constelacion1/Bosque/TroncoAeronautico', P + n + '.png')).convert('RGBA')
    nave.alpha_composite(Image.fromarray(canon))
    nave.save(os.path.join(SPR, 'Interfaz/Bestiario', f'TroncoAeronautico_Idle_{i}.png'))
