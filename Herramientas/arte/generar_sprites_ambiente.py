"""Sprites del ambiente del bosque: siluetas negras y hexapteros borrosos (a partir de Hexaptero_Esmeralda) y luciernaga.
Uso: python3 Herramientas/arte/generar_sprites_ambiente.py  (desde la raiz del proyecto)"""
import math, os
from PIL import Image, ImageFilter

SRC = "assets/sprites/Enemigos/Constelacion1/Bosque/Hexaptero_Esmeralda/"
FRAMES = ["Dash5.png", "Dash7.png", "Estático1.png"]
OUT_H = "assets/sprites/Escenarios/Ambiente/Constelacion1/Bosque/Amb_Hexaptero/"
OUT_L = "assets/sprites/Escenarios/Ambiente/Constelacion1/Bosque/Amb_Luciernaga/"
OUT_R = "assets/sprites/Escenarios/Ambiente/Constelacion1/Bosque/Amb_Raiz/"
os.makedirs(OUT_H, exist_ok=True); os.makedirs(OUT_L, exist_ok=True); os.makedirs(OUT_R, exist_ok=True)

for i, f in enumerate(FRAMES):
    im = Image.open(SRC + f).convert("RGBA")
    a = im.getchannel("A")
    # Silueta: negro puro con el alfa original (nitida)
    Image.merge("RGBA", (Image.new("L", im.size, 0),) * 3 + (a,)).save(f"{OUT_H}Amb_HexSombra_{i}.png")
    # Borroso: colores oscurecidos y desenfoque, en lienzo 80x80 (el desenfoque no recorta)
    can = Image.new("RGBA", (80, 80), (0, 0, 0, 0)); can.paste(im, (8, 8))
    r, g, b, al = can.split()
    dark = lambda c: c.point(lambda v: int(v * 0.55))
    can = Image.merge("RGBA", (dark(r), dark(g), dark(b), al)).filter(ImageFilter.GaussianBlur(2.2))
    can.save(f"{OUT_H}Amb_HexBorroso_{i}.png")

# Luciernaga: brillo radial 32x32 (nucleo amarillo claro, halo verde-amarillo)
N = 32; c = (N - 1) / 2; lu = Image.new("RGBA", (N, N))
for y in range(N):
    for x in range(N):
        t = min(1, math.hypot(x - c, y - c) / c)
        a = max(0.0, 1 - t) ** 2.2
        core = max(0.0, 1 - t * 3.2)
        lu.putpixel((x, y), (int(190 + 65 * core), 255, int(90 + 110 * core), int(255 * a)))
lu.save(OUT_L + "Amb_Luciernaga.png")

# Raiz Dragon: silueta negra a media resolucion (96x311) para cruzar el fondo
r = Image.open("assets/sprites/Enemigos/Constelacion1/Bosque/RaizDragon/RaizDragon_Idle_01.png").convert("RGBA")
r = r.resize((r.width // 2, r.height // 2), Image.LANCZOS)
Image.merge("RGBA", (Image.new("L", r.size, 0),) * 3 + (r.getchannel("A"),)).save(OUT_R + "Amb_Raiz.png")
