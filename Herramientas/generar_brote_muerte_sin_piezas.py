# BroteGuardian: quita los canones pintados en los fotogramas de muerte (57-60) y recompensa (61-62).
# La mascara es lo que 60.png anade al Idle; debajo se repone el Idle y, donde hay resplandor, el resplandor vecino.
import os
import numpy as np
from PIL import Image

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sprites', 'BroteGuardian')
IDLE = '663 sin título_20261123203913.png'

def leer(nombre):
    return np.array(Image.open(os.path.join(DIR, nombre)).convert('RGBA')).astype(float)

def resplandor(img, mascara):
    # Relleno difuminado desde fuera de la mascara (alfa premultiplicado), solo con pixeles sin cuerpo.
    pre = img.copy()
    pre[..., :3] *= img[..., 3:] / 255
    peso = (~mascara).astype(float)
    k = np.exp(-(np.arange(-27, 28) / 9.0) ** 2 / 2)
    borra = lambda c: np.apply_along_axis(np.convolve, 1, np.apply_along_axis(np.convolve, 0, c, k, 'same'), k, 'same')
    den = np.maximum(borra(peso), 1e-3)
    sal = np.stack([borra(pre[..., c] * peso) / den for c in range(4)], -1)
    sal[..., :3] *= 255 / np.maximum(sal[..., 3:], 1)
    return sal

idle, base = leer(IDLE), leer('60.png')
mascara = (idle != base).any(2) & ((idle[..., 3] > 0) | (base[..., 3] > 0))
cuerpo = idle[..., 3] > 128
for n in range(57, 63):
    img = leer(f'{n}.png')
    fuera = (img[..., 3] > 0) & (base[..., 3] == 0) & ~mascara
    sal = np.where(mascara[..., None], idle, img)
    if n in (57, 61):
        relleno = resplandor(np.where(fuera[..., None], img, 0), mascara | (base[..., 3] > 0))
        hueco = mascara & ~cuerpo
        sal[hueco] = relleno[hueco]
        manos = mascara & cuerpo
        a = relleno[manos][:, 3:] / 255
        sal[manos, :3] = idle[manos, :3] * (1 - a) + relleno[manos][:, :3] * a
    Image.fromarray(np.clip(sal, 0, 255).round().astype('uint8')).save(os.path.join(DIR, f'{n}_SinPiezas.png'))
assert not mascara[:100].any(), 'la mascara no deberia tocar la copa'
