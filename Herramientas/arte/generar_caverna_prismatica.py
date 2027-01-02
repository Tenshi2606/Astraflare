"""Dibujos provisionales de la Caverna Prismatica, el Quiste de Magma y la Marca de Caceria (r80).
Uso: python3 Herramientas/arte/generar_caverna_prismatica.py [carpeta de prueba]. Todo mira hacia abajo, como los demas enemigos y balas."""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter

RAIZ = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
S = 4  # sobremuestreo
CIAN, VIOLETA, MAGENTA, NOCHE = (70, 225, 255), (140, 90, 255), (255, 70, 200), (58, 40, 110)
MAGMA, BRASA, ROCA = (255, 120, 30), (255, 215, 90), (90, 38, 40)
ENEMIGOS = 'assets/sprites/Enemigos/Constelacion1/CavernaPrismatica'

class Lienzo:
    def __init__(s, w, h=None):
        s.w, s.h = w, h or w
        s.im = Image.new('RGBA', (s.w * S, s.h * S), (0, 0, 0, 0))
    def capa(s, f, blur=0):
        c = Image.new('RGBA', s.im.size, (0, 0, 0, 0)); f(ImageDraw.Draw(c))
        if blur: c = c.filter(ImageFilter.GaussianBlur(blur * S))
        s.im = Image.alpha_composite(s.im, c)
    def p(s, pts): return [((x + s.w / 2) * S, (y + s.h / 2) * S) for x, y in pts]
    def gema(s, pts, color, a=255, borde=NOCHE, grosor=1.2):
        """Poligono facetado: un triangulo por lado, aclarado segun hacia donde mira."""
        cx, cy = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
        c = (cx - 0.12 * (max(x for x, _ in pts) - cx), cy - 0.15 * (max(y for _, y in pts) - cy))
        def f(d):
            for i, (x1, y1) in enumerate(pts):
                x2, y2 = pts[(i + 1) % len(pts)]
                mx, my = (x1 + x2) / 2 - cx, (y1 + y2) / 2 - cy; n = math.hypot(mx, my) or 1
                k = 0.78 + 0.5 * (-mx * 0.5 - my * 0.8) / n
                d.polygon(s.p([c, (x1, y1), (x2, y2)]), fill=tuple(min(255, int(v * k + (40 if k > 1 else 0))) for v in color) + (a,))
            q = s.p(pts); d.line(q + [q[0], q[1]], fill=borde + (a,), width=int(grosor * S), joint='curve')
        s.capa(f)
    def linea(s, pts, color, w, a=255): s.capa(lambda d: d.line(s.p(pts), fill=color + (a,), width=int(w * S), joint='curve'))
    def disco(s, x, y, r, color, a=255, blur=0, ry=None):
        ry = ry or r
        s.capa(lambda d: d.ellipse(s.p([(x - r, y - ry)]) [0] + s.p([(x + r, y + ry)])[0], fill=color + (a,)), blur)
    def aro(s, x, y, r, color, w, a=255, ini=0, fin=360): s.capa(lambda d: d.arc(s.p([(x - r, y - r)])[0] + s.p([(x + r, y + r)])[0], ini, fin, fill=color + (a,), width=int(w * S)))
    def nucleo(s, x, y, r, color, k=1.0):
        s.disco(x, y, min(r * 2 * k, r * 1.2 + 7), color, 120, r * 0.8); s.disco(x, y, r, color); s.disco(x - r * .2, y - r * .2, r * .5, (255, 255, 255), 235)
    def halo(s, color, fuerza=1.0, radio=3):
        """Resplandor alrededor de lo ya dibujado."""
        a = s.im.getchannel('A').filter(ImageFilter.GaussianBlur(radio * S)).point(lambda v: min(255, int(v * 0.75 * fuerza)))
        g = Image.new('RGBA', s.im.size, color + (0,)); g.putalpha(a); s.im = Image.alpha_composite(g, s.im)
    def guarda(s, ruta, alfa=1.0):
        im = s.im.resize((s.w, s.h), Image.LANCZOS)
        if alfa < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * alfa)))
        ruta = os.path.join(RAIZ, ruta); os.makedirs(os.path.dirname(ruta), exist_ok=True); im.save(ruta, optimize=True)

def giro(pts, ang, cx=0, cy=0):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]
espejo = lambda pts: [(-x, y) for x, y in pts]
def par(l, pts, color, **k): l.gema(pts, color, **k); l.gema(espejo(pts), color, **k)
def ala(l, pts, color, a=120):
    for q in (pts, espejo(pts)):
        l.capa(lambda d, q=q: d.polygon(l.p(q), fill=color + (a,)))
        l.linea(q + [q[0]], (225, 250, 255), 0.8, 200); l.linea([q[0], q[len(q) // 2]], (225, 250, 255), 0.6, 150)

# ---------- enemigos (128 x 128) ----------
def escarabajo(t=0, abre=0.0, brillo=0.6):
    l = Lienzo(128); f = [0, 14, 22, 12][t % 4]
    ala(l, giro([(10, -12), (56, -34), (60, -16), (44, 2), (14, 2)], f - 10, 10, -10), CIAN)
    l.gema([(0, -40), (20, -30), (24, 0), (16, 26), (0, 34), (-16, 26), (-24, 0), (-20, -30)], NOCHE, borde=(25, 16, 60))
    for i in range(3): par(l, giro([(18, -14 + i * 14), (34, -10 + i * 14), (38, 0 + i * 14), (22, -6 + i * 14)], abre * 10, 18, 0), VIOLETA)
    l.nucleo(0, 4, 5 + 6 * abre, MAGENTA, 0.6 + brillo)
    placa = [(1, -30), (26, -24), (34, 2), (26, 30), (10, 44), (1, 36)]
    par(l, giro(placa, -52 * abre, 6, -28), CIAN)
    par(l, giro([(8, -20), (20, -16), (24, 2), (16, 18), (8, 10)], -52 * abre, 6, -28), (150, 240, 255))
    l.gema([(-9, 34 - 6 * abre), (0, 28 - 6 * abre), (9, 34 - 6 * abre), (0, 58 - 8 * abre)], MAGENTA)
    l.halo(VIOLETA, 0.8); return l
def mantis(t=0, pose=0):  # pose 0 vuelo, 1 aviso (brazos en alto), 2 tajo
    l = Lienzo(128); f = [0, 10, 18, 8][t % 4]
    ala(l, giro([(4, -20), (40, -58), (52, -44), (30, -14), (6, -10)], f, 4, -18), MAGENTA, 110); ala(l, giro([(4, -12), (50, -22), (48, -8), (20, 0), (5, -4)], -f, 4, -10), VIOLETA, 110)
    l.gema([(0, -54), (6, -34), (7, -6), (0, 10), (-7, -6), (-6, -34)], VIOLETA)
    l.gema([(0, -14), (9, -4), (6, 14), (0, 20), (-6, 14), (-9, -4)], CIAN)
    a = {0: 0, 1: -62, 2: 38}[pose]
    brazo = giro([(8, 4), (26, -4), (30, 2), (12, 12)], a * .5, 8, 6); par(l, brazo, VIOLETA)
    hx, hy = brazo[2]; par(l, giro([(hx - 4, hy - 4), (hx + 8, hy + 4), (hx + 4, hy + 30), (hx - 10, hy + 48), (hx - 4, hy + 22)], a, hx, hy), MAGENTA if pose else CIAN)
    l.gema([(-14, 18), (0, 14), (14, 18), (6, 32), (0, 36), (-6, 32)], CIAN); 
    for x in (-8, 8): l.nucleo(x, 21, 3.2, MAGENTA, 1.2 if pose else .8)
    l.linea([(-4, 16), (-14, 2)], CIAN, 1.2); l.linea([(4, 16), (14, 2)], CIAN, 1.2)
    l.halo(MAGENTA if pose else VIOLETA, 1.1 if pose else .7); return l
def sifon(t=0, carga=0.0):
    l = Lienzo(128); f = [0, 16, 26, 14][t % 4]
    ala(l, giro([(6, -18), (58, -36), (62, -26), (14, -8)], f, 6, -14), CIAN, 130); ala(l, giro([(6, -10), (48, -6), (50, 4), (12, 0)], -f * .7, 6, -8), VIOLETA, 110)
    par(l, [(8, 6), (24, 18), (20, 32), (17, 20), (6, 12)], NOCHE)
    l.gema([(0, -50), (12, -42), (17, -28), (12, -14), (0, -8), (-12, -14), (-17, -28), (-12, -42)], VIOLETA)
    l.nucleo(0, -29, 6 + 5 * carga, CIAN, .8 + carga)
    l.gema([(0, -12), (10, -4), (8, 10), (0, 16), (-8, 10), (-10, -4)], CIAN)
    l.gema([(-4, 14), (0, 10), (4, 14), (2, 40), (0, 60), (-2, 40)], (235, 245, 255) if carga > .5 else MAGENTA)
    for x in (-5, 5): l.nucleo(x, 3, 2.4, MAGENTA, .7)
    if carga: l.nucleo(0, 58, 2 + 4 * carga, MAGENTA if carga < 1 else (255, 220, 255), 1 + carga)
    l.halo(CIAN, .6 + carga * .7); return l
def polilla(t=0, sacude=0):
    l = Lienzo(128); k = [1, .88, .74, .88][t % 4]; r = random.Random(t * 7 + sacude)
    for pts, c, (gx, gy, gr) in (([(4, -8), (22, -44), (52, -46), (60, -22), (40, 2), (8, 6)], VIOLETA, (38, -24, 12)), ([(4, 4), (34, 4), (46, 24), (30, 44), (12, 30)], MAGENTA, (28, 22, 8))):
        q = [(x * k, y + (2 * (-1) ** t if sacude else 0)) for x, y in pts]; par(l, q, c)
        for s in (-1, 1):
            for n, (cc, m) in enumerate(((NOCHE, 1), (CIAN, .78), ((230, 250, 255), .52), (NOCHE, .3))): l.disco(s * gx * k, gy, gr * m * k, cc, ry=gr * m)
    l.gema([(0, -24), (6, -12), (5, 16), (0, 30), (-5, 16), (-6, -12)], NOCHE); l.nucleo(0, -8, 4, CIAN, 1 + sacude * .4)
    l.linea([(-2, -22), (-12, -40)], CIAN, 1.3); l.linea([(2, -22), (12, -40)], CIAN, 1.3)
    if sacude:
        for _ in range(16): l.disco(r.uniform(-58, 58), r.uniform(-30, 58), r.uniform(.8, 2.2), r.choice([CIAN, MAGENTA, (235, 225, 255)]), 220)
    l.halo(VIOLETA, .8 + .4 * sacude); return l
def cangrejo(t=0, cierra=0.0, brillo=.6, tiro=0):
    l = Lienzo(128); b = [0, 2, 3, 2][t % 4]
    for x, d in ((-24, 0), (0, 3), (24, 1)): l.gema([(x, 34 + b + d), (x + 5, 42 + b + d), (x, 58 + b + d), (x - 5, 42 + b + d)], CIAN); 
    for i in range(3): par(l, [(24, -2 + i * 8), (42, 4 + i * 11), (40, 14 + i * 11), (22, 6 + i * 8)], NOCHE)
    l.gema([(-34, -6), (-20, -26), (20, -26), (34, -6), (28, 16), (12, 28), (-12, 28), (-28, 16)], VIOLETA)
    par(l, [(8, -26), (18, -42), (22, -24)], CIAN); l.gema([(-7, -26), (0, -46), (7, -26)], (180, 240, 255))
    l.nucleo(0, 4, 11 - 5 * cierra, MAGENTA, .7 + brillo)
    g = 70 * cierra
    pin = giro([(30, -8), (44, -26), (58, -14), (60, 8), (50, 22), (48, 4), (42, 2), (40, 18), (32, 8)], g, 30, -6)
    if cierra: pin = [(x - 14 * cierra, y + 6 * cierra) for x, y in pin]
    par(l, pin, CIAN)
    for s in (-1, 1):
        l.nucleo(s * 13, -14, 2.6, (255, 255, 255), .5)
        if tiro: l.nucleo(s * 47, 18, 5, MAGENTA, 1.3)
    l.halo(VIOLETA if cierra else MAGENTA, .7 + brillo * .4); return l
def cabeza(t=0, aviso=0):
    l = Lienzo(96); a = 10 * (t % 2)
    par(l, giro([(10, 20), (22, 24), (18, 42), (12, 32)], a, 10, 20), MAGENTA)
    l.linea([(-8, 14), (-22, 30), (-34, 26)], CIAN, 1.6); l.linea([(8, 14), (22, 30), (34, 26)], CIAN, 1.6)
    l.gema([(0, -30), (20, -20), (26, 2), (16, 22), (0, 28), (-16, 22), (-26, 2), (-20, -20)], CIAN)
    l.gema([(0, -20), (10, -10), (8, 6), (0, 12), (-8, 6), (-10, -10)], VIOLETA)
    for x in (-13, 13): l.nucleo(x, 8, 4.5, MAGENTA, 1.4 if aviso else .8)
    l.halo(MAGENTA if aviso else CIAN, 1.2 if aviso else .8); return l
def segmento(t=0, aviso=0, cola=0):
    l = Lienzo(64); a = 14 * (-1) ** t
    if not cola:
        for y in (-8, 6): par(l, giro([(12, y), (28, y + 2), (31, y + 9), (13, y + 6)], a, 12, y), MAGENTA if aviso else NOCHE)
        l.gema([(0, -22), (15, -10), (15, 10), (0, 22), (-15, 10), (-15, -10)], VIOLETA)
    else: l.gema([(0, 22), (12, 8), (8, -8), (0, -30), (-8, -8), (-12, 8)], VIOLETA)
    l.nucleo(0, 0, 5 + 2 * aviso, MAGENTA if aviso else CIAN, 1.3 if aviso else .7)
    l.halo(MAGENTA if aviso else CIAN, 1.2 if aviso else .6, 2); return l
def rota(base, n, k):
    """Muerte: destello y la figura se abre en fragmentos que se alejan y se apagan."""
    w = base.w; img = base.im.resize((w, w), Image.LANCZOS); sale = Image.new('RGBA', (w, w), (0, 0, 0, 0)); r = random.Random(5); q = k / (n - 1)
    for i in range(12):
        a = i * 30 + r.uniform(-8, 8); m = Image.new('L', (w * S, w * S), 0); c = w * S / 2; R = w * S
        ImageDraw.Draw(m).polygon([(c, c), (c + R * math.cos(math.radians(a)), c + R * math.sin(math.radians(a))), (c + R * math.cos(math.radians(a + 31)), c + R * math.sin(math.radians(a + 31)))], fill=255)
        t = Image.new('RGBA', (w, w), (0, 0, 0, 0)); t.paste(img, (0, 0), m.resize((w, w), Image.LANCZOS)); t = t.rotate(r.uniform(-50, 50) * q, resample=Image.BICUBIC)
        d = q * w * r.uniform(.16, .34); capa = Image.new('RGBA', (w, w), (0, 0, 0, 0)); capa.paste(t, (int(d * math.cos(math.radians(a + 15))), int(d * math.sin(math.radians(a + 15))))); sale = Image.alpha_composite(sale, capa)
    l = Lienzo(w); l.im = sale.resize((w * S, w * S), Image.BICUBIC)
    l.disco(0, 0, w * (.12 + .28 * q), (255, 235, 255), int(230 * (1 - q)), w * .05); l.aro(0, 0, w * (.12 + .34 * q), CIAN, 2.5, int(255 * (1 - q)))
    l.alfa = 1 - .75 * q; return l

def enemigos():
    A = {
     'Escarabajo_Geodico': {'Idle': [escarabajo(t) for t in range(4)], 'Abriendo': [escarabajo(t, a) for t, a in enumerate((.2, .55, .85))], 'Abierto': [escarabajo(0, 1, .8), escarabajo(2, 1, 1.2)],
        'Ataque': [escarabajo(1, 1.1, 1.8), escarabajo(3, 1, 1.4)], 'Cerrando': [escarabajo(t, a) for t, a in enumerate((.8, .45, .15))]},
     'Mantis_Prismatica': {'Idle': [mantis(t) for t in range(4)], 'Aviso': [mantis(0, 1), mantis(2, 1)], 'Ataque': [mantis(1, 2), mantis(3, 2)]},
     'Sifon_Luminico': {'Idle': [sifon(t) for t in range(4)], 'Aviso': [sifon(t, c) for t, c in enumerate((.25, .5, .75, .95))], 'Ataque': [sifon(1, 1.2), sifon(3, 1)]},
     'Polilla_Geoda': {'Idle': [polilla(t) for t in range(4)], 'Aviso': [polilla(t, 1) for t in range(3)], 'Ataque': [polilla(2), polilla(0)]},
     'Ciempies_Celeste': {'Idle': [cabeza(0), cabeza(1)], 'Aviso': [cabeza(0, 1), cabeza(1, 1)]},
     'Ciempies_Segmento': {'Idle': [segmento(0), segmento(1)], 'Aviso': [segmento(0, 1), segmento(1, 1)], 'Cola': [segmento(0, 0, 1)]},
     'Cangrejo_Cuarzo': {'Idle': [cangrejo(t) for t in range(4)], 'Cerrando': [cangrejo(t, c) for t, c in enumerate((.3, .7))], 'Cerrado': [cangrejo(0, 1, .2), cangrejo(2, 1, .4)],
        'Abriendo': [cangrejo(t, c, 1.2) for t, c in enumerate((.7, .35, .1))], 'Abierto': [cangrejo(1, 0, 1.6), cangrejo(3, 0, 2)], 'Ataque': [cangrejo(0, 0, .8, 1), cangrejo(1, 0, .6, 1)]}}
    for n, an in A.items():
        if n != 'Ciempies_Segmento': an['Dead'] = [rota(next(iter(an.values()))[0], 6, k) for k in range(6)]
        for a, fr in an.items():
            for i, l in enumerate(fr): l.guarda(f'{ENEMIGOS}/{n}/{n}_{a}_{i:02d}.png', getattr(l, 'alfa', 1))

# ---------- proyectiles (miran hacia abajo) ----------
def bala(w, h, pts, color, halo, claro=None):
    l = Lienzo(w, h); l.gema(pts, color, borde=(255, 255, 255), grosor=.8)
    if claro: l.gema([(x * .45, y * .55) for x, y in pts], claro, borde=claro, grosor=.2)
    l.halo(halo, 1.4, 2.5); return l
def proyectiles():
    def g(n, fr):
        for i, l in enumerate(fr): l.guarda(f'assets/sprites/Proyectiles/ProyectilesEnemigos/ProyectilesEnemigos_{n}_{i:02d}.png')
    B = (240, 250, 255)
    g('EsquirlaGeoda', [bala(28, 44, [(0, 16), (7, 2), (4, -14), (-4, -14), (-7, 2)], CIAN, CIAN, B)])
    g('CuchillaPrisma', [bala(48, 40, [(-18, -8), (0, 14), (18, -8), (9, 0), (0, 3), (-9, 0)], MAGENTA, MAGENTA)])
    g('PerlaGeoda', [bala(36, 36, giro([(12 * math.cos(math.radians(a)), 12 * math.sin(math.radians(a))) for a in range(0, 360, 45)], k), VIOLETA, VIOLETA, B) for k in (0, 22)])
    g('EspinaCeleste', [bala(20, 48, [(0, 19), (4, -4), (0, -18), (-4, -4)], (120, 240, 255), CIAN, B)])
    g('CuarzoPinza', [bala(36, 48, [(0, 18), (10, 6), (8, -12), (0, -18), (-8, -12), (-10, 6)], (225, 200, 255), MAGENTA, B)])
    l = Lienzo(24, 24); l.disco(0, 0, 6, MAGENTA, 150, 2); l.gema([(0, -6), (4, 0), (0, 6), (-4, 0)], CIAN, 170, borde=CIAN, grosor=.3); g('EstelaPrisma', [l])
    polvo = []
    for k in range(3):  # zona de polvo: borde claro que marca el alcance
        l = Lienzo(128); r = random.Random(3); l.disco(0, 0, 46, VIOLETA, 105, 6); l.disco(0, 0, 34, MAGENTA, 70, 8)
        for _ in range(46):
            a, d, z = r.uniform(0, 360) + k * 14, r.uniform(4, 50), r.uniform(1.5, 4); x, y = d * math.cos(math.radians(a)), d * math.sin(math.radians(a))
            l.gema([(x, y - z), (x + z * .6, y), (x, y + z), (x - z * .6, y)], r.choice([CIAN, MAGENTA, (225, 210, 255)]), 230, borde=(255, 255, 255), grosor=.2)
        l.aro(0, 0, 53, (235, 215, 255), 1.6, 190); polvo.append(l)
    g('PolvoGeoda', polvo)
    for n, w, a in (('RayoLumenAviso', 3, 240), ('RayoLumen', 7, 255)):  # rayo: origen arriba, 700 px hacia abajo
        fr = []
        for k in range(2):
            l = Lienzo(32, 700)
            if n == 'RayoLumen': l.linea([(0, -350), (0, 350)], MAGENTA, 13 + 3 * k, 170); l.im = l.im.filter(ImageFilter.GaussianBlur(3 * S)); l.linea([(0, -350), (0, 350)], CIAN, w + k); l.linea([(0, -350), (0, 350)], (255, 255, 255), 3)
            else:
                for y in range(-350 + 14 * k, 350, 28): l.linea([(0, y), (0, y + 15)], MAGENTA, w + k * .4, a)
            fr.append(l)
        g(n, fr)

# ---------- Quiste de Magma, su calor, su municion y la marca ----------
def quiste(t=0, modo='Base', tiro=0):
    # El canon mira hacia arriba: el juego gira el dibujo entero hacia el objetivo. Boca = punta (puntos Boca / Boca2 del objeto).
    l = Lienzo(80); k = [0, .8, 1.4, .8][t % 4]; r = 14 + k; z = 4 * tiro  # z: retroceso del tiro
    FUEGO = {'Base': BRASA, 'Torreta': BRASA, 'Francotirador': MAGENTA}[modo]
    def canon(x, ancho, punta):
        l.gema([(x - ancho, -8 + z), (x + ancho, -8 + z), (x + ancho * .8, punta + z), (x - ancho * .8, punta + z)], (135, 72, 62), borde=(40, 14, 16))
        l.gema([(x - ancho * 1.25, punta + 5 + z), (x + ancho * 1.25, punta + 5 + z), (x + ancho * 1.25, punta + z), (x - ancho * 1.25, punta + z)], (175, 96, 74), borde=(40, 14, 16))
        l.nucleo(x, punta + z, ancho * .5 + 2.4 * tiro, FUEGO, 1)
    ojo = {'Base': BRASA, 'Torreta': (255, 60, 40), 'Francotirador': MAGENTA}[modo]
    for a in range(20, 380, 60):
        x, y = math.cos(math.radians(a + 6 * k)), math.sin(math.radians(a + 6 * k)); l.gema([(x * r - y * 4, y * r + x * 4), (x * (r + 8), y * (r + 8)), (x * r + y * 4, y * r - x * 4)], ROCA, borde=(40, 14, 16))
    l.gema([(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 360, 36)], ROCA, borde=(40, 14, 16))
    for a in (30, 105, 170, 250, 320): l.linea([(6 * math.cos(math.radians(a)), 6 * math.sin(math.radians(a))), (r * math.cos(math.radians(a + 12)), r * math.sin(math.radians(a + 12)))], MAGMA, 1.8)
    if modo == 'Base': canon(0, 5, -27)
    if modo == 'Torreta':
        for x in (-7, 7): canon(x, 3.6, -29)
    if modo == 'Francotirador': canon(0, 3.2, -36)
    l.nucleo(0, 0, 6 + tiro * 2, ojo, .9 + tiro * .6); l.disco(0, -1 - tiro, 1.8, (60, 10, 20))
    l.halo(MAGMA, .8 + tiro * .6, 2.5); return l
def jugador():
    c = 'assets/sprites/Mejoras/QuisteMagma/'
    for m in ('Base', 'Torreta', 'Francotirador'):
        for i in range(4): quiste(i, m).guarda(f'{c}QuisteMagma_{m}_{i:02d}.png')
        for i in range(2): quiste(i, m, 1 - i * .5).guarda(f'{c}QuisteMagma_{m}Tiro_{i:02d}.png')
    for i in range(5): l = rota(quiste(0), 5, i); l.guarda(f'{c}QuisteMagma_Muere_{i:02d}.png', l.alfa)
    for i in range(6):  # explosion Nv3 (la zona de dano es Hab_EsferaFuego_Radio)
        q = i / 5; l = Lienzo(160); l.disco(0, 0, 20 + 48 * q, MAGMA, int(230 * (1 - q)), 5); l.disco(0, 0, 14 + 26 * q, BRASA, int(255 * (1 - q)), 3); l.aro(0, 0, 22 + 54 * q, (255, 90, 40), 5 * (1 - q) + 1, int(255 * (1 - q * .8)))
        for a in range(0, 360, 40):
            x, y = (18 + 56 * q) * math.cos(math.radians(a + 9 * i)), (18 + 56 * q) * math.sin(math.radians(a + 9 * i)); z = 5 * (1 - q) + 1.5; l.gema([(x, y - z), (x + z, y), (x, y + z), (x - z, y)], ROCA if a % 80 else MAGMA, int(255 * (1 - q * .7)))
        l.guarda(f'{c}QuisteMagma_Explota_{i:02d}.png')
    for n, (w, h, z, col, hal) in {'Base': (40, 60, 8, MAGMA, (255, 60, 20)), 'Torreta': (28, 48, 5.5, BRASA, (255, 60, 40)), 'Francotirador': (40, 104, 7, (255, 110, 200), MAGENTA)}.items():
        for i in range(2):  # cometa: cola que se apaga, cuerpo de color y nucleo casi blanco para que resalte de noche
            l = Lienzo(w, h); p = -h / 2 + z + 6; cola = h - z - 12
            for k in range(8, 0, -1): l.disco((k % 2 - .5) * (2 * i - 1) * 2, p + cola * k / 8, z * (1 - k / 9), hal if k > 3 else col, int(230 * (1 - k / 10)), 1)
            l.gema([(0, p - z - 3), (z, p), (z * .7, p + z), (-z * .7, p + z), (-z, p)], col, borde=(255, 235, 170), grosor=1.2); l.nucleo(0, p, z * .55 + i * .6, (255, 255, 225), 1.4)
            l.halo(hal, 1.3, 3); l.guarda(f'{c}QuisteProyectil_{n}_{i:02d}.png')
    for i in range(11):  # barra de vida: 0 vacia ... 10 llena
        l = Lienzo(44, 10); l.linea([(-19, 0), (19, 0)], (255, 220, 120), 7); l.linea([(-18, 0), (18, 0)], (30, 14, 20), 5)
        if i: l.linea([(-18, 0), (-18 + 3.6 * i, 0)], (255, 70, 50) if i < 4 else (255, 150, 40), 5)
        l.guarda(f'{c}QuisteVida_{i:02d}.png')
    for i in range(13):  # rueda de calor: 0 vacia ... 12 llena
        q = i / 12; l = Lienzo(32); l.aro(0, 0, 11, (20, 12, 30), 5, 190); col = (int(90 + 165 * q), int(220 - 170 * q), int(255 - 215 * q))
        if i: l.aro(0, 0, 10.4, col, 3.4, 255, -90, -90 + 360 * q)
        l.guarda(f'{c}QuisteCalor_{i:02d}.png')
    for i in range(4):  # Marca de Caceria: mira magenta abierta por dentro para no tapar al enemigo
        l = Lienzo(96); z = i * 11.25
        for a in range(0, 360, 90): l.aro(0, 0, 34, MAGENTA, 3, 255, a + z + 14, a + z + 76)
        for a in range(0, 360, 90): l.gema(giro([(0, -44), (6, -34), (0, -22 - (i % 2) * 2), (-6, -34)], a + z), (255, 150, 225), borde=(120, 10, 80))
        l.halo(MAGENTA, 1, 2.5); l.guarda(f'assets/sprites/Efectos/VFX_MarcaCaceria/VFX_MarcaCaceria_{i:02d}.png')
    iconos()

def iconos():
    """Icono (icono_*) y carta en gris pixelado, como las demas, de las cuatro mejoras nuevas."""
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
    marca = Image.open(os.path.join(RAIZ, 'assets/sprites/Efectos/VFX_MarcaCaceria/VFX_MarcaCaceria_00.png')).convert('RGBA')
    dibujo = lambda l: (lambda im: im.crop(im.getbbox()))(l.im)
    for n, im, ref, sal in (('MarcaCaceria', marca.crop(marca.getbbox()), 'CartaMejora_Resonancia_01', 'CartaMejora_MarcaCaceria_01'), ('QuisteMagma', dibujo(quiste(0)), 'CartaMejora_Resonancia_01', 'CartaMejora_QuisteMagma_01'),
            ('QuisteTorreta', dibujo(quiste(0, 'Torreta', .4)), 'Fusion_JauriaAstral', 'Fusion_QuisteTorreta'), ('QuisteFrancotirador', dibujo(quiste(0, 'Francotirador', .4)), 'Fusion_JauriaAstral', 'Fusion_QuisteFrancotirador')):
        k = min(60 / im.width, 60 / im.height); ic = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); lienzo = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        lienzo.alpha_composite(ic, ((64 - ic.width) // 2, (64 - ic.height) // 2)); ruta = os.path.join(RAIZ, f'assets/sprites/Interfaz/IconosMejoras/icono_{n}.png'); os.makedirs(os.path.dirname(ruta), exist_ok=True); lienzo.save(ruta, optimize=True)
        carta = Image.open(os.path.join(base, f'assets/sprites/Interfaz/CartaMejora/{ref}.png')).convert('RGBA')
        for y in range(18, 164):  # borra el dibujo: el fondo del marco es liso por fila
            for x in range(16, 184): carta.putpixel((x, y), carta.getpixel((15, y)))
        k = min(34 / im.width, 34 / im.height); peq = im.resize((round(im.width * k), round(im.height * k)), Image.BOX)
        gris = peq.convert('L'); m = max(1, gris.getextrema()[1]); gris = gris.point(lambda v: min(255, 95 + v * 170 // m)); alfa = peq.getchannel('A').point(lambda v: 255 if v > 110 else 0)
        peq = Image.merge('RGBA', (gris, gris, gris, alfa)).resize((peq.width * 4, peq.height * 4), Image.NEAREST); carta.alpha_composite(peq, (100 - peq.width // 2, 90 - peq.height // 2))
        ruta = os.path.join(RAIZ, f'assets/sprites/Interfaz/CartaMejora/{sal}.png'); os.makedirs(os.path.dirname(ruta), exist_ok=True); carta.save(ruta, optimize=True)

if __name__ == '__main__':
    enemigos(); proyectiles(); jugador()
