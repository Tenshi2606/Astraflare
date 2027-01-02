"""Cielo estrellado de Creditos (provisional): fondo completo y dos capas que se repiten en vertical (FondosVivos.Estados.Creditos).
Uso: python Herramientas/arte/generar_fondo_creditos.py [carpeta sprites]"""
import math, random, sys
from pathlib import Path
from PIL import Image
W, H = 368, 656                       # el juego lo dibuja al doble (736x1312) sin suavizar
def fondo():
    rnd = random.Random(26); im = Image.new("RGB", (W, H)); px = im.load()
    nubes = [(70, 110, 150, (46, 30, 96)), (320, 250, 170, (16, 62, 104)), (90, 420, 170, (22, 44, 110)), (300, 590, 160, (70, 26, 84)), (190, 300, 120, (26, 26, 70))]
    for y in range(H):
        for x in range(W):
            c = [6 + 6 * y / H, 7 + 3 * y / H, 24 + 14 * y / H]
            for nx, ny, r, col in nubes:
                d = math.hypot(x - nx, y - ny) / r + .16 * math.sin(x * .031 + ny) + .13 * math.sin(y * .043 + nx)
                if d < 1: k = (1 - max(0, d)) ** 2 * (3 - 2 * (1 - max(0, d))); c = [a + b * k * .8 for a, b in zip(c, col)]
            px[x, y] = tuple(int(v) // 3 * 3 for v in c)
    # Via lactea en diagonal: mas densidad, sin dejar huecos fuera de ella
    for _ in range(1500):
        if rnd.random() < .45: t = rnd.random(); x, y = t * W + rnd.gauss(0, 34), (1 - t) * H + rnd.gauss(0, 46)
        else: x, y = rnd.random() * W, rnd.random() * H
        if 0 <= x < W and 0 <= y < H:
            v = rnd.choice((70, 90, 120, 160)); tono = rnd.choice(((1, 1, 1.15), (.85, .95, 1.2), (1.15, 1.05, .85)))
            px[int(x), int(y)] = tuple(min(255, int(max(p, v * k))) for p, k in zip(px[int(x), int(y)], tono))
    return im
def capa(semilla, celdas, brillo):    # una estrella por celda: llena toda el area y casa al repetirse
    rnd = random.Random(semilla); w, h = W // 2, H // 2; im = Image.new("RGBA", (w, h)); cx, cy = celdas
    for j in range(cy):
        for i in range(cx):
            x, y = int((i + .1 + .8 * rnd.random()) * w / cx), int((j + .1 + .8 * rnd.random()) * h / cy)
            c = rnd.choice(((214, 230, 255), (255, 236, 196), (190, 214, 255)))
            brazos = rnd.choice((1, 2, 2, 3)) if brillo else 0
            for d in range(1, brazos + 1):
                for a, b in ((d, 0), (-d, 0), (0, d), (0, -d)): im.putpixel(((x + a) % w, (y + b) % h), c + (int(190 / d ** 1.3),))
            im.putpixel((x % w, y % h), c + (255 if brillo else rnd.choice((120, 170, 220)),))
    return im
if __name__ == "__main__":
    sal = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent.parent / "assets/sprites"
    fondo().save(sal / "Interfaz/Fondo/Fondo_Creditos_01.png")
    capa(3, (12, 20), False).save(sal / "Interfaz/FondoVivo/CreditosEstrellas_0.png")
    capa(5, (4, 7), True).save(sal / "Interfaz/FondoVivo/CreditosBrillos_0.png")
