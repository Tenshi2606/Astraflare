"""Fondo PROVISIONAL de la Cueva Cristalina: 4 capas de parallax (720x1280, repiten en vertical) y la vista previa del mapa.
Apagado y pegado a los lados para no confundirse con las balas; cambiar el arte = sustituir los PNG. Uso, desde la raiz: python3 Herramientas/arte/generar_fondo_cueva.py"""
import math, random
from PIL import Image, ImageDraw, ImageFilter
W, H, OUT = 720, 1280, 'assets/sprites/Escenarios/Fondos/'
AZUL, CIAN, TURQ, VIOLETA, MAGENTA, BLANCO = (10, 14, 44), (70, 210, 235), (40, 165, 160), (120, 85, 200), (190, 70, 170), (225, 240, 255)
mezcla = lambda a, b, t: tuple(int(x + (y - x) * t) for x, y in zip(a, b))

def capa(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def pinta(im, f):  # dibuja tambien desplazado una altura para que la capa se repita sin costura
    d = ImageDraw.Draw(im)
    for dy in (-H, 0, H): f(d, dy)
def cristal(im, x, y, largo, ancho, ang, color, a, brillo=True):
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda u, v, dy: (x + ca * u - sa * v, y + sa * u + ca * v + dy)
    def f(d, dy):
        d.polygon([P(0, -ancho, dy), P(largo * .72, -ancho * .8, dy), P(largo, 0, dy), P(0, 0, dy)], fill=mezcla(color, BLANCO, .18) + (a,))
        d.polygon([P(0, 0, dy), P(largo, 0, dy), P(largo * .72, ancho * .8, dy), P(0, ancho, dy)], fill=mezcla(color, AZUL, .35) + (a,))
        if brillo: d.line([P(0, 0, dy), P(largo, 0, dy)], fill=mezcla(color, BLANCO, .55) + (a,), width=2)
    pinta(im, f)
def halo(im, x, y, r, color, a):
    g = capa(); pinta(g, lambda d, dy: d.ellipse([x - r, y + dy - r, x + r, y + dy + r], fill=color + (a,)))
    return Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(r * .5)))
def pared(im, lado, ancho, color, a, semilla):  # roca irregular en un borde
    r = random.Random(semilla); n = 16; xs = [ancho * r.uniform(.45, 1) for _ in range(n)]
    pts = [(xs[i % n], H * i / n) for i in range(-2, n + 3)]
    X = lambda x: x if lado < 0 else W - x
    pinta(im, lambda d, dy: d.polygon([(X(0), -2 * H / n + dy)] + [(X(x), y + dy) for x, y in pts] + [(X(0), H + 2 * H / n + dy)], fill=color + (a,)))
def racimo(im, x, y, lado, esc, color, a, r):
    for k in range(5):
        ang = (0 if lado < 0 else math.pi) + r.uniform(-1, 1)
        cristal(im, x, y + r.uniform(-14, 14) * esc, r.uniform(38, 92) * esc, r.uniform(7, 15) * esc, ang, color, a)
def seta(im, x, y, e, color, a):
    pinta(im, lambda d, dy: (d.line([(x, y + dy), (x + 3 * e, y + 26 * e + dy)], fill=mezcla(color, AZUL, .4) + (a,), width=int(4 * e)),
                             d.chord([x - 16 * e, y - 12 * e + dy, x + 16 * e, y + 12 * e + dy], 180, 360, fill=color + (a,))))

def fondo():  # lejos: azul oscuro con geodas apagadas
    r = random.Random(1); im = Image.new('RGBA', (W, H), AZUL + (255,))
    for _ in range(26): im = halo(im, r.randrange(W), r.randrange(H), r.randrange(50, 150), r.choice([(30, 35, 90), (45, 28, 80), (12, 45, 70)]), 120)
    for _ in range(9):
        x, y = r.randrange(W), r.randrange(H)
        for k in range(7): cristal(im, x, y, r.uniform(12, 34), r.uniform(3, 7), k * .9 + r.random(), mezcla(r.choice([VIOLETA, CIAN, MAGENTA]), AZUL, .68), 200, False)
    return im
def rios():  # media distancia: rios subterraneos y cristales lejanos
    r = random.Random(2); im = capa()
    for x0, fase, col in ((150, 0, TURQ), (575, 2.4, CIAN)):
        for ancho, a in ((46, 16), (18, 28), (3, 60)):
            pinta(im, lambda d, dy: d.line([(x0 + 60 * math.sin(2 * math.pi * y / H + fase), y + dy) for y in range(-40, H + 41, 40)], fill=col + (a,), width=ancho, joint='curve'))
    im = im.filter(ImageFilter.GaussianBlur(3))
    for i in range(14): cristal(im, r.choice([r.randrange(20, 230), r.randrange(490, 700)]), r.randrange(H), r.uniform(25, 60), r.uniform(5, 10), -math.pi / 2 + r.uniform(-.7, .7), mezcla(r.choice([VIOLETA, TURQ]), AZUL, .55), 150, False)
    return im
def medio():  # paredes con setas bioluminiscentes
    r = random.Random(3); im = capa()
    for lado in (-1, 1):
        pared(im, lado, 150, (16, 20, 55), 235, 30 + lado)
        for i in range(6):
            x = (r.uniform(50, 115) if lado < 0 else W - r.uniform(50, 115)); y = i * H / 6 + r.uniform(0, 120)
            if i % 2: im = halo(im, x, y, 40, TURQ, 60); [seta(im, x + r.uniform(-22, 22), y + r.uniform(-16, 16), r.uniform(.6, 1.1), mezcla(TURQ, AZUL, .25), 210) for _ in range(3)]
            else: im = halo(im, x, y, 55, VIOLETA, 55); racimo(im, x - lado * -20, y, lado, .8, mezcla(VIOLETA, AZUL, .3), 220, r)
    return im
def cerca():  # delante: roca oscura y grandes cristales solo en los 90 px de cada borde
    r = random.Random(4); im = capa()
    for lado in (-1, 1):
        pared(im, lado, 70, (7, 9, 30), 255, 50 + lado)
        for i in range(4):
            x = 26 if lado < 0 else W - 26; y = i * H / 4 + r.uniform(40, 200)
            col = r.choice([CIAN, MAGENTA, VIOLETA]); im = halo(im, x, y, 46, col, 55); racimo(im, x, y, lado, .85, mezcla(col, AZUL, .22), 245, r)
    return im

capas = {'Cueva_Capa_Cielo': fondo(), 'Cueva_Capa_Rios': rios(), 'Cueva_Capa_Medio': medio(), 'Cueva_Capa_Cerca': cerca()}
vista = Image.new('RGBA', (W, H))
for n, im in capas.items(): im.save(OUT + n + '.png'); vista = Image.alpha_composite(vista, im)
vista.crop((0, 300, W, 300 + int(W * 191 / 340))).resize((680, 382), Image.LANCZOS).save(OUT + 'Vista_CuevaCristalina.png')
