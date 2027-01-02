"""Arte PROVISIONAL del Mundo Elemental (r89, criaturas y jefes rehechos en r91 y r93). Uso: python3 Herramientas/arte/generar_mundo_elemental.py [carpeta de prueba]"""
from arte_mundos import *
M = 'MundoElemental'
FUEGO, AMBAR, HIELO, ESC, RAYO, TORM, BASALTO, MAGMA, VIENTO, HOJA, AGUA, MAR, TIERRA = (255, 105, 40), (255, 215, 90), (150, 225, 255), (70, 130, 220), (255, 235, 90), (70, 90, 200), (88, 80, 92), (255, 90, 30), (150, 255, 205), (40, 150, 130), (90, 190, 255), (30, 90, 190), (232, 168, 72)
AYU = 'assets/sprites/Colectables/Espiritus/%s_%02d.png'  # las criaturas de fuego son ayudas: salen como variantes del Hada

def salamandra(t=0, parte=0):
    """Nada por el aire: la cabeza (parte 0) y tres trozos que la siguen (1 pecho, 2 lomo, 3 cola). Mira hacia abajo; el juego la gira."""
    l = Lienzo(128); oscuro = (215, 70, 35); r = (20, 17, 13, 9)[parte]
    if parte in (1, 2):
        for s in (-1, 1): q = 7 * seno(t, 0 if (s > 0) == (parte == 1) else 2); l.linea([(s * r * .6, 0), (s * (r + 13), -6 + q), (s * (r + 20), 5 + q)], oscuro, 5); l.disco(s * (r + 20), 5 + q, 3.4, AMBAR)
    if parte: [llama(l, k * 7 - 7, -r * .5, (16 if parte < 3 else 26) + 5 * seno(t, k + parte), 5, AMBAR, BLANCO, t + k) for k in range(3)]; l.gema([(0, r + 7), (r, r * .35), (r * .7, -r - 3), (-r * .7, -r - 3), (-r, r * .35)], oscuro if parte == 1 else FUEGO, grosor=1.5)
    else:
        for s in (-1, 1): l.gema([(s * 10, -14), (s * 25, -25 - 2 * seno(t)), (s * 19, -4)], AMBAR, grosor=1)
        l.gema([(-15, -16), (15, -16), (21, 2), (9, 25), (-9, 25), (-21, 2)], FUEGO, grosor=1.8); l.gema([(-6, -14), (6, -14), (4, 12), (-4, 12)], oscuro, grosor=1)
        for s in (-1, 1): l.nucleo(s * 11, 3, 4.6, AMBAR, .9)
    l.halo(FUEGO, .7); return l
def glacial(t=0, modo=''):
    """Escarabajo pelotero: patas largas que empujan. modo 'V' = panza arriba."""
    l = Lienzo(128); p = 5 * seno(t); hondo = (40, 70, 150)
    for i, (x, y) in enumerate(((22, -14), (26, 4), (20, 22))):
        for s in (-1, 1): q = p * (1 if (i + (s > 0)) % 2 else -1); l.linea([(s * x * .7, y), (s * (x + 20), y - 10 + q), (s * (x + 30), y + 12 + q)], ESC, 5); l.linea([(s * (x + 20), y - 10 + q), (s * (x + 30), y + 12 + q)], HIELO, 2)
    if modo == 'V':
        l.gema([(x, y) for x, y in regular(10, 27, 0, 36)], (150, 175, 215), grosor=2); [l.linea([(-18, y), (18, y)], hondo, 2.4) for y in (-18, -6, 6, 18)]
        for s in (-1, 1): l.linea([(s * 8 - 4, 34), (s * 8 + 4, 42)], BLANCO, 2.6); l.linea([(s * 8 + 4, 34), (s * 8 - 4, 42)], BLANCO, 2.6)
    else:
        par(l, [(1, -42), (20, -36), (31, -12), (27, 14), (14, 30), (1, 28)], HIELO); par(l, [(7, -30), (19, -24), (22, -4), (9, 8)], (225, 248, 255)); l.linea([(0, -40), (0, 28)], hondo, 2.4)
        l.gema([(-17, 24), (17, 24), (13, 42), (-13, 42)], ESC); par(l, [(3, 40), (13, 37), (20, 47), (11, 56), (8, 48)], BLANCO)
        for s in (-1, 1): l.disco(s * 8, 33, 3.2, AMBAR)
    l.halo(HIELO, .7); return l
def bola(t=0, grieta=0):
    """La bola de hielo del escarabajo; el juego la hace crecer y rodar."""
    l = Lienzo(112); l.gema(regular(11, 42, t * .3), ESC, grosor=2.6); l.gema([(x - 5, y - 6) for x, y in regular(9, 29, .4 + t * .3)], HIELO, grosor=1.2); l.gema([(x - 11, y - 14) for x, y in regular(6, 12, t * .3)], BLANCO, grosor=.8)
    for k in range(4): a = k * 1.57 + .5 + t * .3; l.linea([(20 * math.cos(a), 20 * math.sin(a)), (36 * math.cos(a + .25), 36 * math.sin(a + .25))], BLANCO, 2)
    l.halo(HIELO, .7); return l
def mantarraya(t=0, cola=0, alza=0):
    """cola 0..4: luces encendidas del cuerpo a la punta; con las cuatro, va a girar. Ancha y plana: se reconoce planeando."""
    l = Lienzo(168, 184); b = 9 * seno(t) - 12 * alza; c = [(5 * math.sin(i * .8 + t * 1.57), -30 - i * 15) for i in range(4)]
    l.linea([(0, -20)] + c, TORM, 5)
    for i, (x, y) in enumerate(c): l.nucleo(x, y, 7 if i < cola else 3, RAYO if i < cola else (110, 130, 240), 1.3 if i < cola else .4)
    l.gema([(0, -24), (28, -20), (78, -6 + b), (44, 14), (18, 30), (0, 40), (-18, 30), (-44, 14), (-78, -6 + b), (-28, -20)], TORM, grosor=2)
    par(l, [(10, -12), (38, -10), (62, -4 + b * .8), (32, 10), (12, 18)], (110, 130, 240)); l.gema([(0, -20), (9, -2), (0, 28), (-9, -2)], (40, 50, 130)); l.nucleo(0, 4, 6 + cola, RAYO, .8 + cola * .15)
    for s in (-1, 1): l.nucleo(s * 11, 31, 3.8, RAYO, .8); l.linea([(s * 7, 36), (s * 10, 50)], TORM, 3.4)
    l.halo(RAYO if cola > 2 else TORM, .7 + .1 * cola); return l
def golem(t=0, alza=0.0, lanza=0, mareo=0):
    """alza: brazos arriba. lanza: punos abajo, empujando. mareo: abierto, con el nucleo al aire."""
    l = Lienzo(152); b = 2 * seno(t); brasa = TIERRA
    for s in (-1, 1):
        x, y = s * (46 - 8 * alza - 12 * lanza + 8 * mareo), 16 + b * s - 58 * alza + 30 * lanza + 12 * mareo
        l.linea([(s * 24, -14), (s * 44, -8 - 20 * alza), (x, y)], BASALTO, 11); l.linea([(s * 26, -12), (x, y - 8)], brasa, 2.4, 200); l.gema([(x + a, y + c) for a, c in regular(6, 19, .2 * s)], BASALTO, grosor=2); l.linea([(x - 8, y - 4), (x + 2, y + 2), (x + 6, y + 10)], brasa, 2)
    l.gema([(-34, -32), (-12, -46), (14, -46), (34, -32), (30, 10), (10, 24), (-12, 24), (-32, 8)], BASALTO, grosor=2.4); l.gema([(-26, -28), (-6, -38), (2, -20), (-14, -8)], (120, 110, 122)); l.gema([(8, -36), (28, -26), (22, -6), (4, -14)], (110, 100, 112))
    for p in ([(-20, 4), (-6, -4), (2, 10), (14, 4)], [(22, -14), (14, -2), (20, 8)]): l.linea(p, brasa, 2.6); l.linea(p, AMBAR, 1)
    if mareo: l.disco(0, -6, 17, (30, 22, 30)); l.nucleo(0, -6, 14 + 2 * (t % 2), AMBAR, 1.4)
    l.nucleo(0, 2, 7 + 4 * alza, brasa, 1); k = 8 * mareo * (1 - 2 * (t % 2)); l.gema([(-15 + k, 26 + b), (15 + k, 26 + b), (18 + k, 42 + b), (6 + k, 52 + b), (-6 + k, 52 + b), (-18 + k, 42 + b)], BASALTO, grosor=1.8)
    for s in (-1, 1):
        if mareo: l.linea([(s * 7 + k - 3, 37 + b), (s * 7 + k + 3, 43 + b)], BLANCO, 2.2); l.linea([(s * 7 + k + 3, 37 + b), (s * 7 + k - 3, 43 + b)], BLANCO, 2.2)
        else: l.nucleo(s * 7, 40 + b, 3.6, AMBAR, .9)
    l.halo(brasa, .5 + .6 * alza); return l
def columna(modo=0, t=0):
    """Columna de basalto: 0 quieta (refugio), 1 empujada, 2 cargada de rayos."""
    l = Lienzo(96, 144); k = [BASALTO, (104, 92, 100), (112, 104, 118)]
    for i, x in enumerate((-24, 0, 24)): h = 54 - 6 * abs(i - 1) - 4 * (i == 2); l.gema([(x - 13, -h), (x - 5, -h - 8), (x + 7, -h - 7), (x + 13, -h), (x + 12, 52), (x, 60), (x - 12, 52)], k[i], grosor=2); l.linea([(x - 11, 10 * i - 14), (x + 11, 10 * i - 10)], (60, 54, 66), 1.6)
    if modo == 1: [l.linea([(x - 9, 54), (x, 66 + 3 * t), (x + 9, 54)], AMBAR, 3.4) for x in (-24, 0, 24)]
    if modo == 2: [rayo(l, x, -50, -x, 50, RAYO, 2.4, 7, 12, t * 9 + i) for i, x in enumerate((-26, 26))]; l.nucleo(0, 0, 9, RAYO, 1.2)
    l.linea([(-30, 40), (-6, 46), (14, 40), (32, 46)], TIERRA, 2.2); l.halo(RAYO if modo == 2 else TIERRA, .4 + .4 * modo); return l
def ave(t=0, modo=''):
    """modo '' aletea; 'Q' alas abiertas y quietas (va a caer); 'P' plegada en picado; 'C' agotada."""
    l = Lienzo(160, 120); f = {'': [0, 18, 30, 16][t % 4], 'Q': -16, 'P': 58, 'C': [34, 40][t % 2]}[modo]
    for s in (1, -1):
        m = lambda p: [(s * x, y) for x, y in giro(p, f, 6, -4)]
        l.gema(m([(5, -10), (36, -28), (72, -22), (77, -8), (52, -7), (30, 1), (6, 9)]), VIENTO, grosor=1.6); l.gema(m([(10, -6), (38, -19), (62, -15), (36, -4), (12, 3)]), BLANCO, grosor=.7)
    par(l, [(1, -12), (5, -28), (17, -54), (12, -28), (6, -8)], HOJA); l.gema([(0, -18), (10, -6), (10, 16), (0, 30), (-10, 16), (-10, -6)], (225, 255, 240), grosor=1.5); l.gema([(-5, 25), (5, 25), (0, 46)], AMBAR)
    for s in (-1, 1): l.disco(s * 4.8, 17, 2.6, (20, 60, 60))
    if modo == 'P': par(l, [(16, -42), (22, -56), (20, -20)], VIENTO, a=170)
    if modo == 'C': [l.disco(s * 20, 20 + 6 * (t % 2), 3, AGUA) for s in (-1, 1)]
    l.halo(VIENTO, .9 if modo in 'QP' and modo else .6); return l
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

def abisal(t=0, aire=0.0, crias=0):
    """aire: 1 campana abierta (se hunde), -1 estrecha (impulso). crias: burbujas que se ven dentro."""
    l = Lienzo(136); w, h = 44 + 8 * aire, 48 - 10 * aire + 3 * seno(t)
    for i in range(7):
        x = (-30 + i * 10) * (1 + .15 * aire); n = 5 if aire < 0 else 3; p = [(x, 4)] + [(x * (1 - .05 * j) + 6 * math.sin(t * 1.57 + i + j), 4 + j * (12 if i % 2 else 9)) for j in range(1, n + 1)]; l.linea(p, MAR if i % 2 else AGUA, 2.8 if i % 2 else 1.8, 220)
    cam = [(math.cos(math.radians(a)) * w, 4 - math.sin(math.radians(a)) * h) for a in range(0, 181, 15)]
    poli(l, cam, MAR, 190); l.linea(cam + [cam[0]], AGUA, 2.8); poli(l, [(x * .7, y * .74 - 4) for x, y in cam], AGUA, 110)
    for i in range(crias): x = (i - (crias - 1) / 2) * 20; l.disco(x, -18 - 6 * (i % 2), 9 + t % 2, (20, 60, 140), 200); l.aro(x, -18 - 6 * (i % 2), 9 + t % 2, BLANCO, 2.2, 240)
    for i in range(6): l.nucleo((-35 + i * 14) * (1 + .15 * aire), 4 + 3 * (i % 2), 2.8, (190, 245, 255), 1)
    for s in (-1, 1): l.disco(s * 12, -6, 4.5, BLANCO); l.disco(s * 12, -5, 2.4, (12, 30, 80))
    l.halo(AGUA, .6 + .15 * crias); return l
def hilos(t=0, largo=1.0):
    """Cortina de hilos de la Medusa: cuelga mientras baja; golpea y se puede romper."""
    l = Lienzo(104, 176)
    for i in range(6): x = -40 + i * 16; p = [(x + (3 + j) * math.sin(t * 1.57 + i * 1.3 + j * .8), -80 + j * 26 * largo) for j in range(7)]; l.linea(p, MAR, 6, 200); l.linea(p, AGUA, 2.6); [l.nucleo(a, b, 3.4, (190, 245, 255), 1) for a, b in p[2::2]]
    l.halo(AGUA, .7); return l
def burbuja(t=0, aviso=0):
    l = Lienzo(80); r = 24 + 1.5 * seno(t) + 5 * aviso; l.disco(0, 0, r, MAR, 95); l.aro(0, 0, r, AGUA, 3, 240); l.aro(0, 0, r * .62, AGUA, 1.4, 120); l.disco(-9, -11, 5, BLANCO, 200)
    if aviso: l.aro(0, 0, r + 6, BLANCO, 2, 200)
    l.halo(AGUA, .5 + .6 * aviso); return l
def tortuga(t=0, modo='', carga=0.0, rema=0):
    """Modo 'C': recogida, el caparazon gira. Modo '': patas y cabeza fuera."""
    l = Lienzo(168, 144); b = 3 * seno(t) + 16 * rema; roca, musgo = (96, 104, 112), (60, 150, 140)
    if modo != 'C':
        for s in (-1, 1):
            l.gema([(s * 34, -22), (s * 62, -38 + b), (s * 68, -24 + b), (s * 40, -6)], musgo, grosor=1.6); l.gema([(s * 32, 22), (s * 52, 40 - b), (s * 42, 48 - b), (s * 22, 32)], musgo, grosor=1.4)
        l.gema([(-13, 36), (13, 36), (15, 54 + 3 * rema), (0, 66 + 3 * rema), (-15, 54 + 3 * rema)], musgo, grosor=1.8); [ojo(l, s * 7, 52 + 3 * rema, 3.6, AGUA) for s in (-1, 1)]
    a = t * .26 if modo == 'C' else 0
    l.gema([(x, y - 2) for x, y in regular(10, 44, a)], roca, grosor=2.6); l.aro(0, -2, 37, AGUA, 3 + 2 * carga, 210)
    for i in range(6): q = a + i * math.pi / 3; l.gema([(25 * math.cos(q) + x, -2 + 25 * math.sin(q) + y) for x, y in regular(6, 9, q)], (128, 136, 146), grosor=1); 
    l.gema([(x, y - 2) for x, y in regular(6, 14, a)], MAR, grosor=1.4); l.nucleo(0, -2, 6 + 6 * carga, AGUA, .9 + carga)
    l.halo(AGUA, .5 + .6 * carga); return l

# ---------- jefes ----------
def titan(t=0, fase=1, alza=0.0, modo='', golpe=0):
    """Tres cuerpos: 1 roca cerrada, 2 hielo afilado, 3 losas sueltas unidas por rayos. Los punos van aparte (puno, eslabon). modo 'A' = abierto, sin brazos y con el nucleo al aire. 220 x 190."""
    l = Lienzo(220, 190); b = 2.5 * seno(t); ROCA2 = (108, 98, 116); c, c2 = {1: (TIERRA, AMBAR), 2: (HIELO, BLANCO), 3: (RAYO, BLANCO)}[fase]; ab = modo == 'A'
    if fase == 1:
        if not ab: [l.gema([(s * 28, -58), (s * 66, -60), (s * 84, -34), (s * 62, -4), (s * 30, -10)], ROCA2, grosor=2.4) for s in (-1, 1)]
        l.gema([(-46, -52), (-18, -66), (18, -66), (46, -52), (54, -8), (38, 34), (0, 48), (-38, 34), (-54, -8)], BASALTO, grosor=2.8)
        for p in ([(-26, -50), (-18, -30), (-30, -12)], [(24, -52), (18, -32), (32, -14)], [(-24, 28), (-10, 20), (-6, 38)], [(24, 24), (12, 20)]): l.linea(p, c, 3)
        if not ab: l.gema([(-22, -28), (22, -28), (28, -4), (0, 20), (-28, -4)], ROCA2, grosor=2.2); l.linea([(-8, -24), (2, -8), (-4, 12)], c, 3 + 3 * alza)
        l.gema([(-24, 44 + b), (24, 44 + b), (28, 62 + b), (12, 80 + b), (-12, 80 + b), (-28, 62 + b)], ROCA2, grosor=2.2)
    elif fase == 2:
        for i, (x, h) in enumerate(((-46, 34), (-24, 48), (0, 60), (24, 48), (46, 34))): l.gema([(x - 10, -36), (x + x * .25, -36 - h * (.8 + .35 * alza)), (x + 10, -36)], HIELO if i % 2 else ESC, grosor=1.6)
        if not ab: [l.gema([(s * 40, -40), (s * 74, -50), (s * 92, -26), (s * 70, -4), (s * 42, -2)], HIELO, grosor=2) for s in (-1, 1)]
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
def puno(s=1, abre=0):
    """Puno del Titan; s = -1 es el izquierdo. Boca del dibujo abajo."""
    l = Lienzo(120); l.gema([(-34, -30), (-8, -44), (26, -38), (40, -12), (36, 20), (12, 38), (-22, 36), (-40, 10)], BASALTO, grosor=3); l.gema([(s * x, y) for x, y in ((-26, -24), (2, -34), (18, -14), (-10, -2))], (120, 110, 128), grosor=1.6)
    for i in range(4): x = -24 + i * 16; l.gema([(x - 8, 18 - 8 * abre), (x + 8, 18 - 8 * abre), (x + 9, 38 + 12 * abre), (x, 46 + 14 * abre), (x - 9, 38 + 12 * abre)], (104, 96, 112), grosor=1.8)
    l.linea([(-22, 2), (-6, 10), (8, 0), (26, 8)], TIERRA, 4); l.linea([(-22, 2), (-6, 10), (8, 0), (26, 8)], AMBAR, 1.6); l.halo(TIERRA, .6 + .4 * abre, 4); return l
def eslabon():
    l = Lienzo(84, 40); l.gema([(-36, -10), (-18, -15), (18, -14), (36, -8), (34, 10), (14, 15), (-20, 14), (-35, 8)], BASALTO, grosor=2.4); l.linea([(-26, 0), (-8, 3), (8, -3), (26, 1)], TIERRA, 3); return l
def pilar(modo=0, t=0):
    """Pilar del Arconte: refugio de la ventisca; cargado, explota."""
    l = Lienzo(112, 152); l.gema([(-34, 58), (-26, -44), (-8, -64), (14, -62), (30, -40), (36, 58)], (70, 92, 150), grosor=2.8); l.gema([(-20, 48), (-16, -36), (0, -50), (4, 46)], HIELO, grosor=1.4); l.gema([(-44, 62), (44, 62), (34, 46), (-34, 46)], BASALTO, grosor=2)
    if modo: [rayo(l, x, -58, -x, 56, RAYO, 2.6, 7, 14, t * 9 + i) for i, x in enumerate((-24, 24))]; l.nucleo(0, -6, 12, RAYO, 1.4)
    l.halo(RAYO if modo else HIELO, .6 + .5 * modo); return l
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
    for parte in (1, 2, 3):
        for t in R: salamandra(t, parte).guarda(AYU % (f'Salamandra_Ignea_{parte}', t))
    enemigo(M, 'Burbuja_Abisal', {'Idle': [burbuja(t) for t in R], 'Aviso': [burbuja(t, .5 + .5 * (t % 2)) for t in range(2)], 'Dead': muerte(burbuja(0), 4)})
    enemigo(M, 'Hilos_Medusa', {'Idle': [hilos(t) for t in R], 'Sale': [hilos(1, .35), hilos(2, .65)], 'Dead': muerte(hilos(0, .8), 4)})
    enemigo(M, 'Columna_Basalto', {'Idle': [columna()], 'Empuje': [columna(1, t) for t in range(2)], 'Cargada': [columna(2, t) for t in range(3)], 'Dead': muerte(columna(), 5)})
    enemigo(M, 'Bola_Glacial', {'Idle': [bola()], 'Dead': muerte(bola(), 5)})
    enemigo(M, 'Pilar_Primordial', {'Idle': [pilar()], 'Cargada': [pilar(1, t) for t in range(3)], 'Dead': muerte(pilar(), 5)})
    enemigo(M, 'Tortuga_Mareas', {'Idle': [tortuga(t) for t in R], 'Brazada': [tortuga(0, '', 0, x) for x in (-1, -.3, .6, 1)], 'Cerrado': [tortuga(t, 'C') for t in R], 'Aviso': [tortuga(0, '', .5), tortuga(1, '', 1)], 'Ataque': [tortuga(t, 'C', .8) for t in R], 'Dead': muerte(tortuga(0))})
    enemigo(M, 'Medusa_Abisal', {'Idle': [abisal(t, .8) for t in R], 'Impulso': [abisal(0, -.4), abisal(1, -1), abisal(2, -1.2), abisal(3, -.8)], 'Incuba': [abisal(t, .4 + .12 * t, 2 + t // 2) for t in range(6)], 'Ataque': [abisal(1, -.6), abisal(2, .2)], 'Dead': muerte(abisal(0))})
    enemigo(M, 'Golem_Basalto', {'Idle': [golem(t) for t in R], 'Aviso': [golem(0, .5), golem(1, 1)], 'Ataque': [golem(1, 0, 1), golem(2, 0, .8)], 'Aturdido': [golem(t, 0, 0, 1) for t in range(2)], 'Dead': muerte(golem(0))})
    enemigo(M, 'Mantarraya_Tormentosa', {'Idle': [mantarraya(t) for t in R], 'Aviso': [mantarraya(t, t + 1) for t in R], 'Ataque': [mantarraya(1, 4, 1), mantarraya(3, 4, 1)], 'Dead': muerte(mantarraya(0))})
    enemigo(M, 'Escarabajo_Glacial', {'Idle': [glacial(t) for t in R], 'Volcado': [glacial(t, 'V') for t in R], 'Dead': muerte(glacial(0))})
    enemigo(M, 'Ave_Vendaval', {'Idle': [ave(t) for t in R], 'Quieta': [ave(0, 'Q')], 'Picado': [ave(0, 'P')], 'Cansada': [ave(t, 'C') for t in range(2)], 'Dead': muerte(ave(0))})
def jefes():
    C = {}
    for f in (1, 2, 3):
        s = '' if f == 1 else f'_F{f}'
        C.update({'Idle' + s: [titan(t, f) for t in range(4)], 'Preparar' + s: [titan(0, f, .5), titan(2, f, 1)], 'Ataque' + s: [titan(1, f, .3), titan(3, f, .1)], 'Golpe' + s: [titan(1, f, 0, '', 1)], 'Abierto' + s: [titan(t, f, .4 * (t % 2), 'A') for t in range(4)],
                  'Cambio' + s: [titan(t, [min(3, f + 1), f][t % 2], .6, 'A') for t in range(4)]})
    C['Dead'] = muerte(titan(0, 3), 7); jefe(M, 'Titan_Elementos', C)
    for k, a in {'PunoTitanI': [puno(-1)], 'PunoTitanI_Abierta': [puno(-1, 1)], 'PunoTitanD': [puno(1)], 'PunoTitanD_Abierta': [puno(1, 1)], 'EslabonTitan': [eslabon()]}.items(): a[0].guarda('assets/sprites/Jefes/Constelacion1/%s/Titan_Elementos/PiezaBoss_%s_00.png' % (M, k))
    enemigo(M, 'Fragmento_Titan', {'Idle': [fragmento('Roca', t) for t in range(2)], **{e: [fragmento(e, t) for t in range(2 + (e == 'Rayo'))] for e in ('Roca', 'Hielo', 'Rayo')}, 'Dead': muerte(fragmento('Roca'), 4)}); C = {}
    for f in (1, 2, 3):
        s = '' if f == 1 else f'_F{f}'
        C.update({'Idle' + s: [arconte(t, f) for t in range(4)], 'Vuelo' + s: [arconte(t, f) for t in range(4)], 'Preparar' + s: [arconte(0, f, .6, 10), arconte(2, f, 1, 30)], 'Ataque' + s: [arconte(1, f, 1, 50), arconte(3, f, .8, 80)], 'Golpe' + s: [arconte(1, f, -.5, 0, 1)], 'Aviso' + s: [arconte(0, f, -1, 20), arconte(2, f, -1.3, 50)], 'Picado' + s: [arconte(1, f, -1.6, 0), arconte(3, f, -1.8, 90)], 'Cambio' + s: [arconte(i, f, .4 * i, i * 45) for i in range(4)]})
    C['Dead'] = muerte(arconte(0, 3), 7); jefe(M, 'Arconte_Primordial', C)
def sombra():
    fr = []
    for t in range(3): l = Lienzo(120, 64); l.capa(lambda d: d.ellipse([l.p([(-50, -22)])[0], l.p([(50, 22)])[0]], fill=(20, 12, 20, 120 + 30 * t))); l.linea([(50 * math.cos(a * .35), 22 * math.sin(a * .35)) for a in range(19)], TIERRA, 3, 230); fr.append(l)
    return fr
def latigo(): # arco de rayos hacia la derecha del dibujo
    fr = []
    for t in range(3): l = Lienzo(180, 230); p = [(-60 + 110 * math.cos(a), 100 * math.sin(a)) for a in [x * .2 - 1.4 for x in range(15)]]; l.linea(p, TORM, 16, 120); [rayo(l, *p[i], *p[i + 2], RAYO, 4, 3, 7, t * 13 + i) for i in range(0, 13, 2)]; fr.append(l)
    return fr
def carril(c): # franja vertical con flechas hacia abajo
    fr = []
    for t in range(2): l = Lienzo(96, 400); poli(l, [(-40, -198), (40, -198), (40, 198), (-40, 198)], c, 42); [l.linea([(s * 40, -198), (s * 40, 198)], c, 2.4, 210) for s in (-1, 1)]; [l.linea([(-20, y + 30 * t), (0, y + 20 + 30 * t), (20, y + 30 * t)], BLANCO, 4, 200) for y in range(-180, 160, 60)]; fr.append(l)
    return fr
def guia(): # linea de puntos: por donde saldra la bola
    fr = []
    for t in range(2): l = Lienzo(30, 440); [l.linea([(0, y + 11 * t), (0, y + 16 + 11 * t)], HIELO, 5, 235) for y in range(-215, 195, 36)]; l.linea([(-10, 196), (0, 212), (10, 196)], BLANCO, 4); fr.append(l)
    return fr
def losa():
    l = Lienzo(150); l.gema([(-62, -50), (-20, -66), (40, -60), (66, -24), (60, 44), (18, 66), (-46, 60), (-66, 10)], BASALTO, grosor=3.4); l.gema([(-44, -36), (-10, -48), (14, -20), (-20, 0)], (120, 110, 122), grosor=1.6)
    for p in ([(-50, 30), (-20, 18), (4, 40), (36, 26)], [(20, -48), (30, -16), (50, -6)]): l.linea(p, TIERRA, 4); l.linea(p, AMBAR, 1.6)
    return [l]
def marea(): # mar que sube: el juego lo agranda cuatro veces
    fr = []
    for t in range(4):
        l = Lienzo(188, 120); cr = [(-94 + i * 7.9, -46 + 6 * math.sin(i * .9 + t * 1.57)) for i in range(25)]
        poli(l, cr + [(94, 60), (-94, 60)], MAR, 120); poli(l, [(x, y + 16) for x, y in cr] + [(94, 60), (-94, 60)], AGUA, 50); l.linea(cr, BLANCO, 3); l.linea([(x, y + 6) for x, y in cr], AGUA, 2); fr.append(l)
    return fr
def espuma():
    fr = []
    for t in range(3): l = Lienzo(150, 84); [l.disco((i - 4) * 15, 18 - 20 * abs(math.sin(i * 1.3 + t)) * (1 - abs(i - 4) / 6), 9 + (i + t) % 3 * 2, BLANCO if i % 2 else AGUA, 220) for i in range(9)]; l.linea([(-16, -8 - 5 * t), (0, -28 - 5 * t), (16, -8 - 5 * t)], AMBAR, 5); fr.append(l)
    return fr
def sello(c, k): # senala que elemento viene en el Juicio
    l = Lienzo(88); l.disco(0, 0, 32, (30, 24, 50), 220); l.aro(0, 0, 34, c, 4); l.gema({0: [(0, -22), (14, 2), (10, 16), (0, 21), (-10, 16), (-14, 2)], 1: regular(6, 21, .52), 2: [(-20, -12), (4, -16), (20, -6), (2, 0), (16, 12), (-12, 14), (-2, 4), (-16, 0)]}[k], c, grosor=1.6); l.halo(c, 1); return [l]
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
def gota(r, aro=0):
    l = Lienzo(2 * r + 14); l.disco(0, 0, r, MAR, 235); l.disco(0, 1, r * .68, AGUA); l.disco(-r * .32, -r * .36, r * .28, BLANCO); l.aro(0, 0, r, (190, 240, 255), 2.4)
    if aro: l.aro(0, 0, r + 3, AGUA, 1.6, 150)
    return l
def agua_y_viento():
    ola = []
    for t in range(2):
        l = Lienzo(116, 92); cr = [(-50 + i * 10, 20 - 18 * math.cos((i - 5) * .3) + 3 * seno(t, i)) for i in range(11)]
        poli(l, [(x, 20 + y) for x, y in cr] + [(x * .9, y - 34) for x, y in reversed(cr)], MAR, 225); l.linea([(x, y + 18) for x, y in cr], BLANCO, 5); l.linea([(x * .95, y + 6) for x, y in cr], AGUA, 3.4); ola.append(l)
    return dict(GotaAgua=[gota(13)], GotaMarea=[gota(15, 1), gota(16, 1)], OlaCarril=ola, CorrienteViento=corriente(VIENTO, (220, 255, 240)))
def proyectiles():
    chispa = []
    for t in range(3):
        l = Lienzo(48)
        for i in range(5): a = i * 1.257 + t; rayo(l, 0, 0, 18 * math.cos(a), 18 * math.sin(a), RAYO, 1.6, 3, 4, t * 9 + i)
        l.nucleo(0, 0, 7, RAYO, 1); chispa.append(l)
    sube = []
    for k in range(2): l = Lienzo(44, 52); l.linea([(-10, 8 - 4 * k), (0, -6 - 4 * k), (10, 8 - 4 * k)], AGUA, 4, 230); l.disco(0, 14, 6, AGUA, 170); sube.append(l)
    balas(**agua_y_viento(), ZonaTierra=circulo_aviso(46, TIERRA), RutaElemental=ruta(), SombraColumna=sombra(), LatigoCola=latigo(), CarrilAve=carril(VIENTO), GuiaHielo=guia(), BloqueMuro=losa(), MareaAlta=marea(), EspumaAviso=espuma(), SelloAgua=sello(AGUA, 0), SelloHielo=sello(HIELO, 1), SelloViento=sello(VIENTO, 2), GotaResaca=sube,
          CopoHielo=[bala(44, 44, regular(6, 15, a), HIELO, ESC, BLANCO) for a in (0, .52)], ChispaElectrica=chispa,
          RocaBasalto=[bala(76, 76, giro([(0, 30), (22, 20), (28, -8), (12, -28), (-14, -26), (-28, -4), (-20, 20)], a), BASALTO, TIERRA, TIERRA) for a in (0, 25)], FragmentoBasalto=[bala(36, 36, [(0, 13), (11, 2), (6, -11), (-8, -9), (-11, 4)], (226, 150, 110), MAGMA, BLANCO)])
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
