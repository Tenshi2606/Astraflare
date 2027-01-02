"""Arte PROVISIONAL del Mundo Psiquico (r89). Uso: python3 Herramientas/arte/generar_mundo_psiquico.py [carpeta de prueba]"""
from arte_mundos import *
M = 'MundoPsiquico'
VIO, LILA, ROSA, CIAN, TINTA, HUESO, LIMA = (150, 80, 240), (205, 160, 255), (255, 110, 210), (110, 235, 255), (52, 34, 92), (236, 226, 246), (200, 255, 120)

def vigia(t=0, cierra=0.0, mira=0):
    """Ojo con cuatro parpados de metal que se cierran como un obturador."""
    l = Lienzo(128); b = 3 * seno(t)
    for i in range(3): a = -2.3 + i * .72; l.linea([(30 * math.cos(a), 30 * math.sin(a)), (52 * math.cos(a) + b, 52 * math.sin(a))], TINTA, 5); l.gema([(54 * math.cos(a) + b + x, 54 * math.sin(a) + y) for x, y in regular(4, 7)], LILA)
    l.gema(regular(10, 38, .3), TINTA, grosor=2); ojo(l, 0, 2, 25, VIO, py=5 + 2 * mira); l.nucleo(0, 7 + 2 * mira, 4 + 5 * cierra, ROSA, .6 + cierra)
    for i in range(4):
        d = 15 - 13 * cierra; l.gema([(x, y + 2) for x, y in giro([(-30, -34), (30, -34), (22, -d - 2), (0, -d + 5), (-22, -d - 2)], i * 90 + 45)], (122, 106, 166), grosor=1.4)
    l.halo(ROSA if cierra > .6 else VIO, .6 + .6 * cierra); return l
def medusa(t=0, pulso=0.0):
    """Campana de cristal con un cerebro dentro."""
    l = Lienzo(128); k = 1 + .08 * seno(t) - .2 * pulso
    for i in range(6): x = -25 + i * 10; p = [(x * k, 6), (x + 5 * seno(t, i), 24), (x - 7 * seno(t, i), 40), (x * 1.2 + 6 * seno(t, i + 1), 56)]; l.linea(p, VIO, 3.4, 200); l.linea(p, LILA, 1.2)
    c = [(-42 * k, 6), (-38 * k, -20), (-20 * k, -42), (0, -50), (20 * k, -42), (38 * k, -20), (42 * k, 6), (22, 0), (0, 8), (-22, 0)]
    poli(l, c, VIO, 110, LILA, 2)
    for s in (-1, 1):
        l.gema([(s * 1, -34), (s * 14, -36), (s * 25, -24), (s * 24, -8), (s * 12, -3), (s * 1, -6)], ROSA, grosor=1.3)
        for q in ([(4, -28), (14, -27), (12, -20)], [(6, -12), (14, -14), (20, -20)]): l.linea([(s * x, y) for x, y in q], (160, 50, 150), 2)
    l.nucleo(0, -20, 4 + 6 * pulso, BLANCO, .6 + pulso); l.linea([(-28 * k, -26), (-16 * k, -38)], BLANCO, 2.5, 200); l.halo(ROSA if pulso else VIO, .7 + .6 * pulso); return l
def marioneta(t=0, tensa=0.0, tiro=0):
    """Muneca articulada que cuelga de hilos; cabeza de media luna."""
    l = Lienzo(128); a = 8 * seno(t); h = -62
    for x, y in ((-34, -6 - a), (34, -6 + a), (0, -34), (-14, 38 + a * .5), (14, 38 - a * .5)): l.linea([(x * .6, h), (x, y)], LILA, 1.2 + tensa, 130 + int(100 * tensa))
    for s in (-1, 1):
        q = a * s; l.linea([(s * 12, -12), (s * 26, -2 + q * .5), (s * 34, -6 + q)], HUESO, 5); l.gema([(s * 34 + x, -6 + q + y) for x, y in regular(4, 7)], ROSA); l.disco(s * 26, -2 + q * .5, 3.5, VIO)
        l.linea([(s * 6, 16), (s * 11, 28), (s * 14, 42 - q * .5)], HUESO, 5); l.disco(s * 11, 28, 3.5, VIO); l.gema([(s * 14 - 5, 42 - q * .5), (s * 14 + 5, 42 - q * .5), (s * 14, 58 - q * .5)], VIO)
    l.gema([(-14, -16), (14, -16), (9, 4), (16, 18), (-16, 18), (-9, 4)], VIO, grosor=1.5); l.gema([(0, -10), (6, 0), (0, 10), (-6, 0)], CIAN)
    l.disco(0, -34, 15, HUESO); l.disco(5, -37, 12, TINTA); l.nucleo(-6, -31, 3.4, ROSA, 1 + tensa); l.nucleo(6, -31, 3.4, ROSA if tiro or tensa else VIO, 1 + tensa)
    l.halo(ROSA if tensa else LILA, .5 + .6 * tensa); return l
def polilla(t=0, brillo=0.0, falsa=0):
    """Alas con ojos y cuerpo de humo. La copia no tiene nucleo."""
    l = Lienzo(144, 112); f = [0, 14, 24, 12][t % 4]; c, d = ((104, 78, 150), (130, 110, 170)) if falsa else (VIO, LILA)
    for s in (1, -1):
        m = lambda p: [(s * x, y) for x, y in giro(p, f, 6, -6)]
        l.gema(m([(5, -12), (28, -42), (62, -40), (64, -12), (40, 4), (8, 4)]), c, 225, grosor=1.4); l.gema(m([(6, 2), (38, 6), (48, 28), (28, 42), (8, 20)]), TINTA, 225, d, 1.3)
        x, y = m([(44, -20)])[0]; ojo(l, x, y, 9, d if falsa else CIAN); x, y = m([(30, 22)])[0]; l.disco(x, y, 5, d)
    l.gema([(0, -24), (8, -8), (6, 20), (0, 38), (-6, 20), (-8, -8)], TINTA, grosor=1.3); par(l, [(2, -22), (12, -46), (8, -24)], d)
    for s in (-1, 1): l.disco(s * 4, -14, 2.8, d if falsa else ROSA)
    if not falsa: l.nucleo(0, 4, 5 + 5 * brillo, LIMA, .7 + brillo)
    l.halo(LILA if falsa else LIMA if brillo else VIO, .4 if falsa else .7 + .7 * brillo); return l
def sinaptico(t=0, carga=0.0):
    l = Lienzo(128); l.gema(regular(8, 40, t * .1), TINTA, grosor=2)
    for i in range(4): a = i * math.pi / 2 + .785; l.gema([(30 * math.cos(a) + x, 30 * math.sin(a) + y) for x, y in regular(6, 12, a)], VIO, grosor=1.4); rayo(l, 30 * math.cos(a), 30 * math.sin(a), 0, 0, CIAN if carga else LILA, 1.6, 4, 5, t * 5 + i)
    l.gema(regular(6, 20, .5), LILA, grosor=1.5); l.nucleo(0, 0, 10 + 5 * carga + seno(t), CIAN, 1); l.halo(CIAN if carga else VIO, .7 + .5 * carga); return l
def nodo(t=0, carga=0.0):
    l = Lienzo(64); l.gema(regular(6, 21, t * .2), (122, 106, 166), grosor=1.6); l.gema(regular(3, 13, t * .2 + .5), VIO); l.nucleo(0, 0, 6 + 4 * carga, CIAN, 1); l.halo(CIAN, .5 + .7 * carga); return l
def espectro(t=0, garra=0.0):
    """Manto vacio con mascara; sin pies, se deshace abajo."""
    l = Lienzo(128); o = [5 * seno(t, k) for k in range(5)]
    l.gema([(-14, -44), (14, -44), (34, -22), (38, 14), (30 + o[0], 48), (18, 30), (8 + o[1], 58), (-4, 34), (-14 + o[2], 54), (-20, 30), (-32 + o[3], 46), (-38, 14), (-34, -22)], TINTA, 235, VIO, 2)
    l.gema([(-10, -36), (10, -36), (18, -10), (0, 18), (-18, -10)], (28, 16, 56), grosor=1)
    l.gema([(-12, -32), (12, -32), (14, -14), (0, 8), (-14, -14)], HUESO, grosor=1.5)
    for s in (-1, 1):
        poli(l, [(s * 3, -18), (s * 11, -24), (s * 10, -14)], ROSA if garra else VIO); x, y = s * (38 + 8 * garra), 4 + 20 * garra; l.linea([(s * 28, -8), (x, y)], TINTA, 9)
        for k in (-1, 0, 1): l.linea([(x, y), (x + k * 6 + s * 2, y + 16)], LILA, 3)
    l.halo(ROSA if garra else VIO, .7 + .5 * garra); return l

# ---------- jefes ----------
MASC = {'Ira': ((255, 90, 120), 0), 'Calma': (CIAN, 1), 'Engano': (LIMA, 2), 'Duelo': ((170, 150, 255), 3)}
def mascara(l, x, y, r, n, viva=1):
    c, k = MASC[n]; l.gema([(x + a * r, y + b * r) for a, b in ((-.75, -.9), (.75, -.9), (.95, 0), (.5, .8), (0, 1.1), (-.5, .8), (-.95, 0))], HUESO if viva else (150, 138, 172), grosor=1.6)
    for s in (-1, 1):
        q = [[(.15, -.05), (.7, -.45), (.62, .05)], [(.18, -.15), (.66, -.15), (.42, .05)], [(.2, -.4), (.62, -.2), (.25, .05)], [(.18, -.35), (.68, -.05), (.3, .05)]][k]; poli(l, [(x + s * a * r, y + b * r) for a, b in q], c if viva else TINTA)
    b = [[(-.4, .6), (0, .42), (.4, .6)], [(-.3, .5), (.3, .5)], [(-.45, .35), (0, .68), (.45, .35)], [(-.25, .68), (0, .5), (.25, .68)]][k]; l.linea([(x + a * r, y + e * r) for a, e in b], c if viva else TINTA, max(1.5, r * .11))
def oraculo(t=0, cara='Calma', alza=0.0, fase=1, golpe=0):
    """Rostro central con mascaras en orbita; la mascara puesta anuncia el patron. 220 x 200."""
    l = Lienzo(220, 200); c = MASC[cara][0]; R = 80 + 3 * seno(t)
    l.aro(0, 0, R, VIO, 2, 130); l.aro(0, 0, R * .78, LILA, 1.2, 110)
    for i, n in enumerate(list(MASC) + ['Ira', 'Duelo'] * (fase > 1)): a = i * 2 * math.pi / (4 + 2 * (fase > 1)) + t * .12 - .5; x, y = R * math.cos(a), R * .86 * math.sin(a); l.linea([(0, 0), (x, y)], VIO, 2, 90); mascara(l, x, y, 15 + 2 * (n == cara), n, n == cara or fase == 3)
    for s in (-1, 1):  # manto y manos
        l.gema([(s * 14, -46), (s * 46, -34), (s * 56, 10), (s * 38, 48), (s * 16, 34)], TINTA, grosor=2); x, y = s * (62 - 6 * alza), 40 - 54 * alza + 2 * seno(t, s); l.gema([(x + a, y + b) for a, b in regular(5, 11, s)], LILA, grosor=1.4)
        for k in (-1, 0, 1): l.linea([(x, y), (x + k * 7, y + 17)], HUESO, 3.2)
    l.gema([(0, -70), (20, -50), (0, -30), (-20, -50)], VIO, grosor=1.8); l.nucleo(0, -50, 7 + 3 * alza, c, 1); l.gema(regular(10, 42, .3), TINTA, grosor=2); mascara(l, 0, 0, 32, cara)
    if golpe: l.linea([(-16, -30), (-4, -8), (-12, 8), (2, 28)], ROSA, 3)
    if fase == 3: l.linea([(14, -30), (6, -10), (16, 6)], ROSA, 2.5)
    l.halo(c, .6 + .4 * alza, 4); return l
def arquitecto(t=0, fase=1, abre=0.0, golpe=0):
    """Poliedro con un ojo de vacio y cuatro manos de geometria. 220 x 200."""
    l = Lienzo(220, 200); c = [CIAN, ROSA, LIMA][fase - 1]; e = 8 + 24 * abre
    for i in range(fase + 1):
        p = giro(regular(4, 86 - i * 9, 0, 78 - i * 9), t * 7 + i * 30); l.linea(p + [p[0]], c if i % 2 else VIO, 2, 170)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        q = [(sx * (x + e * .5), sy * (y + e * .5)) for x, y in ((0, 52), (16, 16), (52, 0), (34, 34))]; l.gema(q, VIO if i % 2 else (96, 70, 176), grosor=2); l.linea([q[0], q[2]], LILA, 1.3, 180)
        x, y = sx * (78 - 4 * seno(t, i)), sy * (40 + 5 * seno(t, i)) - 12 * abre; l.gema([(x + a, y + b) for a, b in regular(4, 13, .78 + .2 * i)], HUESO, grosor=1.6)
        for k in (-1, 0, 1): l.gema([(x + k * 8 - 3, y + 8), (x + k * 8 + 3, y + 8), (x + k * 9, y + 26)], LILA, grosor=1)
    l.disco(0, 0, 24 + 8 * abre, (8, 4, 20)); l.aro(0, 0, 24 + 8 * abre, c, 3); l.aro(0, 0, 15 + 5 * abre, LILA, 1.6, 200); l.nucleo(0, 0, 7 + 4 * abre, BLANCO if golpe else c, 1)
    l.halo(c, .6 + .4 * abre, 4); return l

def criaturas():
    R = range(4)
    def an(f, av, at, extra=None): return {'Idle': [f(t) for t in R], 'Aviso': av, 'Ataque': at, 'Dead': muerte(f(0)), **(extra or {})}
    enemigo(M, 'Vigia_Mental', an(vigia, [vigia(0, .4), vigia(1, .8), vigia(2, 1)], [vigia(1, 0, 1), vigia(3, .2, 1)]))
    enemigo(M, 'Medusa_Psionica', an(medusa, [medusa(0, .4), medusa(1, .8), medusa(2, 1)], [medusa(1, -.5), medusa(3, -.2)]))
    enemigo(M, 'Marioneta_Astral', an(marioneta, [marioneta(0, .5), marioneta(2, 1)], [marioneta(1, .3, 1), marioneta(3, .1, 1)]))
    enemigo(M, 'Polilla_Onirica', an(polilla, [polilla(0, .5), polilla(2, 1)], [polilla(1, 1), polilla(3, .7)]))
    F = lambda t=0: polilla(t, 0, 1); enemigo(M, 'Polilla_Ilusion', an(F, [F(0), F(2)], [F(1), F(3)]))
    enemigo(M, 'Nucleo_Sinaptico', an(sinaptico, [sinaptico(0, .5), sinaptico(2, 1)], [sinaptico(1, 1), sinaptico(3, .7)]))
    enemigo(M, 'Nodo_Sinaptico', an(nodo, [nodo(0, .5), nodo(2, 1)], [nodo(1, 1), nodo(3, .6)]))
    enemigo(M, 'Espectro_Abisal', an(espectro, [espectro(0, .5), espectro(2, .8)], [espectro(1, 1), espectro(3, .8)]))
def jefes():
    C = {}
    for f in (1, 2, 3):
        s = '' if f == 1 else f'_F{f}'; n0 = 'Calma' if f < 3 else 'Ira'
        C.update({'Idle' + s: [oraculo(t, n0, 0, f) for t in range(4)], 'Preparar' + s: [oraculo(0, n0, .5, f), oraculo(2, n0, .9, f)], 'Ataque' + s: [oraculo(1, n0, .3, f), oraculo(3, n0, .2, f)], 'Golpe' + s: [oraculo(1, n0, 0, f, 1)], 'Cambio' + s: [oraculo(i, list(MASC)[i], .3 * i, f) for i in range(4)]})
        for e in MASC: C[e + s] = [oraculo(0, e, .5, f), oraculo(2, e, .8, f)]
    C['Dead'] = muerte(oraculo(0, 'Duelo', 0, 3), 7); jefe(M, 'Oraculo_Mentes', C); C = {}
    for f in (1, 2, 3):
        s = '' if f == 1 else f'_F{f}'
        C.update({'Idle' + s: [arquitecto(t, f) for t in range(4)], 'Preparar' + s: [arquitecto(0, f, .4), arquitecto(2, f, .8)], 'Ataque' + s: [arquitecto(1, f, 1), arquitecto(3, f, .8)], 'Golpe' + s: [arquitecto(1, f, 0, 1)], 'Cambio' + s: [arquitecto(i, f, .3 * i) for i in range(4)]})
    C['Dead'] = muerte(arquitecto(0, 3, .5), 7); jefe(M, 'Arquitecto_Vacio', C)
def proyectiles():
    def portal(t):
        l = Lienzo(92, 72)
        for i, c in enumerate((VIO, ROSA, LILA)): p = regular(9, 40 - i * 7, t * .3 * (1 - i), 26 - i * 5); l.linea(p + [p[0], p[1]], c, 3)
        l.disco(0, 0, 20, (10, 4, 26), 255, 0, 13); l.halo(VIO, .9); return l
    def eco(k): l = espectro(0); q = Lienzo(128); q.disco(0, 0, 44, VIO, 40 + 25 * k); q.aro(0, 0, 44 - 10 * k, ROSA, 2.5); q.linea([(-10, -12), (10, -12)], LILA, 3); q.linea([(0, -24), (0, 18)], LILA, 2, 150); return q
    def arco(t): l = Lienzo(100, 48); l.aro(0, -62, 74, VIO, 12, 150, 52, 128); l.aro(0, -62, 74, ROSA, 6, 230, 52, 128); l.aro(0, -62, 74 + 2 * t, BLANCO, 2, 255, 55, 125); return l
    def casilla(k): l = Lienzo(120); poli(l, [(-54, -54), (54, -54), (54, 54), (-54, 54)], VIO, 75 + 45 * k, ROSA, 3.5); l.linea([(-20 - 14 * k, 0), (20 + 14 * k, 0)], ROSA, 2); l.linea([(0, -20 - 14 * k), (0, 20 + 14 * k)], ROSA, 2); return l
    def vacio(k): l = Lienzo(120); l.gema([(-52, -52), (52, -52), (52, 52), (-52, 52)], VIO, 235, ROSA, 3); l.gema(regular(4, 40, k * .4), (14, 6, 34), 240, LILA, 2); l.nucleo(0, 0, 9, ROSA, 1); return l
    def ancla(t): l = Lienzo(72, 96); l.gema([(0, -42), (16, -20), (10, 26), (0, 42), (-10, 26), (-16, -20)], (122, 106, 166), grosor=2); l.linea([(-26, 10), (-14, 26), (0, 30), (14, 26), (26, 10)], LILA, 4); l.nucleo(0, -12, 7 + 1.5 * t, CIAN, 1); l.halo(VIO, .8); return l
    av, ra = haz(56, (TINTA, VIO, ROSA), ROSA)
    balas(AgujaMental=[bala(20, 52, [(0, 24), (4, 0), (0, -22), (-4, 0)], ROSA, ROSA, BLANCO)], HiloAguja=[bala(20, 48, [(0, 20), (4, 8), (2, -20), (-2, -20), (-4, 8)], HUESO, ROSA, ROSA)], EsferaPsi=[bala(44, 44, regular(8, 15, a), VIO, LILA, BLANCO) for a in (0, .2, .4)],
          OndaPsionica=[arco(0), arco(1)], PolvoOnirico=[bala(32, 32, regular(5, 10, a), LIMA, VIO, BLANCO) for a in (0, .4)], ChispaSinaptica=[bala(36, 36, regular(4, 13, a), CIAN, VIO, BLANCO) for a in (0, .5)], EcoAviso=[eco(k) for k in range(3)],
          PortalVacio=[portal(t) for t in range(3)], CasillaAviso=[casilla(k) for k in range(2)], CasillaVacio=[vacio(k) for k in range(2)], LineaMentalAviso=av, LineaMental=ra, AnclaMental=[ancla(t) for t in range(2)], MascaraFalsa=[oraculo_falso('Duelo')], MascaraReal=[oraculo_falso('Engano')])
def oraculo_falso(n): l = Lienzo(76); mascara(l, 0, 0, 27, n); l.halo(LIMA if n == 'Engano' else VIO, 1.3 if n == 'Engano' else .7); return l
def paisaje(cielo, medio):
    r = random.Random(8)
    for i in range(16):  # curvas de la mente y estrellas
        x, y, w = r.randint(0, 720), r.randint(0, 1280), r.randint(60, 220)
        for k in (-1280, 0, 1280):
            for q in range(3): cielo.ellipse([x - w - q * 18, y + k - w // 2 - q * 12, x + w + q * 18, y + k + w // 2 + q * 12], outline=r.choice([VIO, TINTA, ROSA]) + (34,), width=2)
    for i in range(90): x, y = r.randint(0, 719), r.randint(4, 1275); cielo.ellipse([x, y, x + 2, y + 2], fill=LILA + (150,))
    for s in (0, 1):  # escaleras y columnas flotantes, unas del reves
        for i in range(6):
            y = 90 + i * 213 + 70 * s; w = r.randint(40, 92); q = r.choice((-1, 1)); m = lambda x: 720 - x if s else x
            def f(yy, w=w, q=q):
                for k in range(4): a, b = sorted((m(0), m(w - k * 18))); h = yy + q * k * 24; medio.rectangle([a, h, b, h + 20], fill=(44 + 6 * k, 28 + 5 * k, 78 + 8 * k, 255), outline=VIO + (150,), width=2)
            repite(f, y)

if __name__ == '__main__':
    from multiprocessing import Pool  # cada parte en su proceso: unos segundos
    with Pool(4) as q: [x.get() for x in [q.apply_async(f) for f in (criaturas, jefes, proyectiles)]]
    fondo(M, (18, 8, 38), (46, 20, 74), paisaje)
