"""Placeholder del Hada (4 cuadros de aleteo, 48x48) y su sonido de recogida.
Arte provisional: sustituir assets/sprites/Colectables/Espiritus/Hada_*.png por el definitivo manteniendo tamano y origen (24,24).
Uso: python Herramientas/arte/generar_hada.py (desde la raiz)."""
import math, wave, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 48
for f, ala in enumerate((1.0, 0.65, 0.3, 0.65)):
    im = Image.new('RGBA', (S * 4, S * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = 4
    glow = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([40, 40, 152, 152], fill=(255, 220, 150, 110))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    for sx in (-1, 1):  # alas
        cx, h = 96 + sx * 34, int(44 * ala) + 6
        d.ellipse([cx - 26, 70 - h, cx + 26, 70 + h // 3], fill=(190, 235, 255, 170), outline=(255, 255, 255, 220), width=3)
        d.ellipse([cx - 16, 92 - h // 2, cx + 16, 100 + h // 4], fill=(225, 200, 255, 150), outline=(255, 255, 255, 200), width=2)
    d.ellipse([66, 66, 126, 126], fill=(255, 236, 205, 255), outline=(255, 170, 120, 255), width=4)  # cuerpo/cara
    for ex in (84, 108): d.ellipse([ex - 5, 88, ex + 5, 100], fill=(60, 30, 50, 255)); d.ellipse([ex - 2, 89, ex + 1, 93], fill=(255, 255, 255, 255))
    for bx in (76, 116): d.ellipse([bx - 7, 102, bx + 7, 110], fill=(255, 140, 160, 200))
    d.arc([88, 100, 104, 112], 20, 160, fill=(60, 30, 50, 255), width=3)
    d.polygon([(96, 46), (101, 58), (114, 58), (104, 66), (108, 78), (96, 70), (84, 78), (88, 66), (78, 58), (91, 58)], fill=(255, 225, 90, 255))  # estrella
    im.resize((S, S), Image.LANCZOS).save(f'assets/sprites/Colectables/Espiritus/Hada_{f}.png')
sr, dur = 44100, 0.42
t = np.arange(int(sr * dur)) / sr; y = np.zeros_like(t)
for i, fr in enumerate((1047, 1319, 1568, 2093)):  # arpegio ascendente con brillo
    t0 = i * 0.06; m = t >= t0; tt = t[m] - t0
    y[m] += np.exp(-tt * 9) * (np.sin(2 * math.pi * fr * tt) + 0.3 * np.sin(2 * math.pi * fr * 2.01 * tt))
y *= 0.3 / np.max(np.abs(y)); y[:200] *= np.linspace(0, 1, 200)
with wave.open('assets/sfx/colectables/sfx_hada.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype('<i2').tobytes())
print('ok')
