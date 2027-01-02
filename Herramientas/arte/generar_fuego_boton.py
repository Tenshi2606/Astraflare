"""Corona del boton de habilidad cargada (provisional): Fuego_Boton_0..7, 256x256. Aro grueso y llamas con el mismo trazo que FuegoCarga.
Uso: python Herramientas/arte/generar_fuego_boton.py [carpeta]"""
import math, sys
from pathlib import Path
from PIL import Image, ImageFilter
from generar_fuego_carga import borde, color
S, K, N, LLAMAS = 256, 2, 8, 12
R, GROSOR = 79, 9                     # radio del aro (con FuegoEscala .8 = borde del boton) y su grosor
def cuadro(n):
    im = Image.new("RGBA", (S * K, S * K)); px = im.load()
    for j in range(S * K):
        for i in range(S * K):
            dx, dy = i / K - S / 2, j / K - S / 2; r = math.hypot(dx, dy)
            if not R - 14 < r < R + 46: continue
            g = (math.atan2(dy, dx) / (2 * math.pi) + .25) % 1 * LLAMAS; k = int(g + .5) % LLAMAS
            alto = 28 if k % 2 == 0 else 19; fase = (n / N + k * 5 / LLAMAS) % 1
            alto *= 1 + .14 * math.sin(2 * math.pi * fase)
            t = (r - R) / alto; x = (g - int(g + .5)) * 2 * math.pi * R / LLAMAS   # a lo largo del aro
            w, d = borde(max(0, min(.999, t)), fase, 1); w, d = w * 15, d * 15
            llama = math.hypot(max(0, abs(x - d) - w), 0 if 0 <= t < 1 else (-t if t < 0 else t - 1) * alto)
            s = min(llama, max(0, abs(r - R) - GROSOR / 2))
            if s > 4: continue
            if s > 0: px[i, j] = (34, 16, 30, 255 if s < 3 else int(255 * (4 - s))); continue
            q = abs(x - d) / max(.01, w)
            px[i, j] = color(.10 + .4 * q * q + .6 * t if llama == 0 and t > .12 else .06 + .05 * abs(r - R)) + (255,)
    im = im.resize((S, S), Image.LANCZOS)
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .6))
    halo = Image.new("RGBA", (S, S), (255, 130, 30, 0)); halo.putalpha(a)
    return Image.alpha_composite(halo, im)
if __name__ == "__main__":
    sal = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent.parent / "assets/sprites/Interfaz/FuegoBoton"
    for n in range(N): cuadro(n).save(sal / f"Fuego_Boton_{n}.png")
