"""Fuegos de carga de la habilidad (provisional): objeto FuegoCarga, animaciones Carga (13 niveles de llenado), Encender y Arde.
Uso: python Herramientas/arte/generar_fuego_carga.py [carpeta]"""
import math, sys
from pathlib import Path
from PIL import Image, ImageFilter
W, H, K = 96, 112, 3                 # lienzo y supermuestreo
BASE, ALTO, ANCHO = 98, 74, 25       # y de la base, altura y semiancho de la llama
RAMPA = [(0, (255, 250, 205)), (.3, (255, 214, 84)), (.62, (255, 142, 34)), (1, (214, 58, 22))]
def color(v):
    v = max(0, min(1, v))
    for (a, ca), (b, cb) in zip(RAMPA, RAMPA[1:]):
        if v <= b: k = (v - a) / (b - a); return tuple(int(x + (y - x) * k) for x, y in zip(ca, cb))
    return RAMPA[-1][1]
def borde(t, fase, vivo):            # semiancho y desvio a la altura t (0 base, 1 punta)
    w = math.sin(math.pi * min(1, t ** .62 * .96 + .04)) ** .8 if 0 <= t < 1 else 0
    w = w * (1 - .35 * t) * (1 + vivo * .10 * math.sin(2 * math.pi * (fase + t * 1.5)))
    return w, (.16 * math.sin(2 * math.pi * (fase * vivo + t * .8 + .1)) + .10 * math.sin(4 * math.pi * (fase * vivo + t * .7)) * vivo) * t
def cuadro(nivel, fase=0, vivo=0, esc=1.0, blanco=0.0):
    im = Image.new("RGBA", (W * K, H * K)); px = im.load(); alto = ALTO * esc * (1 + vivo * .05 * math.sin(2 * math.pi * fase)); ancho = ANCHO * esc
    for j in range(H * K):
        y = j / K; t = (BASE - y) / alto
        for i in range(W * K):
            x = i / K - W / 2
            w, d = borde(max(0, min(.999, t)), fase, vivo)
            fuera = 0 if 0 <= t < 1 else (-t if t < 0 else t - 1) * alto
            s = math.hypot(max(0, abs(x - d * ancho) - w * ancho), fuera)
            if s > 4: continue
            if s > 0: px[i, j] = (34, 16, 30, 255 if s < 3 else int(255 * (4 - s))); continue
            r = abs(x - d * ancho) / max(.01, w * ancho)
            if t > nivel:
                c = (70, 56, 84) if r < .72 else (54, 42, 68)
            else:
                c = color(.12 + .55 * r * r + .5 * t - (.25 if t > nivel - .06 and nivel < 1 else 0))
            px[i, j] = tuple(int(v + (255 - v) * blanco) for v in c) + (255,)
    im = im.resize((W, H), Image.LANCZOS)
    if vivo:                          # halo
        a = im.getchannel("A").filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .55))
        halo = Image.new("RGBA", (W, H), (255, 130, 30, 0)); halo.putalpha(a); im = Image.alpha_composite(halo, im)
    return im
if __name__ == "__main__":
    sal = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent.parent / "assets/sprites/Interfaz/FuegoCarga"
    sal.mkdir(parents=True, exist_ok=True)
    for n in range(13): cuadro(n / 12 if n else -1).save(sal / f"FuegoCarga_Carga_{n:02d}.png")
    for n, (e, b) in enumerate([(1.0, .9), (1.2, .6), (1.26, .3), (1.14, .1), (1.04, 0)]): cuadro(1, n / 5, 1, e, b).save(sal / f"FuegoCarga_Encender_{n:02d}.png")
    for n in range(8): cuadro(1, n / 8, 1).save(sal / f"FuegoCarga_Arde_{n:02d}.png")
