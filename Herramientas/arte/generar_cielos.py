"""Arte PROVISIONAL de Cielo I (Archipielago Celeste) y Cielo II (Frontera Celestial) (r89). Uso: python3 Herramientas/arte/generar_cielos.py [carpeta de prueba]"""
from arte_mundos import *
A, F = 'ArchipielagoCeleste', 'FronteraCelestial'
NUBE, GRIS, TURQ, ORO, MAR, CORAL, LATON, PIEDRA = (238, 244, 255), (150, 170, 200), (70, 205, 215), (255, 205, 80), (40, 70, 130), (255, 110, 90), (196, 140, 70), (150, 142, 130)
NOCHE, AURO, MALVA, ESTR, RAYO, TINTA, ROSA = (30, 34, 80), (90, 255, 190), (170, 110, 255), (255, 240, 170), (150, 215, 255), (22, 20, 46), (255, 130, 210)
espejado = lambda p: [(-x, y) for x, y in p]
def nube(l, x, y, r, c=NUBE, sombra=GRIS, n=6, t=0):
    b = [(x + r * .95 * math.cos(i * 6.283 / n), y + r * .5 * math.sin(i * 6.283 / n) + 1.5 * seno(t, i), r * (.52 + .12 * math.sin(i * 2.4))) for i in range(n)]
    for a, d, q in b: l.disco(a, d + r * .12, q, sombra)
    for a, d, q in b: l.disco(a, d - r * .06, q * .92, c)
    l.disco(x, y, r * .6, c)

# ---------- Cielo I ----------
def planeador(t=0, inc=0):
    """Ala delta de plumas, sin cuerpo marcado."""
    l = Lienzo(144, 96); f = 3 * seno(t) + 9 * inc
    for i in range(5): par(l, giro([(8 + i * 11, -18 - i * 2), (20 + i * 11, -20 - i * 2), (16 + i * 9, 14 - i * 5), (8 + i * 9, 12 - i * 4)], f * .4), [NUBE, TURQ][i % 2], grosor=1.1)
    par(l, [(0, -26), (64, -34 + f), (68, -26 + f), (34, -14), (0, -8)], TURQ, grosor=1.6); l.gema([(0, -30), (8, -12), (5, 20), (0, 38), (-5, 20), (-8, -12)], ORO, grosor=1.5)
    for s in (-1, 1): l.disco(s * 3.5, 18, 2.2, MAR)
    l.halo(TURQ, .5 + .5 * inc); return l
def avispa(t=0, carga=0.0):
    l = Lienzo(112, 128); f = [0, 26, 40, 20][t % 4]
    for y, w in ((-26, 44), (-12, 36)): ala(l, giro([(6, y), (w, y - 20), (w + 8, y - 8), (w - 8, y + 4)], f - 16, 6, y), (210, 245, 255), 150)
    nube(l, 0, -30, 15, t=t)
    for i, (y, w) in enumerate(((-16, 13), (-4, 15), (8, 13), (20, 9))): l.gema([(-w, y - 5), (w, y - 5), (w * .9, y + 6), (-w * .9, y + 6)], ORO if i % 2 == 0 else MAR, grosor=1.3)
    l.gema([(-5, 26), (5, 26), (0, 52 + 7 * carga)], CORAL if carga else MAR, grosor=1.4)
    for s in (-1, 1): l.nucleo(s * 8, -34, 4.5, CORAL if carga else MAR, .5 + carga); l.linea([(s * 4, -44), (s * 11, -56)], MAR, 2)
    l.halo(CORAL if carga else ORO, .5 + .6 * carga); return l
def tortuga(t=0, abre=0.0):
    """Caparazon de piedra colgado de un globo, con cuatro canones."""
    l = Lienzo(144); b = 2 * seno(t)
    l.disco(0, -36 + b, 30, CORAL, 255, 0, 26); par(l, [(0, -62 + b), (14, -58 + b), (18, -36 + b), (10, -14 + b), (0, -11 + b)], ORO, grosor=1.2)
    for s in (-1, 1): l.linea([(s * 18, -18 + b), (s * 24, 6)], LATON, 2)
    if abre > .1 or abre == 0:
        for s in (-1, 1): l.gema([(s * 34, 26), (s * (46 + 8 * abre), 34 + b), (s * (40 + 6 * abre), 44 + b), (s * 28, 36)], TURQ)
    l.gema([(-38, 20), (-26, -2), (0, -10), (26, -2), (38, 20), (28, 42), (0, 50), (-28, 42)], PIEDRA, grosor=2.2)
    for p in ([(0, -4), (13, 4), (13, 20), (0, 28), (-13, 20), (-13, 4)], [(18, 4), (30, 16), (24, 32), (16, 24)], [(-18, 4), (-30, 16), (-24, 32), (-16, 24)]): l.gema(p, TURQ if abre else (110, 120, 128), grosor=1.3)
    if abre:
        for a in (0, 90, 180, 270): l.gema([(x, y + 14) for x, y in giro([(-6, 22), (6, 22), (8, 22 + 20 * abre), (-8, 22 + 20 * abre)], a)], LATON, grosor=1.5)
        l.nucleo(0, 13, 6 + 4 * abre, ORO, 1); l.gema([(-9, 46), (9, 46), (11, 58), (0, 66), (-11, 58)], TURQ); [l.disco(s * 5, 57, 2.4, MAR) for s in (-1, 1)]
    l.halo(ORO if abre else GRIS, .4 + .5 * abre); return l
def gaviota(t=0, aleteo=0):
    """Alas en M con puntas de tormenta."""
    l = Lienzo(160, 112); f = [0, 10, 18, 9][t % 4] + 20 * aleteo
    for s in (1, -1):
        m = lambda p: [(s * x, y) for x, y in giro(p, -f * .5, 6, 0)]
        l.gema(m([(5, -6), (30, -34), (44, -32), (28, 0), (8, 10)]), NUBE, grosor=1.5); l.gema(m([(30, -34), (72, -6 + f * .4), (74, 6 + f * .4), (44, -14), (28, 0)]), GRIS, grosor=1.5); l.gema(m([(58, -14 + f * .3), (74, 2 + f * .4), (70, 12 + f * .4), (52, -6)]), MAR, grosor=1)
    l.gema([(0, -20), (11, -4), (9, 20), (0, 30), (-9, 20), (-11, -4)], NUBE, grosor=1.6); par(l, [(0, -18), (10, -38), (4, -40), (0, -30)], MAR); l.gema([(-5, 26), (5, 26), (0, 44)], ORO)
    for s in (-1, 1): l.disco(s * 5, 17, 2.8, CORAL if aleteo else MAR)
    l.halo(TURQ if aleteo else GRIS, .5 + .6 * aleteo); return l
def nubeviva(t=0, oscura=0.0, dispersa=0.0):
    l = Lienzo(144, 128); c = tuple(int(a + (b - a) * oscura) for a, b in zip(NUBE, (92, 100, 140))); q = tuple(int(a + (b - a) * oscura) for a, b in zip(GRIS, MAR))
    if dispersa:
        for i in range(6): a = i * 1.047 + t; nube(l, (18 + 34 * dispersa) * math.cos(a), (14 + 30 * dispersa) * math.sin(a), 13 - 5 * dispersa, c, q, 4, t)
    else: nube(l, 0, -4, 40 + 1.5 * seno(t), c, q, 8, t); nube(l, 0, 16, 30, c, q, 6, t + 1)
    k = 1 - .5 * dispersa
    for s in (-1, 1): l.disco(s * 15 * k, 0, 8 * k, MAR); l.disco(s * 15 * k, 1, 4 * k, ORO if oscura else BLANCO); l.linea([(s * 24 * k, -12 - 4 * oscura), (s * 8 * k, -8 + 4 * oscura)], MAR, 3.2)
    l.disco(0, 18 * k, 6 * k, MAR, 255, 0, (3 + 4 * oscura) * k)
    if oscura > .5: [rayo(l, s * 20, 30, s * 26, 54, ORO, 2.4, 4, 6, t + s) for s in (-1, 1)]
    l.halo(ORO if oscura > .5 else TURQ, .4 + .6 * oscura); return l
def automata(t=0, luz=0, dispara=0):
    l = Lienzo(144, 128); g = t * 40
    for s in (-1, 1):
        l.linea([(s * 14, -20), (s * 44, -34)], LATON, 5); p = [(s * 46 + 24 * math.cos(math.radians(g)) * k, -40) for k in (-1, 1)]; l.linea(p, NUBE, 4); l.disco(s * 46, -40, 24, NUBE, 50, 0, 6); l.nucleo(s * 46, -38, 4, TURQ)
        y = 8 - 7 * dispara; l.gema([(s * 26 - 9, -12), (s * 26 + 9, -12), (s * 26 + 9, 24 + y), (s * 26 - 9, 24 + y)], MAR, grosor=1.6); l.gema([(s * 26 - 11, 22 + y), (s * 26 + 11, 22 + y), (s * 26 + 8, 36 + y), (s * 26 - 8, 36 + y)], LATON, grosor=1.5); l.nucleo(s * 26, 32 + y, 3 + 3 * (luz > 0), CORAL if luz else MAR, .4 + luz)
    l.gema([(-18, -36), (18, -36), (24, -10), (14, 24), (-14, 24), (-24, -10)], LATON, grosor=2.2); l.gema([(-10, -26), (10, -26), (13, -10), (7, 8), (-7, 8), (-13, -10)], PIEDRA, grosor=1.2)
    for k in range(3): l.disco(-8 + 8 * k, 15, 3, CORAL if luz > k / 3 else MAR)
    l.nucleo(0, -12, 7, TURQ, 1); l.gema([(-8, 24), (8, 24), (0, 42)], MAR); l.halo(CORAL if luz else TURQ, .45 + .4 * luz); return l
def grifo(t=0, fase=1, gesto=0.0, picado=0, golpe=0):
    """Cabeza de aguila, garras y cuatro alas. 240 x 200."""
    l = Lienzo(240, 200); f = [0, 10, 18, 9][t % 4] - 20 * gesto + 34 * picado; c = [NUBE, (250, 226, 170), (255, 190, 150)][fase - 1]
    for k in (1, 0):
        for s in (1, -1):
            m = lambda p: [(s * x, y) for x, y in giro(p, f * (1 - .3 * k), 14, -14)]
            for i in range(6): l.gema(m([(26 + i * 13, -40 + k * 22), (40 + i * 13, -42 + k * 22), (44 + i * 11, 4 - i * 5 + k * 24), (30 + i * 11, 6 - i * 4 + k * 24)]), c if i % 2 else (TURQ if k else ORO), grosor=1.3)
            l.gema(m([(12, -34 + k * 20), (60, -56 + k * 24), (112, -42 + k * 24), (110, -30 + k * 24), (58, -30 + k * 22), (14, -12 + k * 20)]), c if k == 0 else GRIS, grosor=2)
    l.gema([(0, -50), (22, -34), (24, 6), (12, 34), (-12, 34), (-24, 6), (-22, -34)], LATON, grosor=2.2); l.linea([(0, -48), (8 * seno(t), -70), (-6 * seno(t), -88)], LATON, 5); l.nucleo(-6 * seno(t), -88, 6, ORO)
    par(l, [(12, 20), (30, 30), (26, 50 + 8 * gesto), (18, 40)], ORO); [l.linea([(s * 24, 46), (s * (24 + k * 6), 62 + 8 * gesto)], MAR, 3) for s in (-1, 1) for k in (-1, 0, 1)]
    l.nucleo(0, -10, 9 + 3 * gesto, TURQ, 1); l.gema([(-20, 26), (0, 16), (20, 26), (18, 50), (0, 60), (-18, 50)], c, grosor=2); par(l, [(10, 20), (26, 4), (20, 28)], ORO); l.gema([(-9, 52), (9, 52), (3, 76), (0, 84), (-4, 72)], ORO, grosor=1.6)
    for s in (-1, 1): l.nucleo(s * 9, 42, 4, BLANCO if golpe else [MAR, CORAL, CORAL][fase - 1], .8)
    l.halo([TURQ, ORO, CORAL][fase - 1], .5 + .4 * gesto, 4); return l
def leviatan(t=0, fase=1, boca=0.0, picado=0, golpe=0):
    """Ballena-serpiente con islas en el lomo; solo asoma cabeza y cuello. 260 x 210."""
    boca = max(boca, .6 * picado); l = Lienzo(260, 210); b = 3 * seno(t); c = [(96, 140, 190), (84, 116, 172), (74, 92, 150)][fase - 1]
    for i in range(4): y = -78 + i * 20; w = 52 + i * 9; l.gema([(-w, y), (0, y - 12), (w, y), (w - 4, y + 22), (0, y + 28), (-w + 4, y + 22)], c, grosor=2)
    for s in (-1, 1): l.gema([(s * 66, -20), (s * 118, -44 + 5 * seno(t, 1)), (s * 124, -18 + 5 * seno(t, 1)), (s * 92, 14), (s * 66, 16)], MAR, grosor=2); l.linea([(s * 70, -10), (s * 114, -30)], TURQ, 2.5)
    for x, y in ((-30, -78), (34, -66), (0, -94)): l.gema([(x - 18, y), (x + 18, y), (x + 6, y + 16), (x - 6, y + 16)], PIEDRA, grosor=1.2); l.gema([(x - 18, y), (x - 8, y - 9), (x + 8, y - 9), (x + 18, y)], (100, 190, 120), grosor=1.2)
    l.gema([(-74, 4), (-50, -26), (0, -36), (50, -26), (74, 4), (66, 42 + b), (36, 66 + b), (0, 74 + b), (-36, 66 + b), (-66, 42 + b)], c, grosor=2.6)
    h = 7 + 17 * boca; poli(l, [(-44, 42 + b), (0, 34 + b), (44, 42 + b), (26, 46 + h + b), (0, 50 + h + b), (-26, 46 + h + b)], TINTA); l.nucleo(0, 46 + b + h * .3, 5 + 11 * boca, TURQ if fase < 3 else ORO, 1)
    for x in range(-34, 35, 11): poli(l, [(x - 4, 39 + b + abs(x) * .08), (x + 4, 39 + b + abs(x) * .08), (x, 48 + b)], NUBE)
    for s in (-1, 1):
        l.nucleo(s * 46, 8 + b, 7, BLANCO if golpe else [TURQ, ORO, CORAL][fase - 1], 1); l.linea([(s * 58, -4), (s * 34, 0)], MAR, 4); l.linea([(s * 60, 30 + b), (s * 92, 46 + 6 * seno(t)), (s * 104, 78 + 8 * seno(t, 1))], TURQ, 4)
    par(l, [(4, -30), (20, -22), (12, 10), (2, 14)], TURQ); [nube(l, s * (92 + 4 * seno(t)), -82 + 12 * s, 24, t=t) for s in (-1, 1)]
    l.halo([TURQ, ORO, CORAL][fase - 1], .5 + .5 * boca, 4); return l

# ---------- Cielo II ----------
def errante(t=0, k=0.0):
    l = Lienzo(112)
    for i in range(6): a = i * 1.047 + t * .5; rayo(l, 0, 0, (30 + 14 * k) * math.cos(a), (30 + 14 * k) * math.sin(a), RAYO if i % 2 else MALVA, 2.4, 5, 8, t * 9 + i)
    l.gema(regular(4, 20, t * .4), NOCHE, borde=RAYO, grosor=1.8); l.nucleo(0, 0, 10 + 4 * k, RAYO, 1); [l.disco(s * 4, 1, 2, TINTA) for s in (-1, 1)]; l.halo(RAYO, .8 + .5 * k); return l
def eter(t=0, k=0.0):
    """Velo con una constelacion dibujada."""
    l = Lienzo(160, 128); b = 8 * seno(t)
    for c, e in ((MALVA, 0), (NOCHE, 8)): l.gema([(0, -40 + e), (34, -30 + e), (74 - e, -8 + b), (52 - e, 8 + b), (40, 30 - e + b), (18, 20), (0, 46 - e), (-18, 20), (-40, 30 - e + b), (-52 + e, 8 + b), (-74 + e, -8 + b), (-34, -30 + e)], c, 220, grosor=1.6)
    p = [(-46, 0 + b * .6), (-26, -14), (-8, 2), (10, -16), (28, -4), (48, 2 + b * .6)]; l.linea(p, AURO, 1.4, 200); [l.nucleo(x, y, 2.6 + 2 * k, ESTR, 1) for x, y in p]
    l.linea([(0, 40), (5 * seno(t), 54), (-4 * seno(t), 62)], AURO, 3); [l.nucleo(s * 9, 24, 3.4, AURO, 1) for s in (-1, 1)]; l.halo(AURO if k else MALVA, .6 + .6 * k); return l
def cuervo(t=0, pico=0):
    l = Lienzo(144, 112); f = [0, 16, 26, 12][t % 4] if not pico else 50
    for s in (1, -1):
        m = lambda p: [(s * x, y) for x, y in giro(p, f, 6, -6)]
        for i in range(5): l.gema(m([(16 + i * 11, -26), (28 + i * 11, -28), (30 + i * 10, 14 - i * 7), (22 + i * 10, 16 - i * 7)]), (58, 48, 120) if i % 2 else NOCHE, borde=MALVA, grosor=1.6)
        l.gema(m([(6, -14), (30, -36), (68, -34), (64, -22), (30, -18), (8, 2)]), (70, 56, 140), borde=MALVA, grosor=2.2); [l.disco(*m([(24 + i * 14, -28)])[0], 1.8, ESTR) for i in range(3)]
    l.gema([(0, -30), (11, -12), (9, 14), (0, 26), (-9, 14), (-11, -12)], TINTA, borde=MALVA, grosor=1.6); par(l, [(1, -26), (12, -46), (4, -48)], NOCHE); l.gema([(-6, 20), (6, 20), (0, 46)], ESTR, grosor=1.2)
    for s in (-1, 1): l.nucleo(s * 5, 13, 3, ROSA if pico else AURO, 1)
    l.halo(ROSA if pico else MALVA, .8); return l
def tormenta(t=0, k=0.0):
    l = Lienzo(144); nube(l, 0, 0, 38, (74, 78, 130), NOCHE, 8, t)
    for i, (a, c) in enumerate(((20, MALVA), (-35, RAYO))): p = giro(regular(36, 60, 0, 17), a + t * 6); l.linea(p + [p[0]], c, 4, 235); l.linea(p + [p[0]], BLANCO, 1, 170)
    l.disco(0, 0, 22, TINTA); l.nucleo(0, 0, 11 + 6 * k, RAYO, 1); [rayo(l, 0, 0, 44 * math.cos(a), 44 * math.sin(a), RAYO, 1.6 + 1.5 * k, 5, 7, t * 7 + int(a * 9)) for a in (.785, 2.356, 3.927, 5.498)]
    l.halo(RAYO, .6 + .7 * k); return l
def cabeza_dragon(t=0, k=0.0):
    l = Lienzo(128); b = 4 * seno(t)
    for s in (-1, 1): l.linea([(s * 14, 10), (s * 38, 18 + b), (s * 50, 2 + b)], AURO, 3); l.gema([(s * 12, -18), (s * 26, -52), (s * 30, -24), (s * 20, -6)], ESTR, grosor=1.4); l.gema([(s * 20, -6), (s * 40, -16), (s * 34, 10), (s * 20, 12)], MALVA, grosor=1.3)
    l.gema([(-20, -28), (20, -28), (26, 0), (15, 30), (9, 50), (-9, 50), (-15, 30), (-26, 0)], (60, 120, 190), grosor=2); par(l, [(2, -22), (14, -18), (10, 20), (2, 30)], AURO)
    for s in (-1, 1): l.nucleo(s * 14, 2, 4.5, ROSA if k else ESTR, 1)
    if k: l.nucleo(0, 48, 4 + 7 * k, AURO, 1)
    l.halo(AURO, .6 + .5 * k); return l
def segmento(t=0, k=0.0):
    l = Lienzo(88); b = 3 * seno(t)
    for s in (-1, 1): l.gema([(s * 18, -12), (s * 38, -18 + b), (s * 34, 4 + b), (s * 18, 12)], MALVA, grosor=1.3)
    l.gema([(-20, -22), (0, -28), (20, -22), (24, 4), (14, 26), (-14, 26), (-24, 4)], (60, 120, 190), grosor=1.8); l.gema([(0, -18), (10, -2), (0, 16), (-10, -2)], AURO, grosor=1.2); l.nucleo(0, -2, 4 + 6 * k, ESTR if k else AURO, .5 + k); l.halo(ESTR if k else AURO, .5 + .6 * k); return l
def serafin(t=0, k=0.0, sale=0.0):
    """Seis alas de cristal alrededor de una luz sin cuerpo."""
    l = Lienzo(144); f = 4 * seno(t) + 8 * k
    for i in range(6):
        a = i * 60 + 30; l.gema(giro([(0, 16 + f + 10 * sale), (10, 32 + f + 14 * sale), (6, 58 + f * .4), (0, 66 + f * .4), (-6, 58 + f * .4), (-10, 32 + f + 14 * sale)], a), [RAYO, ESTR, ROSA][i % 3], 235, grosor=1.5); l.gema(giro([(0, 24 + f), (4, 36 + f), (0, 54 + f * .4), (-4, 36 + f)], a), BLANCO, 220, grosor=.5)
    l.aro(0, 0, 15, ESTR, 2.5); l.nucleo(0, 0, 9 + 5 * k, ESTR, 1); l.halo(ESTR if k else RAYO, .7 + .6 * k); return l
def dragon(t=0, fase=1, gesto=0.0, picado=0, golpe=0):
    """Dragon de tormenta visto de frente, con el cuerpo enroscado detras. 240 x 210."""
    l = Lienzo(240, 210); c = [(52, 84, 160), (84, 64, 160), (130, 58, 150)][fase - 1]; d = [RAYO, AURO, ROSA][fase - 1]; f = [0, 8, 14, 7][t % 4] - 18 * gesto + 34 * picado
    p = [(70 * math.sin(i * .62 + t * .25), -92 + i * 7.5) for i in range(15)]
    for i, (x, y) in enumerate(p): r = 11 + i * .9; l.gema([(x + a, y + b) for a, b in regular(7, r, i * .4)], c if i % 2 else NOCHE, grosor=1.6); l.gema([(x - 4, y - r), (x + 4, y - r), (x, y - r - 11)], d, grosor=.8)
    for s in (1, -1):
        m = lambda q: [(s * x, y) for x, y in giro(q, f, 20, -6)]
        l.gema(m([(18, -10), (56, -62), (112, -66), (104, -36), (82, -12), (58, 2), (26, 10)]), c, 235, grosor=2); [l.linea(m([(22, -4), q]), d, 2.4, 220) for q in ((108, -58), (98, -32), (66, 0))]; l.gema(m([(52, -60), (62, -78), (64, -58)]), ESTR, grosor=1)
    for s in (-1, 1): l.gema([(s * 14, 8), (s * 34, -30), (s * 40, -4), (s * 26, 18)], ESTR, grosor=1.6); l.linea([(s * 18, 50), (s * 44, 62), (s * 56, 42 + 5 * seno(t))], d, 3.5)
    l.gema([(-26, 4), (0, -8), (26, 4), (32, 32), (18, 62), (10, 84), (-10, 84), (-18, 62), (-32, 32)], c, grosor=2.4); par(l, [(2, 2), (16, 8), (12, 50), (2, 64)], d)
    l.nucleo(0, 82, 5 + 9 * gesto, d, 1); [l.nucleo(s * 17, 34, 5.5, BLANCO if golpe else ESTR, 1) for s in (-1, 1)]; l.halo(d, .6 + .4 * gesto, 4); return l
def astrarca(t=0, fase=1, gesto=0.0, golpe=0):
    """Soberano con halo de estrellas, manto de noche y dos astros en las manos. 240 x 220."""
    l = Lienzo(240, 220); d = [ESTR, AURO, ROSA][fase - 1]; g = t * 7.5
    for i in range(12 + 4 * fase): a = math.radians(g + i * 360 / (12 + 4 * fase)); q = 20 if i % 2 else 11; l.gema([(x, y - 34) for x, y in giro([(0, -62 - q), (5, -58), (0, -52), (-5, -58)], math.degrees(a))], d if i % 2 else MALVA, grosor=.8)
    l.aro(0, -34, 57, d, 3, 230); l.aro(0, -34, 47, MALVA, 1.5, 180)
    for s in (-1, 1): l.gema([(s * 12, -22), (s * 46, -30), (s * 78, 6 + 3 * seno(t, s)), (s * 84, 64), (s * 56, 46), (s * 44, 88 + 4 * seno(t)), (s * 20, 66), (s * 4, 20)], NOCHE, borde=MALVA, grosor=2); [l.disco(s * x, y, 1.9, ESTR) for x, y in ((40, 0), (56, 28), (34, 40), (66, 48), (30, 62))]
    l.gema([(0, -30), (20, -18), (24, 20), (12, 60), (0, 92), (-12, 60), (-24, 20), (-20, -18)], (72, 60, 150), borde=d, grosor=2); l.gema([(0, -14), (9, 4), (0, 40), (-9, 4)], d, grosor=1.2); l.nucleo(0, 6, 9 + 4 * gesto, d, 1)
    for s, c in ((-1, RAYO), (1, ORO)): x, y = s * (84 - 10 * gesto), 4 - 34 * gesto + 3 * seno(t, s); l.linea([(s * 26, -14), (s * 58, 0 - 10 * gesto), (x, y)], (232, 224, 255), 6); l.nucleo(x, y, 13 + 3 * gesto, c, 1); l.aro(x, y, 19, c, 1.6, 200)
    l.gema([(-15, -58), (15, -58), (17, -38), (0, -18), (-17, -38)], (236, 230, 255), grosor=1.8); l.gema([(-18, -56), (-22, -82), (-9, -68), (0, -92), (9, -68), (22, -82), (18, -56)], ORO, grosor=1.6)
    for s in (-1, 1): l.nucleo(s * 7, -42, 3.4, BLANCO if golpe else d, 1)
    l.halo(d, .6 + .4 * gesto, 4); return l

def an(f, av, at, extra=None): return {'Idle': [f(t) for t in range(4)], 'Aviso': av, 'Ataque': at, 'Dead': muerte(f(0)), **(extra or {})}
def criaturas1():
    R = range(4)
    enemigo(A, 'Planeador_Celeste', an(planeador, [planeador(0, .6), planeador(2, 1)], [planeador(1, 1), planeador(3, .7)]))
    enemigo(A, 'Avispa_Nubes', an(avispa, [avispa(0, .6), avispa(2, 1)], [avispa(1, 1), avispa(3, 1)]))
    enemigo(A, 'Tortuga_Aerostatica', an(lambda t=0: tortuga(t, .6), [tortuga(0, .3), tortuga(2, .7)], [tortuga(1, 1), tortuga(3, .9)], {'Cerrado': [tortuga(t) for t in R]}))
    enemigo(A, 'Gaviota_Tempestuosa', an(gaviota, [gaviota(0, 1), gaviota(2, 1)], [gaviota(1, 1), gaviota(3)]))
    enemigo(A, 'Nube_Viviente', an(nubeviva, [nubeviva(0, .5), nubeviva(2, 1)], [nubeviva(1, 1), nubeviva(3, .8)], {'Dispersa': [nubeviva(t, 0, .6 + .1 * t) for t in R]}))
    enemigo(A, 'Automata_Alturas', an(automata, [automata(0, .3), automata(1, .6), automata(2, 1)], [automata(1, 1, 1), automata(3, 1)]))
def criaturas2():
    enemigo(F, 'Rayo_Errante', an(errante, [errante(0, .6), errante(2, 1)], [errante(1, 1), errante(3, .8)]))
    enemigo(F, 'Mantarraya_Eter', an(eter, [eter(0, .6), eter(2, 1)], [eter(1, 1), eter(3, .7)]))
    enemigo(F, 'Cuervo_Astral', an(cuervo, [cuervo(0, 1), cuervo(2, 1)], [cuervo(1, 1), cuervo(3, 1)]))
    enemigo(F, 'Nucleo_Tormenta', an(tormenta, [tormenta(0, .5), tormenta(2, 1)], [tormenta(1, 1), tormenta(3, .8)]))
    enemigo(F, 'Dragon_Corrientes', an(cabeza_dragon, [cabeza_dragon(0, .5), cabeza_dragon(2, 1)], [cabeza_dragon(1, 1), cabeza_dragon(3, .6)]))
    enemigo(F, 'Dragon_Segmento', an(segmento, [segmento(0, .6), segmento(2, 1)], [segmento(1, 1), segmento(3, .6)]))
    enemigo(F, 'Serafin_Fragmentado', an(serafin, [serafin(0, .6), serafin(2, 1)], [serafin(1, .5, 1), serafin(3, .3, .7)]))
def jefe_de(mundo, n, f, vuela, **k):
    C = {}
    for q in (1, 2, 3):
        s = '' if q == 1 else f'_F{q}'; C.update({'Idle' + s: [f(t, q) for t in range(4)], 'Preparar' + s: [f(0, q, .5), f(2, q, .9)], 'Ataque' + s: [f(1, q, 1), f(3, q, .7)], 'Golpe' + s: [f(1, q, 0, golpe=1)], 'Cambio' + s: [f(i, q, .3 * i) for i in range(4)]})
        if vuela: C.update({'Vuelo' + s: C['Idle' + s], 'Aviso' + s: [f(0, q, .9), f(2, q, .7)], 'Picado' + s: [f(1, q, 0, 1), f(3, q, 0, 1)]})
    C['Dead'] = muerte(f(0, 3), 7); jefe(mundo, n, C)
def jefes1(): jefe_de(A, 'Grifo_Alturas', grifo, 1)
def jefes2(): jefe_de(A, 'Leviatan_Nubes', leviatan, 1)
def jefes3(): jefe_de(F, 'Dragon_Firmamento', dragon, 1)
def jefes4(): jefe_de(F, 'Astrarca_Celestial', astrarca, 0)
def proyectiles():
    def pluma(c, d): l = Lienzo(28, 60); l.gema([(0, 26), (8, 8), (6, -18), (0, -26), (-6, -18), (-8, 8)], c, grosor=1.6); l.linea([(0, 22), (0, -26)], d, 2); l.halo(d, 1); return l
    def viento(t): l = Lienzo(84, 48); [l.aro(0, -30 - 10 * i, 46, c, 7 - i, 245, 40 + 4 * i + 3 * t, 140 - 4 * i - 3 * t) for i, c in enumerate((CORAL, ORO, NUBE))]; l.halo(CORAL, 1); return l
    def jiron(t): l = Lienzo(52, 40); nube(l, 0, 0, 14, NUBE, MAR, 5, t); l.halo(CORAL, 1.5); return l
    def remolino(t):
        l = Lienzo(108)
        for i in range(3): [l.aro(0, 0, 16 + 12 * i, c, 5 - q * 2, 240, t * 60 + i * 80, t * 60 + i * 80 + 230) for q, c in enumerate((CORAL, NUBE))]
        l.nucleo(0, 0, 7, ORO, 1); l.halo(CORAL, .8); return l
    def ola(t): l = Lienzo(132, 68); [nube(l, x, 4 - abs(x) * .22 + 2 * seno(t, x), 18, (180, 200, 232), MAR, 5, t) for x in (-46, -24, 0, 24, 46)]; l.linea([(-52, 2), (-24, 18), (0, 23), (24, 18), (52, 2)], CORAL, 5); l.halo(MAR, 1); return l
    def arco(t): l = Lienzo(100, 48); [l.aro(0, -62, 74 + r, c, w, a, 52, 128) for r, c, w, a in ((0, MALVA, 12, 150), (0, AURO, 6, 235), (2 * t, BLANCO, 2, 255))]; return l
    def estrella(t, c=ESTR, r=17): l = Lienzo(48); l.gema([(x, y) for i in range(5) for x, y in (giro([(0, r)], i * 72 + 8 * t)[0], giro([(0, r * .45)], i * 72 + 36 + 8 * t)[0])], c, borde=BLANCO, grosor=2); l.nucleo(0, 0, 8, BLANCO, 1); l.halo(c, 2); return l
    def anomalia(t):
        l = Lienzo(128); [l.linea(giro(regular(30, 52 - 11 * i, 0, 52 - 11 * i - 8), t * 20 + i * 40) * 1, c, 3, 220) for i, c in enumerate((MALVA, AURO, ROSA))]; l.disco(0, 0, 18, TINTA); l.aro(0, 0, 18, ROSA, 3); l.halo(MALVA, .8); return l
    av, ra = haz(56, (MAR, (90, 130, 220), ORO), CORAL); av2, ra2 = haz(56, (NOCHE, MALVA, RAYO), RAYO); av3, au = haz(96, (MALVA, AURO, (200, 255, 230)), AURO, 760)
    for q, l in enumerate(ra + ra2): [rayo(l, 0, -350 + k * 100, 0, -250 + k * 100, ORO if q < 2 else RAYO, 3, 5, 18, q * 20 + k) for k in range(7)]
    balas(PlumaCeleste=[pluma(NUBE, CORAL)], PlumaGrifo=[pluma(ORO, CORAL)], Aguijon=[bala(24, 48, [(0, 21), (6, -4), (0, -18), (-6, -4)], CORAL, MAR, ORO)], BalaVapor=[bala(44, 44, regular(8, 14, a), CORAL, MAR, ORO) for a in (0, .4)], RafagaViento=[viento(0), viento(1)], JironNube=[jiron(t) for t in range(3)],
          RayoTormentaAviso=av, RayoTormenta=ra, BalaMecanica=[bala(28, 44, [(0, 18), (7, 8), (7, -14), (-7, -14), (-7, 8)], LATON, CORAL, ORO)], RemolinoViento=[remolino(t) for t in range(4)], OlaNube=[ola(0), ola(2)], Granizo=[bala(40, 40, regular(6, 14, a), (225, 240, 255), CORAL, BLANCO) for a in (0, .5)],
          ChispaCosmica=[bala(36, 36, regular(4, 13, a), RAYO, MALVA, BLANCO) for a in (0, .5)], ArcoEter=[arco(0), arco(1)], PlumaAstral=[pluma(MALVA, ROSA)], RayoCelesteAviso=av2, RayoCeleste=ra2, EscamaDragon=[bala(36, 44, [(0, 18), (12, 2), (7, -15), (-7, -15), (-12, 2)], AURO, RAYO, BLANCO)],
          CristalSerafin=[bala(28, 60, [(0, 26), (9, 6), (0, -26), (-9, 6)], ESTR, ROSA, BLANCO)], EstrellaAstral=[estrella(t) for t in range(4)], EstrellaAviso=circulo_aviso(46, ROSA), AnomaliaGravedad=[anomalia(t) for t in range(3)], AuroraAviso=av3, Aurora=au, SolAstral=[bala(72, 72, regular(10, 27, a), ORO, ESTR, BLANCO) for a in (0, .2)])
def isla(d, x, y, w, c, cesped): d.polygon([(x - w, y), (x + w, y), (x + w * .45, y + w * .55), (x + w * .1, y + w * .95), (x - w * .4, y + w * .5)], fill=c); d.rectangle([x - w, y - 9, x + w, y + 3], fill=cesped)
def paisaje1(cielo, medio):
    r = random.Random(3)
    for _ in range(26):
        x, y, w = r.randint(0, 720), r.randint(0, 1280), r.randint(30, 90)
        for k in (-1280, 0, 1280): [cielo.ellipse([x + q * w * .5 - w * .5, y + k - w * .22, x + q * w * .5 + w * .5, y + k + w * .22], fill=(190, 212, 238, 46)) for q in (-1, 0, 1)]
    for i in range(9):
        x, y, w = (r.randint(-10, 90) if i % 2 else r.randint(630, 730)), 60 + i * 140, r.randint(46, 92); q = r.randint(40, 66)
        repite(lambda yy: (isla(medio, x, yy, w, (92, 104, 140, 255), (74, 146, 126, 255)), medio.rectangle([x - 8, yy - q, x + 4, yy - 9], fill=(170, 180, 205, 255)), medio.rectangle([x - 14, yy - q - 8, x + 10, yy - q], fill=(190, 200, 222, 255))), y)
def paisaje2(cielo, medio):
    r = random.Random(6)
    for c, y0, h in ((AURO, 220, 70), (MALVA, 560, 90), (ROSA, 980, 60)):  # auroras
        for x in range(0, 720, 6): y = y0 + 60 * math.sin(x / 90) + 24 * math.sin(x / 31); cielo.line([(x, y), (x, y + h + 30 * math.sin(x / 47))], fill=c + (34,), width=6)
    for _ in range(150): x, y, s = r.randint(0, 719), r.randint(3, 1275), r.choice((1, 1, 2, 3)); cielo.ellipse([x, y, x + s, y + s], fill=ESTR + (190,))
    for i in range(8):
        x, y, w = (r.randint(-10, 70) if i % 2 else r.randint(650, 730)), 50 + i * 160, r.randint(40, 80); c = r.choice((AURO, MALVA))
        repite(lambda yy: (isla(medio, x, yy, w, (26, 28, 62, 255), (48, 50, 104, 255)), medio.polygon([(x - 16, yy - 9), (x, yy - 74), (x + 16, yy - 9)], fill=(40, 42, 92, 255), outline=c + (255,)), medio.line([(x, yy - 60), (x, yy - 14)], fill=c + (255,), width=2)), y)

if __name__ == '__main__':
    from multiprocessing import Pool  # cada parte en su proceso: unos segundos
    with Pool(4) as q: [x.get() for x in [q.apply_async(f) for f in (jefes1, jefes2, jefes3, jefes4, criaturas1, criaturas2, proyectiles)]]
    fondo(A, (52, 92, 156), (96, 146, 196), paisaje1); fondo(F, (10, 10, 30), (34, 26, 66), paisaje2)
