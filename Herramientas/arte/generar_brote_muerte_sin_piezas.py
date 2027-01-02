# BroteGuardian: quita los canones pintados en los fotogramas de muerte (57-60) y recompensa (61-62).
# La mascara es lo que BroteGuardian_ConPiezas_10.png anade al Idle; debajo se repone el Idle y, donde hay resplandor, el resplandor vecino.
import os
import numpy as np
from PIL import Image

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sprites', 'Jefes/Constelacion1/Bosque/BroteGuardian')
IDLE = '../../../../../../Herramientas/arte/fuentes/brote/BroteGuardian_Reposo_01.png'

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

idle, base = leer(IDLE), leer('BroteGuardian_ConPiezas_10.png')
mascara = (idle != base).any(2) & ((idle[..., 3] > 0) | (base[..., 3] > 0))
cuerpo = idle[..., 3] > 128
for n in range(7, 11):  # ConPiezas_07..10 -> Dead_07..10
    img = leer(f'BroteGuardian_ConPiezas_{n:02d}.png')
    fuera = (img[..., 3] > 0) & (base[..., 3] == 0) & ~mascara
    sal = np.where(mascara[..., None], idle, img)
    if n == 7:
        relleno = resplandor(np.where(fuera[..., None], img, 0), mascara | (base[..., 3] > 0))
        hueco = mascara & ~cuerpo
        sal[hueco] = relleno[hueco]
        manos = mascara & cuerpo
        a = relleno[manos][:, 3:] / 255
        sal[manos, :3] = idle[manos, :3] * (1 - a) + relleno[manos][:, :3] * a
    Image.fromarray(np.clip(sal, 0, 255).round().astype('uint8')).save(os.path.join(DIR, f'BroteGuardian_Dead_{n:02d}.png'))
assert not mascara[:100].any(), 'la mascara no deberia tocar la copa'
