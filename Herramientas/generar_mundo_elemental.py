"""Arte PROVISIONAL del Mundo Elemental (r89). Uso: python3 Herramientas/generar_mundo_elemental.py [carpeta de prueba]"""
from arte_mundos import *
M = 'MundoElemental'
FUEGO, AMBAR, HIELO, ESC, RAYO, TORM, BASALTO, MAGMA, VIENTO, HOJA = (255, 105, 40), (255, 215, 90), (150, 225, 255), (70, 130, 220), (255, 235, 90), (70, 90, 200), (88, 80, 92), (255, 90, 30), (150, 255, 205), (40, 150, 130)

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
    l = Lienzo(144); b = 2 * seno(t); brasa = MAGMA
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

# ---------- jefes ----------
AFIN = {'Fuego': (FUEGO, AMBAR), 'Hielo': (HIELO, BLANCO), 'Rayo': (RAYO, BLANCO), 'Roca': ((205, 120, 70), AMBAR)}
def titan(t=0, af=None, alza=0.0, fase=1, golpe=0):
    """Torso de roca con cuatro ofrendas elementales; el nucleo y las vetas toman el color de la afinidad. 220 x 190."""
    l = Lienzo(220, 190); b = 2.5 * seno(t); c, c2 = AFIN.get(af, ((190, 150, 255), BLANCO))
    for s in (-1, 1):  # hombros y punos
        x, y = s * (80 - 6 * alza), 22 + b * s - 46 * alza
        l.linea([(s * 42, -20), (s * 70, -8 - 20 * alza), (x, y)], c, 7, 190); l.gema([(x + a, y + d) for a, d in regular(7, 24, .25 * s)], BASALTO, grosor=2.2)
        l.gema([(x + a, y + d) for a, d in regular(5, 13, s)], c, grosor=1); l.gema([(s * 34, -48), (s * 62, -44), (s * 72, -22), (s * 54, -8), (s * 34, -18)], (108, 98, 116), grosor=2)
    l.gema([(-44, -50), (-16, -64), (16, -64), (44, -50), (50, -12), (34, 28), (0, 44), (-34, 28), (-50, -12)], BASALTO, grosor=2.4)
    for i, (e, v) in enumerate(AFIN.items()):  # gemas de los cuatro elementos
        x, y = [(-26, -36), (26, -36), (-28, 12), (28, 12)][i]; on = af == e or fase == 3
        l.gema([(x + a, y + d) for a, d in regular(4, 10 + 3 * on, 0)], v[0] if on else tuple(q // 2 + 30 for q in v[0]), grosor=1)
    for p in ([(-12, -52), (-6, -30), (-16, -18)], [(14, -50), (8, -30), (18, -16)], [(-20, 24), (-8, 18), (0, 34)], [(18, 26), (10, 16)]): l.linea(p, c, 3); l.linea(p, c2, 1.2)
    l.disco(0, -6, 23, (30, 22, 40)); l.aro(0, -6, 23, (150, 140, 160), 3); l.nucleo(0, -6, 14 + 4 * alza + fase, c, 1)
    l.gema([(-20, 46 + b), (20, 46 + b), (26, 62 + b), (12, 82 + b), (-12, 82 + b), (-26, 62 + b)], (108, 98, 116), grosor=2); par(l, [(16, 48 + b), (34, 34 + b), (30, 56 + b), (22, 62 + b)], c)
    for s in (-1, 1): l.nucleo(s * 10, 62 + b, 4.6, BLANCO if golpe else c, 1)
    l.halo(c, .6 + .3 * alza + .2 * fase, 4); return l
def arconte(t=0, fase=1, gesto=0.0, giro_=0, golpe=0):
    """Figura alada con tres anillos elementales. 220 x 200."""
    l = Lienzo(220, 200); f = [0, 8, 14, 7][t % 4] - 22 * gesto; col = [HIELO, RAYO, FUEGO]
    for k, (c, w, h) in enumerate(((VIENTO, 100, 24), (HIELO, 86, 20), (RAYO, 66, 16))):  # tres pares de alas
        for s in (1, -1): l.gema([(s * x, y) for x, y in giro([(8, -18 + k * 12), (w * .55, -34 - h + k * 18), (w, -28 + k * 20), (w * .7, -8 + k * 18), (10, -2 + k * 12)], f * (1 - .25 * k), 8, -10)], c, grosor=1.5)
    for i in range(fase + 1):  # anillos inclinados
        a = t * 22 + i * 60 + giro_; c = [RAYO, FUEGO, HIELO, VIENTO][i]; p = [(x * math.cos(math.radians(a)) - y * math.sin(math.radians(a)), x * math.sin(math.radians(a)) + y * math.cos(math.radians(a)) - 2) for x, y in regular(40, 62, 0, 17)]
        l.linea(p + [p[0]], c, 3.4, 225); l.linea(p + [p[0]], BLANCO, 1, 200); l.nucleo(p[0][0], p[0][1], 5, c, 1)
    l.gema([(0, -46), (16, -26), (20, 8), (10, 44), (0, 74), (-10, 44), (-20, 8), (-16, -26)], (60, 48, 120), grosor=2); l.gema([(0, -36), (9, -20), (9, 12), (0, 40), (-9, 12), (-9, -20)], (225, 215, 255), grosor=1)
    l.nucleo(0, -4, 11 + 4 * gesto, col[fase - 1], 1); l.gema([(-13, 30), (13, 30), (11, 50), (0, 60), (-11, 50)], (235, 228, 255), grosor=1.6)
    for s in (-1, 1): l.nucleo(s * 5.5, 43, 3.4, BLANCO if golpe else col[fase - 1], 1); l.gema([(s * 10, 32), (s * 24, 18), (s * 18, 40)], RAYO, grosor=1)
    l.halo(col[fase - 1], .7 + .4 * gesto, 4); return l

def criaturas():
    R = range(4)
    for n, d in {'Salamandra_Ignea': (lambda t=0: salamandra(t), [salamandra(0, .5, 1), salamandra(1, .9, 1), salamandra(2, 1.2, 2)], [salamandra(1, .2, 3), salamandra(2, 0, 2)], 0),
                 'Escarabajo_Glacial': (lambda t=0: glacial(t, .7, .7), [glacial(0, .3, 1), glacial(1, .6, 1.4), glacial(2, .9, 1.8)], [glacial(1, 1, 1.5), glacial(3, 1, 1)], [glacial(t, 0, .2) for t in R]),
                 'Mantarraya_Tormentosa': (mantarraya, [mantarraya(0, 1), mantarraya(1, 1), mantarraya(2, 1)], [mantarraya(1, 1), mantarraya(3, 1)], 0),
                 'Golem_Basalto': (golem, [golem(0, .4), golem(1, .8), golem(2, 1)], [golem(1, 0, 1), golem(2, 0, .6)], 0),
                 'Ave_Vendaval': (ave, [ave(0, 1), ave(2, 1)], [ave(1, 1), ave(3, 1)], 0),
                 'Medusa_Magmatica': (medusa, [medusa(0, .4), medusa(1, .8), medusa(2, 1.1)], [medusa(1, -.5), medusa(2, -.2)], 0)}.items():
        an = {'Idle': [d[0](t) for t in R], 'Aviso': d[1], 'Ataque': d[2], 'Dead': muerte(d[0](0))}
        if d[3]: an['Cerrado'] = d[3]
        enemigo(M, n, an)
def jefes():
    C = {}
    for f in (1, 2, 3):
        s = '' if f == 1 else f'_F{f}'
        C.update({'Idle' + s: [titan(t, None, 0, f) for t in range(4)], 'Preparar' + s: [titan(0, None, .5, f), titan(2, None, .9, f)], 'Ataque' + s: [titan(1, None, .2, f), titan(3, None, .1, f)], 'Golpe' + s: [titan(1, None, 0, f, 1)], 'Cambio' + s: [titan(i, list(AFIN)[i], .3 * i, f) for i in range(4)]})
        for e in AFIN: C[e + s] = [titan(0, e, .5, f), titan(2, e, .8, f)]
    C['Dead'] = muerte(titan(0, 'Fuego', 0, 3), 7); jefe(M, 'Titan_Elementos', C); C = {}
    for f in (1, 2, 3):
        s = '' if f == 1 else f'_F{f}'
        C.update({'Idle' + s: [arconte(t, f) for t in range(4)], 'Vuelo' + s: [arconte(t, f) for t in range(4)], 'Preparar' + s: [arconte(0, f, .6, 10), arconte(2, f, 1, 30)], 'Ataque' + s: [arconte(1, f, 1, 50), arconte(3, f, .8, 80)], 'Golpe' + s: [arconte(1, f, -.5, 0, 1)], 'Aviso' + s: [arconte(0, f, -1, 20), arconte(2, f, -1.3, 50)], 'Picado' + s: [arconte(1, f, -1.6, 0), arconte(3, f, -1.8, 90)], 'Cambio' + s: [arconte(i, f, .4 * i, i * 45) for i in range(4)]})
    C['Dead'] = muerte(arconte(0, 3), 7); jefe(M, 'Arconte_Primordial', C)
def proyectiles():
    zona = []
    for t in range(3):
        l = Lienzo(112); l.disco(0, 0, 46, FUEGO, 90, 5); l.aro(0, 0, 44, AMBAR, 3, 200)
        for i in range(9): a = i * .698 + t; llama(l, (34 * (i % 3) / 2) * math.cos(a), 12 + (34 * (i % 3) / 2) * math.sin(a), 22 + 5 * seno(t, i), 7, FUEGO, AMBAR, t + i)
        zona.append(l)
    bola = []
    for t in range(3):
        l = Lienzo(56, 72)
        for s in (-1, 0, 1): llama(l, s * 8, 10, 34 + 5 * seno(t, s), 8, FUEGO, AMBAR, t + s)
        l.nucleo(0, 14, 13, FUEGO, 1); l.nucleo(0, 14, 7, AMBAR, 1); bola.append(l)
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
    balas(BolaFuego=bola, ZonaFuego=zona, AstillaHielo=[bala(24, 56, [(0, 24), (6, 4), (4, -20), (-4, -20), (-6, 4)], HIELO, ESC, BLANCO)], CopoHielo=[bala(44, 44, regular(6, 15, a), HIELO, ESC, BLANCO) for a in (0, .52)], ChispaElectrica=chispa, LineaElectricaAviso=av, LineaElectrica=ra,
          RocaBasalto=[bala(76, 76, giro([(0, 30), (22, 20), (28, -8), (12, -28), (-14, -26), (-28, -4), (-20, 20)], a), BASALTO, MAGMA, MAGMA) for a in (0, 25)], FragmentoBasalto=[bala(36, 36, [(0, 13), (11, 2), (6, -11), (-8, -9), (-11, 4)], (226, 150, 110), MAGMA, BLANCO)],
          MediaLunaAire=luna, GotaMagma=[bala(32, 40, [(0, 16), (9, 6), (6, -6), (0, -16), (-6, -6), (-9, 6)], AMBAR, MAGMA, BLANCO)], ErupcionAviso=av2, ErupcionMagma=er, CirculoFuegoAviso=circulo_aviso(46, FUEGO), BloqueHielo=[muro], BloqueHieloAviso=av3,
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
