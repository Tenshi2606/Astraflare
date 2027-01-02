"""Arte PROVISIONAL del Mundo Elemental (r89, criaturas y jefes rehechos en r91). Uso: python3 Herramientas/generar_mundo_elemental.py [carpeta de prueba]"""
from arte_mundos import *
M = 'MundoElemental'
FUEGO, AMBAR, HIELO, ESC, RAYO, TORM, BASALTO, MAGMA, VIENTO, HOJA, AGUA, MAR, TIERRA = (255, 105, 40), (255, 215, 90), (150, 225, 255), (70, 130, 220), (255, 235, 90), (70, 90, 200), (88, 80, 92), (255, 90, 30), (150, 255, 205), (40, 150, 130), (90, 190, 255), (30, 90, 190), (232, 168, 72)
AYU = 'assets/sprites/Ayudas/%s_%02d.png'  # las criaturas de fuego son ayudas: salen como variantes del Hada

def salamandra(t=0, carga=0.0, boca=0):
    l = Lienzo(128); c = [(13 * math.sin(i * .75 + t * 1.57), -52 + i * 11) for i in range(8)]  # de la cola a la cabeza
    for i in range(1, 7): llama(l, c[i][0], c[i][1] - 1, 15 + 4 * seno(t, i) + 6 * carga, 5, AMBAR, BLANCO, t + i)
    for i, (x, y) in enumerate(c): r = 2.5 + i * 1.75; l.gema([(x + a, y + b) for a, b in regular(7, r, .3)], FUEGO if i % 2 else (215, 70, 35), grosor=1)
    for s, k, a in ((1, 3, 0), (-1, 3, 2), (1, 5, 2), (-1, 5, 0)):
        x, y = c[k]; l.linea([(x + s * 6, y), (x + s * 19, y + 3 + 4 * seno(t, a)), (x + s * 24, y + 10 + 4 * seno(t, a))], (215, 70, 35), 4.5)
    x, y = c[7]; y += 5
    l.gema([(x - 16, y - 10), (x + 16, y - 10), (x + 19, y + 4), (x + 8, y + 21 + 3 * boca), (x - 8, y + 21 + 3 * boca), (x - 19, y + 4)], FUEGO, grosor=1.6)
    for s in (-1, 1): l.nucleo(x + s * 9, y, 4, AMBAR, .8)
    if carga: l.nucleo(x, y + 20, 5 + 7 * carga, AMBAR, 1)
    l.halo(FUEGO, .7 + carga * .5); return l
def glacial(t=0, abre=0.0, brillo=.5):
    l = Lienzo(128); f = [0, 14, 22, 12][t % 4]
    ala(l, giro([(12, -14), (58, -38), (54, -10), (14, 0)], f, 10, -10), HIELO)
    for i in range(3): par(l, [(20, -12 + i * 14), (40, -8 + i * 15), (46, 6 + i * 15), (36, 0 + i * 14), (20, -2 + i * 14)], ESC)
    l.gema([(0, -34), (18, -26), (24, 2), (14, 28), (-14, 28), (-24, 2), (-18, -26)], (40, 70, 150))
    l.nucleo(0, 2, 6 + 7 * abre, HIELO, .6 + brillo)
    par(l, giro([(1, -44), (20, -38), (40, -14), (34, 6), (40, 18), (18, 36), (1, 26)], -48 * abre, 4, -36), HIELO)
    par(l, giro([(8, -30), (22, -24), (24, -2), (10, 8)], -48 * abre, 4, -36), (225, 248, 255))
    l.gema([(-14, 26), (14, 26), (10, 40), (-10, 40)], ESC)
    par(l, [(4, 36), (12, 34), (20, 46), (13, 62), (10, 48)], BLANCO); l.halo(HIELO, .6 + .5 * brillo); return l
def mantarraya(t=0, carga=0):
    l = Lienzo(144, 128); b = 7 * seno(t)
    l.linea([(0, -20), (4 * seno(t), -42), (-5 * seno(t), -60)], TORM, 4); l.nucleo(-5 * seno(t), -58, 3, RAYO, 1)
    l.gema([(0, -30), (26, -20), (66, -14 + b), (40, 10), (16, 26), (0, 34), (-16, 26), (-40, 10), (-66, -14 + b), (-26, -20)], TORM, grosor=1.8)
    par(l, [(8, -14), (34, -10), (50, -8 + b * .7), (28, 6), (10, 14)], (110, 130, 240))
    l.gema([(0, -26), (8, -6), (0, 24), (-8, -6)], (40, 50, 130)); l.nucleo(0, 0, 6 + 4 * carga, RAYO, .8 + carga * .5)
    for s in (-1, 1): l.nucleo(s * 10, 26, 3.5, RAYO, .8); l.linea([(s * 6, 30), (s * 9, 42)], TORM, 3)
    for k in range(1 + 3 * carga): rayo(l, 10 - 20 * (k % 2), -4 + 5 * k, 56 - 112 * (k % 2), -10 + b, RAYO, 1.4, 6, 6, t * 7 + k)
    l.halo(RAYO if carga else TORM, .7 + .5 * carga); return l
def golem(t=0, alza=0.0, lanza=0):
    l = Lienzo(144); b = 2 * seno(t); brasa = TIERRA
    l.disco(0, 0, 30, brasa, 150, 8)
    for s in (-1, 1):  # punos flotantes
        x, y = s * (46 - 4 * alza), 14 + b * s - 44 * alza + 26 * lanza
        l.linea([(s * 26, -12), (x, y - 8)], brasa, 4, 200); l.gema([(x + a, y + c) for a, c in regular(6, 17, .2 * s)], BASALTO, grosor=1.8); l.linea([(x - 8, y - 4), (x + 2, y + 2), (x + 6, y + 10)], brasa, 2)
    l.gema([(-30, -34), (-10, -44), (16, -42), (32, -28), (28, 8), (10, 22), (-14, 20), (-30, 4)], BASALTO, grosor=2.2)
    l.gema([(-24, -28), (-6, -36), (2, -18), (-14, -8)], (120, 110, 122)); l.gema([(8, -34), (26, -24), (20, -6), (4, -14)], (110, 100, 112))
    for p in ([(-20, 2), (-6, -6), (2, 8), (14, 2)], [(-2, -36), (4, -20), (-4, -10)], [(22, -14), (14, -2), (20, 8)]): l.linea(p, brasa, 2.6); l.linea(p, AMBAR, 1)
    l.nucleo(0, 2, 7 + 4 * alza, brasa, 1); l.gema([(-14, 24 + b), (14, 24 + b), (17, 38 + b), (6, 48 + b), (-6, 48 + b), (-17, 38 + b)], BASALTO, grosor=1.8)
    for s in (-1, 1): l.nucleo(s * 7, 36 + b, 3.4, AMBAR, .9)
    l.halo(brasa, .5 + .6 * alza); return l
def ave(t=0, picado=0):
    l = Lienzo(144, 112); f = [0, 16, 26, 14][t % 4] if not picado else 46
    for s in (1, -1):
        m = lambda p: [(s * x, y) for x, y in giro(p, f, 6, -4)]
        l.gema(m([(5, -10), (34, -26), (66, -20), (70, -8), (48, -8), (28, 0), (6, 8)]), VIENTO, grosor=1.4); l.gema(m([(10, -6), (36, -18), (58, -14), (34, -4), (12, 2)]), BLANCO, grosor=.7)
    par(l, [(1, -12), (5, -26), (16, -50), (12, -28), (6, -8)], HOJA)
    l.gema([(0, -16), (9, -6), (9, 14), (0, 28), (-9, 14), (-9, -6)], (225, 255, 240), grosor=1.4); l.gema([(-4, 24), (4, 24), (0, 42)], AMBAR)
    for s in (-1, 1): l.disco(s * 4.5, 16, 2.4, (20, 60, 60))
    if picado: par(l, [(14, -40), (20, -52), (18, -20)], VIENTO, a=170)
    l.halo(VIENTO, .7); return l
def medusa(t=0, hincha=0.0):
    l = Lienzo(128); k = 1 + .1 * seno(t) + .18 * hincha
    for i in range(5):
        x = -24 + i * 12; p = [(x, 2), (x + 6 * seno(t, i), 20), (x - 6 * seno(t, i), 38), (x + 5 * seno(t, i + 1), 54)]
        l.linea(p, MAGMA, 5.5); l.linea(p, AMBAR, 2); l.nucleo(p[3][0], p[3][1], 3, AMBAR, 1)
    cam = [(-38 * k, 4), (-34 * k, -18), (-18 * k, -38 * k), (0, -46 * k), (18 * k, -38 * k), (34 * k, -18), (38 * k, 4), (20, 10), (0, 6), (-20, 10)]
    l.gema(cam, (110, 46, 48), grosor=2)
    for p in ([(-26, -4), (-16, -20), (-20, -32)], [(-4, 0), (2, -18), (-4, -38)], [(20, -2), (16, -20), (22, -28)]): l.linea([(x * k, y * k) for x, y in p], MAGMA, 3 + 2 * hincha); l.linea([(x * k, y * k) for x, y in p], AMBAR, 1.2)
    l.nucleo(0, -10, 8 + 5 * hincha, MAGMA, 1 + .4 * hincha)
    for s in (-1, 1): l.disco(s * 13, -6, 3.2, AMBAR)
    l.halo(MAGMA, .6 + .6 * hincha); return l

def abisal(t=0, hincha=0.0):
    """Medusa de agua: campana lisa y translucida con borde de luces; sin nada de la silueta rocosa de la Magmatica."""
    l = Lienzo(128); k = 1 + .09 * seno(t) + .2 * hincha
    for i in range(7):
        x = -30 + i * 10; p = [(x, 4)] + [(x + 7 * math.sin(t * 1.57 + i + j), 4 + j * (11 if i % 2 else 8)) for j in range(1, 6)]
        l.linea(p, MAR if i % 2 else AGUA, 2.6 if i % 2 else 1.6, 220)
    cam = [(math.cos(math.radians(a)) * 42 * k, 2 - math.sin(math.radians(a)) * 50 * (2 - k)) for a in range(0, 181, 15)]
    poli(l, cam, MAR, 190); l.linea(cam + [cam[0]], AGUA, 2.6); poli(l, [(x * .68, y * .74 - 4) for x, y in cam], AGUA, 120)
    for i in range(6): l.nucleo(-35 * k + i * 14 * k, 2 + 3 * (i % 2), 2.8 + 1.5 * hincha, (190, 245, 255), 1)
    for s in (-1, 1): l.disco(s * 12, -12, 4.5, BLANCO); l.disco(s * 12, -11, 2.4, (12, 30, 80))
    l.disco(-16, -32, 5, BLANCO, 170); l.halo(AGUA, .6 + .6 * hincha); return l
def burbuja(t=0, modo='', aviso=0):
    """Hija de la Medusa Abisal: normal, electrica o congelada."""
    l = Lienzo(80); r = 24 + 1.5 * seno(t) + 5 * aviso; c = {'': AGUA, 'E': RAYO, 'H': HIELO}[modo]
    if modo == 'H':
        l.gema([(x, y) for x, y in regular(7, r + 3, .2)], ESC, grosor=2); l.gema([(x - 3, y - 4) for x, y in regular(5, r * .6, .6)], HIELO, grosor=1); l.linea([(-12, 14), (-2, 4), (4, 12), (14, 2)], BLANCO, 1.6 + 2 * aviso)
    else:
        l.disco(0, 0, r, MAR if not modo else (90, 90, 190), 95); l.aro(0, 0, r, c, 3, 240); l.aro(0, 0, r * .62, AGUA, 1.4, 120); l.disco(-9, -11, 5, BLANCO, 200)
        if modo: [rayo(l, 0, 0, r * math.cos(i * 1.57 + t), r * math.sin(i * 1.57 + t), RAYO, 2, 4, 6, t * 5 + i) for i in range(4)]
        if aviso: l.aro(0, 0, r + 6, BLANCO, 2, 200)
    l.halo(c, .5 + .6 * aviso + .4 * bool(modo)); return l
def tortuga(t=0, modo='', carga=0.0):
    """Modo 'C': recogida, el caparazon gira. Modo '': patas y cabeza fuera."""
    l = Lienzo(152, 144); b = 3 * seno(t); roca, musgo = (96, 104, 112), (60, 150, 140)
    if modo != 'C':
        for s in (-1, 1):
            l.gema([(s * 34, -22), (s * 62, -38 + b), (s * 68, -24 + b), (s * 40, -6)], musgo, grosor=1.6); l.gema([(s * 32, 22), (s * 52, 40 - b), (s * 42, 48 - b), (s * 22, 32)], musgo, grosor=1.4)
        l.gema([(-13, 36), (13, 36), (15, 54 + b), (0, 66 + b), (-15, 54 + b)], musgo, grosor=1.8); [ojo(l, s * 7, 52 + b, 3.6, AGUA) for s in (-1, 1)]
    a = t * .26 if modo == 'C' else 0
    l.gema([(x, y - 2) for x, y in regular(10, 44, a)], roca, grosor=2.6); l.aro(0, -2, 37, AGUA, 3 + 2 * carga, 210)
    for i in range(6): q = a + i * math.pi / 3; l.gema([(25 * math.cos(q) + x, -2 + 25 * math.sin(q) + y) for x, y in regular(6, 9, q)], (128, 136, 146), grosor=1); 
    l.gema([(x, y - 2) for x, y in regular(6, 14, a)], MAR, grosor=1.4); l.nucleo(0, -2, 6 + 6 * carga, AGUA, .9 + carga)
    l.halo(AGUA, .5 + .6 * carga); return l

# ---------- jefes ----------
def titan(t=0, fase=1, alza=0.0, modo='', golpe=0):
    """Tres cuerpos: 1 roca cerrada, 2 hielo afilado, 3 losas sueltas unidas por rayos. modo 'A' = abierto, sin brazos y con el nucleo al aire. 220 x 190."""
    l = Lienzo(220, 190); b = 2.5 * seno(t); ROCA2 = (108, 98, 116); c, c2 = {1: (TIERRA, AMBAR), 2: (HIELO, BLANCO), 3: (RAYO, BLANCO)}[fase]; ab = modo == 'A'
    if fase == 1:
        if not ab:
            for s in (-1, 1):
                x, y = s * 78, 30 + b * s - 56 * alza; l.linea([(s * 40, -24), (s * 72, -14 - 22 * alza), (x, y)], BASALTO, 13); l.gema([(x + a, y + d) for a, d in regular(6, 27, .3 * s)], BASALTO, grosor=2.6); l.linea([(x - 10, y - 6), (x, y + 3), (x + 9, y - 2)], c, 2.6)
                l.gema([(s * 28, -58), (s * 66, -58), (s * 80, -30), (s * 58, -8), (s * 30, -16)], ROCA2, grosor=2.4)
        l.gema([(-46, -52), (-18, -66), (18, -66), (46, -52), (54, -8), (38, 34), (0, 48), (-38, 34), (-54, -8)], BASALTO, grosor=2.8)
        for p in ([(-26, -50), (-18, -30), (-30, -12)], [(24, -52), (18, -32), (32, -14)], [(-24, 28), (-10, 20), (-6, 38)], [(24, 24), (12, 20)]): l.linea(p, c, 3)
        if not ab: l.gema([(-22, -28), (22, -28), (28, -4), (0, 20), (-28, -4)], ROCA2, grosor=2.2); l.linea([(-8, -24), (2, -8), (-4, 12)], c, 3 + 3 * alza)
        l.gema([(-24, 44 + b), (24, 44 + b), (28, 62 + b), (12, 80 + b), (-12, 80 + b), (-28, 62 + b)], ROCA2, grosor=2.2)
    elif fase == 2:
        for i, (x, h) in enumerate(((-46, 34), (-24, 48), (0, 60), (24, 48), (46, 34))): l.gema([(x - 10, -36), (x + x * .25, -36 - h * (.8 + .35 * alza)), (x + 10, -36)], HIELO if i % 2 else ESC, grosor=1.6)
        if not ab:
            for s in (-1, 1): y = b * s - 40 * alza; l.gema([(s * 48, -30), (s * 84, -20 + y), (s * 100, 22 + y), (s * 88, 78 + y), (s * 74, 24 + y), (s * 50, -4)], HIELO, grosor=2); l.linea([(s * 60, -18), (s * 86, 14 + y), (s * 88, 60 + y)], BLANCO, 2.4)
        l.gema([(-40, -46), (0, -58), (40, -46), (34, 0), (16, 40), (0, 56), (-16, 40), (-34, 0)], ESC, grosor=2.6); l.gema([(-24, -38), (0, -46), (24, -38), (14, 6), (0, 26), (-14, 6)], HIELO, grosor=1.2)
        l.gema([(-17, 42 + b), (17, 42 + b), (20, 58 + b), (0, 84 + b), (-20, 58 + b)], HIELO, grosor=2)
    else:
        for i, (x, y, r) in enumerate(((-62, -44, 21), (62, -44, 21), (-84, 16, 19), (84, 16, 19), (-44, 48, 17), (44, 48, 17))):
            if ab and i in (2, 3, 4, 5): continue
            k = 1 + .12 * alza + .05 * seno(t, i); x, y = x * k, y * k + 3 * seno(t, i * 2); rayo(l, 0, -6, x, y, RAYO, 3, 6, 11, t * 11 + i); l.gema([(x + a, y + d) for a, d in regular(5 + i % 2, r, i)], BASALTO if i % 3 else ESC, grosor=2); l.linea([(x - 8, y - 5), (x + 2, y + 2), (x + 7, y - 4)], RAYO, 2)
        l.gema([(-30, -44), (0, -58), (30, -44), (26, 8), (0, 30), (-26, 8)], (60, 52, 92), grosor=2.2); l.gema([(-18, 46 + b), (18, 46 + b), (22, 62 + b), (0, 80 + b), (-22, 62 + b)], ROCA2, grosor=2)
    if ab or fase > 1: l.disco(0, -6, 21, (26, 20, 38)); l.aro(0, -6, 21, c, 3); l.nucleo(0, -6, (18 if ab else 12) + 5 * alza, c, 1.3)
    for s in (-1, 1): l.nucleo(s * 9, 60 + b, 4.8, BLANCO if golpe else c, 1)
    l.halo(BLANCO if golpe else c, .5 + .4 * alza + .3 * ab, 4); return l
def fragmento(el, t=0):
    """Pieza suelta del Titan."""
    l = Lienzo(88)
    if el == 'Roca': l.gema(regular(7, 29, .2 + .05 * t), BASALTO, grosor=2.4); l.linea([(-14, -10), (-2, 2), (6, 16)], TIERRA, 3); l.halo(TIERRA, .6)
    elif el == 'Hielo': l.gema([(0, -38), (15, -12), (12, 22), (0, 38), (-12, 22), (-15, -12)], ESC, grosor=2); l.gema([(0, -28), (7, -8), (0, 24), (-7, -8)], HIELO, grosor=1); l.gema([(10, 2), (30, -12), (24, 12), (10, 20)], HIELO, grosor=1.4); l.gema([(-10, 2), (-30, -12), (-24, 12), (-10, 20)], HIELO, grosor=1.4); l.halo(HIELO, .8)
    else: l.gema(regular(6, 24, .1), (60, 52, 92), grosor=2.2); [rayo(l, 0, 0, 34 * math.cos(i * 1.26 + t), 34 * math.sin(i * 1.26 + t), RAYO, 2.2, 4, 8, t * 7 + i) for i in range(5)]; l.nucleo(0, 0, 9, RAYO, 1); l.halo(RAYO, .9)
    return l
def arconte(t=0, fase=1, gesto=0.0, giro_=0, golpe=0):
    """Figura alada con tres anillos elementales. 220 x 200."""
    l = Lienzo(220, 200); f = [0, 8, 14, 7][t % 4] - 22 * gesto; col = [AGUA, VIENTO, RAYO]
    for k, (c, w, h) in enumerate(((VIENTO, 100, 24), (HIELO, 86, 20), (RAYO, 66, 16))):  # tres pares de alas
        for s in (1, -1): l.gema([(s * x, y) for x, y in giro([(8, -18 + k * 12), (w * .55, -34 - h + k * 18), (w, -28 + k * 20), (w * .7, -8 + k * 18), (10, -2 + k * 12)], f * (1 - .25 * k), 8, -10)], c, grosor=1.5)
    for i in range(fase + 1):  # anillos inclinados
        a = t * 22 + i * 60 + giro_; c = [AGUA, TIERRA, HIELO, RAYO][i]; p = [(x * math.cos(math.radians(a)) - y * math.sin(math.radians(a)), x * math.sin(math.radians(a)) + y * math.cos(math.radians(a)) - 2) for x, y in regular(40, 62, 0, 17)]
        l.linea(p + [p[0]], c, 3.4, 225); l.linea(p + [p[0]], BLANCO, 1, 200); l.nucleo(p[0][0], p[0][1], 5, c, 1)
    l.gema([(0, -46), (16, -26), (20, 8), (10, 44), (0, 74), (-10, 44), (-20, 8), (-16, -26)], (60, 48, 120), grosor=2); l.gema([(0, -36), (9, -20), (9, 12), (0, 40), (-9, 12), (-9, -20)], (225, 215, 255), grosor=1)
    l.nucleo(0, -4, 11 + 4 * gesto, col[fase - 1], 1); l.gema([(-13, 30), (13, 30), (11, 50), (0, 60), (-11, 50)], (235, 228, 255), grosor=1.6)
    for s in (-1, 1): l.nucleo(s * 5.5, 43, 3.4, BLANCO if golpe else col[fase - 1], 1); l.gema([(s * 10, 32), (s * 24, 18), (s * 18, 40)], RAYO, grosor=1)
    l.halo(col[fase - 1], .7 + .4 * gesto, 4); return l

def criaturas():
    R = range(4)
    for n, f in (('Salamandra_Ignea', salamandra), ('Medusa_Magmatica', medusa)):
        for t in R: f(t).guarda(AYU % (n, t))
    enemigo(M, 'Burbuja_Abisal', {'Idle': [burbuja(t) for t in R], 'Aviso': [burbuja(t, '', .5 + .5 * (t % 2)) for t in range(2)], 'Electrica': [burbuja(t, 'E', t % 2) for t in range(3)], 'Helada': [burbuja(0, 'H')], 'HeladaAviso': [burbuja(0, 'H', .5), burbuja(0, 'H', 1)], 'Dead': muerte(burbuja(0), 4)})
    enemigo(M, 'Tortuga_Mareas', {'Idle': [tortuga(t) for t in R], 'Cerrado': [tortuga(t, 'C') for t in R], 'Giro': [tortuga(t, 'C', .6) for t in R], 'Aviso': [tortuga(0, '', .5), tortuga(1, '', 1)], 'Ataque': [tortuga(1, '', .8), tortuga(3, '', .4)], 'Dead': muerte(tortuga(0))})
    for n, d in {'Medusa_Abisal': (abisal, [abisal(0, .4), abisal(1, .8), abisal(2, 1.1)], [abisal(1, -.4), abisal(2, -.1)], 0),
                 'Escarabajo_Glacial': (lambda t=0: glacial(t, .7, .7), [glacial(0, .3, 1), glacial(1, .6, 1.4), glacial(2, .9, 1.8)], [glacial(1, 1, 1.5), glacial(3, 1, 1)], [glacial(t, 0, .2) for t in R]),
                 'Mantarraya_Tormentosa': (mantarraya, [mantarraya(0, 1), mantarraya(1, 1), mantarraya(2, 1)], [mantarraya(1, 1), mantarraya(3, 1)], 0),
                 'Golem_Basalto': (golem, [golem(0, .4), golem(1, .8), golem(2, 1)], [golem(1, 0, 1), golem(2, 0, .6)], 0),
                 'Ave_Vendaval': (ave, [ave(0, 1), ave(2, 1)], [ave(1, 1), ave(3, 1)], 0)}.items():
        an = {'Idle': [d[0](t) for t in R], 'Aviso': d[1], 'Ataque': d[2], 'Dead': muerte(d[0](0))}
        if d[3]: an['Cerrado'] = d[3]
        enemigo(M, n, an)
def jefes():
    C = {}
    for f in (1, 2, 3):
        s = '' if f == 1 else f'_F{f}'
        C.update({'Idle' + s: [titan(t, f) for t in range(4)], 'Preparar' + s: [titan(0, f, .5), titan(2, f, 1)], 'Ataque' + s: [titan(1, f, .3), titan(3, f, .1)], 'Golpe' + s: [titan(1, f, 0, '', 1)], 'Abierto' + s: [titan(t, f, .4 * (t % 2), 'A') for t in range(4)],
                  'Cambio' + s: [titan(t, [min(3, f + 1), f][t % 2], .6, 'A') for t in range(4)]})
    C['Dead'] = muerte(titan(0, 3), 7); jefe(M, 'Titan_Elementos', C)
    enemigo(M, 'Fragmento_Titan', {'Idle': [fragmento('Roca', t) for t in range(2)], **{e: [fragmento(e, t) for t in range(2 + (e == 'Rayo'))] for e in ('Roca', 'Hielo', 'Rayo')}, 'Dead': muerte(fragmento('Roca'), 4)}); C = {}
    for f in (1, 2, 3):
        s = '' if f == 1 else f'_F{f}'
        C.update({'Idle' + s: [arconte(t, f) for t in range(4)], 'Vuelo' + s: [arconte(t, f) for t in range(4)], 'Preparar' + s: [arconte(0, f, .6, 10), arconte(2, f, 1, 30)], 'Ataque' + s: [arconte(1, f, 1, 50), arconte(3, f, .8, 80)], 'Golpe' + s: [arconte(1, f, -.5, 0, 1)], 'Aviso' + s: [arconte(0, f, -1, 20), arconte(2, f, -1.3, 50)], 'Picado' + s: [arconte(1, f, -1.6, 0), arconte(3, f, -1.8, 90)], 'Cambio' + s: [arconte(i, f, .4 * i, i * 45) for i in range(4)]})
    C['Dead'] = muerte(arconte(0, 3), 7); jefe(M, 'Arconte_Primordial', C)
def corriente(c, claro):
    """Franja que fluye hacia abajo del dibujo (el juego la gira al angulo de la corriente)."""
    fr = []
    for t in range(4):
        l = Lienzo(140, 260); l.capa(lambda d: d.rounded_rectangle([l.p([(-62, -122)])[0], l.p([(62, 122)])[0]], 30 * S, fill=c + (38,)))
        for i in range(5):
            x, y = -48 + i * 24, -125 + (i * 97 + t * 32) % 128
            for q in (0, 128): l.linea([(x, max(-122, y + q)), (x + 5, max(-122, min(122, y + q + 22))), (x, max(-122, min(122, y + q + 44)))], claro, 2.6, 190); l.linea([(x - 7, min(118, max(-122, y + q + 34))), (x, min(122, max(-122, y + q + 44))), (x + 7, min(118, max(-122, y + q + 34)))], claro, 2.2, 190)
        fr.append(l)
    return fr
def ruta(): # flecha suelta: una fila de ellas dibuja por donde pasara el jefe
    fr = []
    for t in range(2): l = Lienzo(40, 46); [l.linea([(-11, y - 9), (0, y + 2), (11, y - 9)], (255, 240, 190), 3.4, 235 - 110 * ((k + t) % 2)) for k, y in enumerate((-6, 8))]; fr.append(l)
    return fr
def remolino():
    fr = []
    for t in range(3):
        l = Lienzo(240); l.disco(0, 0, 112, MAR, 50); l.aro(0, 0, 112, AGUA, 2.5, 200)
        for k in range(3): l.linea([(r * math.cos(r * .035 + k * 2.09 + t * .7), r * math.sin(r * .035 + k * 2.09 + t * .7)) for r in range(14, 110, 8)], AGUA, 3, 170)
        fr.append(l)
    return fr
def gota(r, aro=0):
    l = Lienzo(2 * r + 14); l.disco(0, 0, r, MAR, 235); l.disco(0, 1, r * .68, AGUA); l.disco(-r * .32, -r * .36, r * .28, BLANCO); l.aro(0, 0, r, (190, 240, 255), 2.4)
    if aro: l.aro(0, 0, r + 3, AGUA, 1.6, 150)
    return l
def agua_y_viento():
    ola = []
    for t in range(2):
        l = Lienzo(170, 64); cr = [(-78 + i * 13, 12 - 16 * math.cos((i - 6) * .22) + 3 * seno(t, i) - 2) for i in range(13)]
        poli(l, [(x, 18 + y) for x, y in cr] + [(x * .96, y - 12) for x, y in reversed(cr)], MAR, 225); l.linea([(x, y + 16) for x, y in cr], BLANCO, 4); l.linea([(x * .95, y + 6) for x, y in cr], AGUA, 3); ola.append(l)
    zig = []
    for t in range(2): l = Lienzo(36, 76); rayo(l, 0, -32, 0, 32, RAYO, 5, 4, 10, 3 + t); zig.append(l)
    roca = giro([(0, 30), (22, 20), (28, -8), (12, -28), (-14, -26), (-28, -4), (-20, 20)], 0); hel, alz = [], []
    for t in range(2):
        l = Lienzo(84); l.gema(roca, ESC, grosor=2.4); l.gema([(x * .55, y * .55) for x, y in roca], BASALTO, grosor=1); [l.gema([(x * 1.02 - 6, y), (x * 1.3, y * 1.3), (x + 5, y * .9)], HIELO, grosor=1) for x, y in roca[::2]]; l.halo(HIELO, .6 + .5 * t); hel.append(l)
        l = Lienzo(96); l.gema(giro(roca, 20 * t), BASALTO, grosor=2.2); [l.linea([((34 + 5 * k) * math.cos(a), (34 + 5 * k) * math.sin(a) * .5) for a in [q * .25 + t * 1.5 + k * 2 for q in range(12)]], VIENTO, 3, 220) for k in range(2)]; alz.append(l)
    return dict(GotaAgua=[gota(13)], GotaMarea=[gota(15, 1), gota(16, 1)], OlaMarea=ola, PlacaHielo=[bala(52, 52, regular(6, 19, a, 14), HIELO, ESC, BLANCO) for a in (0, .5)],
                RocaHelada=hel, RocaAlzada=alz, ChispaZigzag=zig, CorrienteViento=corriente(VIENTO, (220, 255, 240)), CorrienteMarea=corriente(MAR, AGUA))
def proyectiles():
    chispa = []
    for t in range(3):
        l = Lienzo(48)
        for i in range(5): a = i * 1.257 + t; rayo(l, 0, 0, 18 * math.cos(a), 18 * math.sin(a), RAYO, 1.6, 3, 4, t * 9 + i)
        l.nucleo(0, 0, 7, RAYO, 1); chispa.append(l)
    av, ra = haz(56, (TORM, (120, 140, 255), RAYO), RAYO)
    for q, l in enumerate(ra):
        for k in range(7): rayo(l, 0, -350 + k * 100, 0, -250 + k * 100, RAYO, 3, 5, 20, q * 20 + k)
    luna = []
    for t in range(2): l = Lienzo(72, 52); l.capa(lambda d: d.polygon(l.p([(-32, -10), (-18, 10), (0, 18), (18, 10), (32, -10), (15, 1), (0, 5), (-15, 1)]), fill=VIENTO + (235,))); l.linea([(-28, -18 + 3 * t), (0, -4 + 3 * t), (28, -18 + 3 * t)], BLANCO, 2, 180); l.halo(VIENTO, .8); luna.append(l)
    av2, er = haz(96, (MAGMA, FUEGO, AMBAR), MAGMA, 640)
    muro = Lienzo(64, 84); muro.gema([(0, 38), (20, 22), (26, -10), (12, -38), (-12, -38), (-26, -10), (-20, 22)], HIELO, grosor=2); muro.gema([(0, 24), (10, 8), (4, -24), (-8, -10)], BLANCO, grosor=.8); muro.halo(HIELO, .8)
    av3 = []
    for k in range(2): l = Lienzo(56, 120); poli(l, [(-22, -58), (22, -58), (22, 58), (-22, 58)], HIELO, 40 + 34 * k); l.linea([(-12, 30), (0, 44), (12, 30)], BLANCO, 3.5); l.linea([(-12, 8), (0, 22), (12, 8)], HIELO, 3, 220); av3.append(l)
    balas(**agua_y_viento(), ZonaTierra=circulo_aviso(46, TIERRA), RutaElemental=ruta(), ZonaRemolino=remolino(), AstillaHielo=[bala(24, 56, [(0, 24), (6, 4), (4, -20), (-4, -20), (-6, 4)], HIELO, ESC, BLANCO)], CopoHielo=[bala(44, 44, regular(6, 15, a), HIELO, ESC, BLANCO) for a in (0, .52)], ChispaElectrica=chispa, LineaElectricaAviso=av, LineaElectrica=ra,
          RocaBasalto=[bala(76, 76, giro([(0, 30), (22, 20), (28, -8), (12, -28), (-14, -26), (-28, -4), (-20, 20)], a), BASALTO, TIERRA, TIERRA) for a in (0, 25)], FragmentoBasalto=[bala(36, 36, [(0, 13), (11, 2), (6, -11), (-8, -9), (-11, 4)], (226, 150, 110), MAGMA, BLANCO)],
          MediaLunaAire=luna, ErupcionAviso=av2, ErupcionMagma=er, BloqueHielo=[muro], BloqueHieloAviso=av3,
          OrbePrimordial=[bala(52, 52, regular(8, 17, a), c, c, BLANCO) for a, c in ((0, FUEGO), (.2, HIELO), (.4, RAYO), (.6, VIENTO))])
def paisaje(cielo, medio):
    r = random.Random(4)
    for i in range(22):  # vetas de energia
        x, c = r.randint(0, 720), r.choice([FUEGO, HIELO, RAYO, VIENTO]); y = r.randint(0, 1280); q = [(x, y)]
        for _ in range(5): q.append((q[-1][0] + r.randint(-60, 60), q[-1][1] + r.randint(20, 70)))
        for k in (-1280, 0, 1280): cielo.line([(a, b + k) for a, b in q], fill=c + (60,), width=5); cielo.line([(a, b + k) for a, b in q], fill=c + (120,), width=1)
    for s in (0, 1):  # paredes de roca
        for i in range(9):
            y = i * 142 + 60 * s; w = r.randint(50, 120); p = [(0, -80), (w * .7, -50), (w, 0), (w * .6, 60), (0, 90)]; c = r.choice([(30, 24, 40), (38, 28, 46), (24, 22, 36)]); v = r.choice([FUEGO, HIELO, RAYO, VIENTO])
            repite(lambda yy: (medio.polygon([((720 - a) if s else a, yy + b) for a, b in p], fill=c + (255,)), medio.line([((720 - a) if s else a, yy + b) for a, b in p[1:4]], fill=v + (150,), width=3)), y)

if __name__ == '__main__':
    import sys
    from multiprocessing import Pool  # cada parte en su proceso: unos segundos
    with Pool(4) as q: [x.get() for x in [q.apply_async(f) for f in (criaturas, jefes, proyectiles)]]
    fondo(M, (26, 18, 40), (44, 30, 58), paisaje)
