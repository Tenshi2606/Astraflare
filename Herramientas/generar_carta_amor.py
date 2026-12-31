"""Dibujos de la Carta de amor: sobre con corazon (colectable), carta de mejora, icono, ojos rojos y rayo doble.
Uso: python3 Herramientas/generar_carta_amor.py"""
import math, os
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
CORAZON = [".##..##.", "########", "########", "########", ".######.", "..####..", "...##..."]

def guarda(img, *ruta):
    img.save(os.path.join(A, *ruta), optimize=True)

def sobre(claro, medio, borde, rojo, k, brillo=None):
    """Sobre de 20 x 14 celdas con sello de corazon (8 x 7)."""
    img = Image.new("RGBA", (20 * k, 14 * k), (0, 0, 0, 0))
    def p(x, y, c): img.paste(c, (x * k, y * k, x * k + k, y * k + k))
    for y in range(14):
        for x in range(20):
            d = min(x, 19 - x)
            if (x in (0, 19)) and (y in (0, 13)): continue
            c = borde if y in (0, 13) or x in (0, 19) else claro
            if c is claro and (d == y + 1 or d == y): c = borde if d == y else medio      # solapa
            elif c is claro and y > 7 and d == 13 - y: c = medio                            # pliegues de abajo
            p(x, y, c)
    for j, fila in enumerate(CORAZON):
        for i, c in enumerate(fila):
            if c == "#": p(6 + i, 4 + j, brillo if brillo and (i, j) in ((1, 1), (2, 1), (1, 2)) else rojo)
    return img

def colectable():
    guarda(sobre((255, 232, 238, 255), (244, 170, 190, 255), (150, 40, 78, 255), (232, 28, 60, 255), 3, (255, 150, 165, 255)), "sprites", "CartaAmor", "CartaAmor_0.png")

GRIS = ((255, 255, 255, 255), (216, 216, 216, 255), (150, 142, 142, 255))
def icono(base, x0, y0, k):
    """Sobre del que salen los dos rayos, en los grises de los demas iconos."""
    s = sobre(GRIS[1], GRIS[2], GRIS[0], GRIS[0], k)
    cx = x0 + s.width // 2
    for d in (-3 * k, 3 * k):
        for g, c in ((2 * k, GRIS[2]), (k, GRIS[0])):
            base.paste(c, (cx + d - g // 2, y0 - 9 * k, cx + d - g // 2 + g, y0))
    base.alpha_composite(s, (x0, y0))

def cartas():
    c = Image.open(os.path.join(A, "sprites", "CartaMejora", "CartaMejora_Curacion_01.png")).convert("RGBA")
    for y in range(28, 148):                      # borra el icono: dentro del marco el fondo es liso por fila
        for x in range(40, 160): c.putpixel((x, y), c.getpixel((30, y)))
    icono(c, 50, 78, 5)
    guarda(c, "sprites", "CartaMejora", "CartaMejora_CartaAmor_01.png")
    i = Image.open(os.path.join(A, "iconos_mejoras", "icono_Curacion.png")).convert("RGBA")
    fondo = i.getpixel((4, 32))
    for y in range(8, 56):
        for x in range(8, 56): i.putpixel((x, y), fondo)
    icono(i, 12, 27, 2)
    guarda(i, "iconos_mejoras", "icono_CartaAmor.png")

# Rayo: bandas duras de color segun la distancia al eje. Ancho 56; el fotograma se estira hasta el borde de la pantalla.
BANDAS = ((0.22, (255, 255, 255, 255)), (0.42, (255, 196, 190, 255)), (0.68, (255, 58, 48, 245)), (0.84, (214, 10, 28, 190)), (1.0, (150, 0, 24, 95)))
def banda(r):
    for lim, c in BANDAS:
        if r <= lim: return c
OJO, ANCHO, ALTO, TRAMO = 5, 56, 320, 20   # distancia de cada ojo al centro, medida del rayo y parte de abajo que nace de los dos ojos
def rayo():
    for f in range(4):
        img = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
        for y in range(ALTO):
            t = min(1, (ALTO - y) / TRAMO); eje = OJO * (1 - t)
            w = 23 + 2.5 * math.sin(2 * math.pi * (y / 40 + f / 4)) + 1.5 * math.sin(2 * math.pi * (y / 16 - f / 4))   # ondas que suben
            w = 3 + (w - 3) * t ** 0.8
            for x in range(ANCHO):
                c = banda(min(abs(x + 0.5 - ANCHO / 2 - eje), abs(x + 0.5 - ANCHO / 2 + eje)) / w)
                if c: img.putpixel((x, y), c)
        guarda(img, "sprites", "Hab_Proyeccion", "Proyeccion_Rayo_%d.png" % f)
def ojos():
    """Origen en (32, 32), el centro entre los dos ojos. Carga: crecen; Ojos: encendidos mientras dura el rayo."""
    for nombre, n in (("Carga", 3), ("Ojos", 2)):
        for f in range(n):
            img = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); tam = (4.5 + 2 * f) if nombre == "Carga" else 8.5 + f
            for y in range(64):
                for x in range(64):
                    r = min(math.hypot(x + 0.5 - 32 - OJO, y + 0.5 - 32), math.hypot(x + 0.5 - 32 + OJO, y + 0.5 - 32))
                    c = banda(0.18 + 0.82 * r / tam)
                    if not c and abs(y - 32) < 1 and abs(x + 0.5 - 32) < OJO + tam * 1.9: c = (255, 58, 48, 190)   # destello
                    if c: img.putpixel((x, y), c)
            guarda(img, "sprites", "Hab_Proyeccion", "Proyeccion_%s_%d.png" % (nombre, f))

colectable(); cartas(); rayo(); ojos()
