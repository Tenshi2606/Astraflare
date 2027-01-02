"""Placeholder del Enemigo Dorado (escarabajo de oro, 4 cuadros de aleteo, 96x96, origen 48,48),
su sonido de brillo en bucle y las campanitas del Hada. Arte/sonido provisional.
Uso: python Herramientas/arte/generar_dorado.py (desde la raiz)."""
import math, wave, numpy as np
from PIL import Image, ImageDraw, ImageFilter
S, K = 96, 4
def save_wav(name, y, sr=44100):
    y = y / np.max(np.abs(y)) * 0.32; n = 300; y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n)
    with wave.open(name, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype('<i2').tobytes())
for f, ala in enumerate((1.0, 0.6, 0.25, 0.6)):
    im = Image.new('RGBA', (S * K, S * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S * K // 2
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([60, 60, 324, 324], fill=(255, 210, 80, 90))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(22)))
    for sx in (-1, 1):  # alas translucidas
        w = int(110 * ala) + 20
        d.ellipse([c + sx * 40 - w // 2 + sx * w // 3, 70, c + sx * 40 + w // 2 + sx * w // 3, 200], fill=(255, 250, 220, 120), outline=(255, 255, 255, 200), width=4)
    d.ellipse([c - 90, 110, c + 90, 320], fill=(214, 150, 30, 255), outline=(120, 70, 10, 255), width=8)      # cuerpo
    d.ellipse([c - 70, 130, c + 40, 250], fill=(255, 214, 90, 255))                                          # brillo
    d.line([c, 140, c, 315], fill=(120, 70, 10, 255), width=6)
    d.ellipse([c - 55, 70, c + 55, 160], fill=(170, 105, 20, 255), outline=(120, 70, 10, 255), width=7)     # cabeza
    for ex in (-25, 25): d.ellipse([c + ex - 13, 95, c + ex + 13, 125], fill=(30, 15, 5, 255)); d.ellipse([c + ex - 5, 98, c + ex + 3, 108], fill=(255, 255, 255, 255))
    for sx in (-1, 1): d.line([c + sx * 25, 75, c + sx * 55, 30], fill=(120, 70, 10, 255), width=6); d.ellipse([c + sx * 55 - 9, 21, c + sx * 55 + 9, 39], fill=(255, 225, 90, 255))
    for (x, y) in ((c - 40, 290), (c + 45, 200), (c - 60, 190)):  # destellos
        d.polygon([(x, y - 18), (x + 5, y - 5), (x + 18, y), (x + 5, y + 5), (x, y + 18), (x - 5, y + 5), (x - 18, y), (x - 5, y - 5)], fill=(255, 255, 240, 255))
    im.resize((S, S), Image.LANCZOS).save(f'assets/sprites/Interfaz/BestiarioPrevia/EnemigoDorado_{f}.png')
sr = 44100
t = np.arange(int(sr * 0.9)) / sr; y = np.zeros_like(t); rng = np.random.default_rng(5)
for k in range(7):  # brillos: destellos agudos aleatorios con "shimmer"
    t0 = rng.uniform(0, 0.6); m = t >= t0; tt = t[m] - t0; fr = rng.uniform(2600, 4200)
    y[m] += np.exp(-tt * 14) * np.sin(2 * math.pi * fr * tt) * (0.6 + 0.4 * np.sin(2 * math.pi * 30 * tt))
save_wav('assets/sfx/enemigos/sfx_dorado_brillo.wav', y)
t = np.arange(int(sr * 1.0)) / sr; y = np.zeros_like(t)
for k, fr in enumerate((1568, 2093, 1760, 2349, 2637)):  # campanitas: jingle de 5 golpes con parciales inarmonicos
    t0 = k * 0.11; m = t >= t0; tt = t[m] - t0
    y[m] += sum(a * np.exp(-tt * dk) * np.sin(2 * math.pi * fr * r * tt) for r, a, dk in ((1, 1, 6), (2.76, 0.4, 10), (5.4, 0.2, 16)))
save_wav('assets/sfx/colectables/sfx_hada_campanitas.wav', y)
print('ok')
