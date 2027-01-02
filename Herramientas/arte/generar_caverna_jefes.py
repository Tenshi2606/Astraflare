"""Dibujos PROVISIONALES de los jefes de la Caverna Prismatica y sus balas (r89). Uso: python3 Herramientas/arte/generar_caverna_jefes.py [carpeta de prueba]
Para poner el arte final basta con sustituir cada PNG por otro del mismo nombre y tamano."""
import math, os, random, sys
from generar_caverna_prismatica import Lienzo, giro, espejo, par, rota, bala, CIAN, VIOLETA, MAGENTA, NOCHE, S
from PIL import Image
JEFES, BALAS = 'assets/sprites/Jefes/Constelacion1/CavernaPrismatica', 'assets/sprites/Proyectiles/ProyectilesEnemigos'
CUARZO, NACAR, PIZARRA, ORO = (238, 205, 255), (255, 240, 250), (70, 74, 110), (255, 205, 90)
def grietas(l, n, color, semilla, rx, ry, cy=0):
    """Grietas luminosas: marcan la fase."""
    r = random.Random(semilla)
    for i in range(n):
        a = r.uniform(0, 6.28); x, y = rx * .95 * math.cos(a), cy + ry * .95 * math.sin(a); p = [(x, y)]
        for _ in range(4): x, y = x * .72 + r.uniform(-7, 7), cy + (y - cy) * .72 + r.uniform(-7, 7); p.append((x, y))
        l.linea(p, color, 3.4, 110); l.linea(p, (255, 255, 255), 1.3, 240)

# ---------- Cangrejo de Cuarzo Colosal (200 x 160, se ve al doble) ----------
def colosal(t=0, fase=1, brillo=.7, cierra=0.0, patas=0, golpe=0):
    l = Lienzo(200, 160); b = [0, 1.5, 3, 1.5][t % 4]; nuc = [MAGENTA, (255, 90, 150), (255, 130, 60)][fase - 1]
    for i in range(3):  # patas: cortas y abiertas, para que vuele como una nave
        a = 9 * math.sin(t * 1.57 + i * 2) + patas
        par(l, giro([(58, 14 + i * 13), (88 - i * 6, 24 + i * 15), (92 - i * 8, 40 + i * 13), (78 - i * 6, 32 + i * 13), (54, 24 + i * 12)], a, 58, 18 + i * 13), PIZARRA)
    alto = [0, 4, 10][fase - 1] * 0
    for x, h, w in ((0, 34, 13), (26, 28, 11), (48, 20, 9)):  # corona de cristales; en fase 3 faltan puntas
        if fase == 3 and x == 26: h = 10
        for s in ((1,) if x == 0 else (1, -1)):
            l.gema([(s * (x - w), -34 + abs(x) * .28), (s * x + s * x * .12, -38 - h + abs(x) * .3 - b * .5), (s * (x + w), -32 + abs(x) * .32)], CUARZO)
    coraza = [(-70, -4), (-54, -32), (-24, -44), (24, -44), (54, -32), (70, -4), (58, 26), (30, 44), (-30, 44), (-58, 26)]
    l.gema(coraza, VIOLETA, grosor=2)
    par(l, [(8, -40), (48, -30), (62, -6), (40, 0), (14, -14)], CUARZO); par(l, [(64, 0), (40, 6), (34, 30), (54, 24)], CUARZO)
    l.gema([(-9, -42), (9, -42), (12, -16), (0, -8), (-12, -16)], NACAR)
    l.disco(0, 14, 30, NOCHE); l.aro(0, 14, 30, CUARZO, 3)
    l.nucleo(0, 14, 17 + 4 * brillo - 6 * cierra, nuc, .8 + brillo * .5)
    if cierra: par(l, [(2, -16 + 8 * (1 - cierra)), (30, -4), (32, 26), (4, 44 - 8 * (1 - cierra))], CUARZO)  # se tapa el nucleo
    for s in (-1, 1):
        l.linea([(s * 15, -28), (s * 20, -50 - b)], PIZARRA, 4); l.nucleo(s * 20, -52 - b, 5, (255, 255, 255) if not golpe else nuc, .8)
    if fase > 1: grietas(l, 5 if fase == 2 else 10, nuc, 11, 64, 40)
    l.halo(nuc, .6 + .5 * brillo + .2 * (fase - 1), 4); return l
def pinza(lado=1, fase=1):
    """Pieza que gira: el hombro arriba (origen) y la boca abajo. 90 x 130."""
    l = Lienzo(90, 130); e = lambda p: [(lado * x, y) for x, y in p]
    l.gema(e([(-10, -58), (10, -58), (16, -30), (12, -18), (-12, -18), (-16, -30)]), PIZARRA)
    l.gema(e([(-30, -18), (-14, -30), (16, -28), (34, -8), (32, 16), (8, 22), (-22, 18), (-34, 2)]), CUARZO, grosor=1.8)
    l.gema(e([(-20, -14), (0, -22), (14, -10), (4, 8), (-16, 8)]), NACAR)
    l.gema(e([(-34, 2), (-20, 16), (-10, 20), (-14, 40), (-2, 60), (-26, 48), (-38, 26)]), CUARZO, grosor=1.6)
    l.gema(e([(34, 0), (36, 28), (22, 56), (6, 62), (18, 38), (10, 20), (22, 14)]), (210, 165, 255), grosor=1.6)
    l.nucleo(0, 26, 6, MAGENTA, 1); l.halo(MAGENTA, .7, 3); return l

def jefes():
    C = {}
    for f in (1, 2, 3):
        s = '' if f == 1 else f'_F{f}'
        C.update({'Idle' + s: [colosal(t, f) for t in range(4)], 'Preparar' + s: [colosal(0, f, 1.5, 0, -14), colosal(2, f, 2.1, 0, -14)], 'Ataque' + s: [colosal(1, f, 1.2, 0, 12), colosal(3, f, 1.5, 0, 12)],
                  'Cerrado' + s: [colosal(0, f, .4, 1), colosal(2, f, .9, 1)], 'Golpe' + s: [colosal(1, f, .2, 0, 20, 1)], 'Aviso' + s: [colosal(0, f, 1.8, .5, -20), colosal(2, f, 2.3, .5, -20)], 'Picado' + s: [colosal(1, f, 2, .2, 26), colosal(3, f, 2.4, .2, 26)]})
    C['Dead'] = muerte(colosal(0, 3, 1))
    guarda('Cangrejo_Colosal', C)
    for n, s in (('PinzaCuarzoI', -1), ('PinzaCuarzoD', 1)): pinza(s).guarda(f'{JEFES}/Cangrejo_Colosal/PiezaBoss_{n}_00.png')
# ---------- Coloso Geodico (200 x 210, se ve al doble): roca gris por fuera, geoda encendida por dentro ----------
ROCA_G, CUERNO = (122, 122, 140), (200, 240, 255)
def coloso(t=0, fase=1, abre=0.0, brillo=.7, patas=0, golpe=0):
    l = Lienzo(200, 210); b = [0, 1.5, 3, 1.5][t % 4]; nuc = [CIAN, VIOLETA, MAGENTA][fase - 1]
    for i, (y, dy) in enumerate(((-26, -20), (4, 2), (32, 26))):  # seis patas largas
        a = (7 * math.sin(t * 1.57 + i * 2.1) + patas) * (1 if i else -1)
        par(l, giro([(46, y), (76, y + dy * .6 - 4), (80, y + dy * .6 + 6), (48, y + 10)], a, 46, y), PIZARRA); par(l, giro([(74, y + dy * .6 - 4), (92, y + dy * 1.5 + 6), (78, y + dy * .6 + 7)], a, 46, y), ROCA_G)
    for x, h, w, c in ((0, 40, 12, CIAN), (24, 32, 10, VIOLETA), (44, 22, 8, MAGENTA)):  # cristales del lomo
        for s_ in ((1,) if x == 0 else (1, -1)): l.gema([(s_ * (x - w), -44 + x * .4), (s_ * x * 1.16, -50 - h + x * .45 - b), (s_ * (x + w), -42 + x * .5)], c)
    cuerpo = [(-44, -46), (0, -60), (44, -46), (60, -8), (52, 32), (26, 54), (-26, 54), (-52, 32), (-60, -8)]
    l.gema(cuerpo, (60, 44, 120), grosor=2)
    r = random.Random(3)
    for i in range(16):  # interior de geoda
        a = i * 6.283 / 16; x, y = 50 * math.cos(a), 46 * math.sin(a) - 2; q = .45 + .2 * r.random()
        l.gema([(x + 9 * math.sin(a), y - 9 * math.cos(a)), (x * q, y * q), (x - 9 * math.sin(a), y + 9 * math.cos(a))], [CIAN, VIOLETA, MAGENTA][i % 3], grosor=.8)
    l.nucleo(0, -2, 19 + 3 * brillo, nuc, .9 + brillo * .5); l.aro(0, -2, 26 + 2 * brillo, CUERNO, 2, 220)
    g = -46 * abre - 4 * (fase - 1)
    elitro = [(0, -60), (28, -58), (56, -34), (64, 2), (54, 36), (28, 56), (2, 52)]
    for s_ in (1, -1):  # elitros de roca con vetas
        m = lambda p: [(s_ * x, y) for x, y in giro(p, g, 10, -56)]
        l.gema(m(elitro), ROCA_G, grosor=2.2)
        for q in ([(14, -48), (34, -44), (30, -20), (12, -22)], [(36, -24), (54, -8), (46, 14), (28, 4)], [(10, 6), (26, 10), (30, 36), (12, 42)]): l.gema(m(q), (152, 150, 168), grosor=1)
        l.linea(m([(8, -30), (26, -14), (20, 4), (40, 20), (34, 40)]), nuc, 2.6 + fase * .5, 150 + 30 * fase)
        l.linea(m([(8, -30), (26, -14), (20, 4), (40, 20), (34, 40)]), (255, 255, 255), 1, 200)
    l.gema([(-26, 44), (26, 44), (22, 66), (10, 74), (-10, 74), (-22, 66)], ROCA_G, grosor=1.8)  # cabeza y cuerno
    l.gema([(-9, 62), (9, 62), (5, 84), (0, 102 - b), (-5, 84)], CUERNO, grosor=1.6)
    for s_ in (-1, 1): l.nucleo(s_ * 15, 60, 4.5, (255, 255, 255) if golpe else nuc, 1)
    l.halo(nuc, .5 + .5 * brillo + .2 * fase, 4); return l
def muerte(l, n=7):
    """rota() trabaja en cuadrado: centra, rompe y recorta."""
    q = Lienzo(l.w); q.im.paste(l.im, (0, (l.w - l.h) // 2 * S)); fr = []
    for k in range(n):
        m = rota(q, n, k); m.im = m.im.crop((0, (l.w - l.h) // 2 * S, l.w * S, (l.w + l.h) // 2 * S)); m.h = l.h; fr.append(m)
    return fr
def guarda(n, an):
    for a, fr in an.items():
        for i, l in enumerate(fr): l.guarda(f'{JEFES}/{n}/{n}_{a}_{i:02d}.png', getattr(l, 'alfa', 1))

def jefe2():
    C = {}
    for f in (1, 2, 3):
        s = '' if f == 1 else f'_F{f}'
        C.update({'Idle' + s: [coloso(t, f) for t in range(4)], 'Preparar' + s: [coloso(0, f, .45, 1.2, -8), coloso(2, f, .7, 1.8, -8)], 'Ataque' + s: [coloso(1, f, 1, 1.5, 8), coloso(3, f, 1, 2, 8)], 'Golpe' + s: [coloso(1, f, .15, .2, 16, 1)]})
        if f > 1: C['Cambio' + s] = [coloso(0, f - 1, .2, 1), coloso(1, f - 1, .6, 1.6), coloso(2, f, 1.1, 2.2), coloso(3, f, .8, 2.6)]
    C['Dead'] = muerte(coloso(0, 3, 1)); guarda('Coloso_Geodico', C)

def proyectiles():
    def g(n, fr):
        for i, l in enumerate(fr): l.guarda(f'{BALAS}/ProyectilesEnemigos_{n}_{i:02d}.png')
    bloque = [(0, 27), (17, 14), (20, -8), (8, -26), (-10, -24), (-21, -6), (-16, 16)]
    g('CuarzoBloque', [bala(64, 64, giro(bloque, a), CUARZO, MAGENTA, NACAR) for a in (0, 12)])
    g('CuarzoLluvia', [bala(28, 64, [(0, 28), (8, 4), (5, -24), (0, -29), (-5, -24), (-8, 4)], CUARZO, MAGENTA, NACAR)])
    av = []
    for k in range(2):  # aviso de caida: flecha y columna tenue
        l = Lienzo(40, 90); l.capa(lambda d: d.rectangle(l.p([(-9, -45)])[0] + l.p([(9, 45)])[0], fill=MAGENTA + (55 + 40 * k,))); l.linea([(-10, 20), (0, 34), (10, 20)], NACAR, 3.5, 255); l.linea([(-10, 4), (0, 18), (10, 4)], MAGENTA, 3, 220); av.append(l)
    g('CuarzoLluviaAviso', av)

    # Coloso: rayo (origen arriba, 700 px hacia abajo), lanza, prisma, geoda y esquirla
    for n, k in (('PrismaRayoAviso', 0), ('PrismaRayo', 1)):
        fr = []
        for q in range(2):
            l = Lienzo(72, 700)
            if k:
                for w, c, a in ((58 + 6 * q, VIOLETA, 120), (42, MAGENTA, 190), (28, CIAN, 255), (13, (255, 255, 255), 255)): l.linea([(0, -350), (0, 350)], c, w, a)
            else:
                l.linea([(0, -350), (0, 350)], CIAN, 4, 230)
                for x in (-27, 27):
                    for y in range(-345 + 14 * q, 350, 28): l.linea([(x, y), (x, y + 12)], VIOLETA, 2.5, 170)
            fr.append(l)
        g(n, fr)
    g('LanzaGeoda', [bala(36, 110, [(0, 50), (9, 24), (7, -30), (0, -52), (-7, -30), (-9, 24)], ROCA_G, CIAN, CUERNO)])
    av = []
    for k in range(2):
        l = Lienzo(36, 400); l.capa(lambda d: d.rectangle(l.p([(-10, -200)])[0] + l.p([(10, 200)])[0], fill=CIAN + (38 + 34 * k,)))
        for y in range(-180 + 20 * k, 200, 60): l.linea([(-9, y), (0, y + 12), (9, y)], CUERNO, 3, 210)
        av.append(l)
    g('LanzaGeodaAviso', av)
    g('PrismaFlotante', [bala(64, 64, giro([(0, 26), (22, -13), (-22, -13)], a), c, MAGENTA, CUERNO) for a, c in ((0, CIAN), (60, VIOLETA))])
    fr = []
    for k in range(3):
        l = Lienzo(110); l.disco(0, 0, 46, VIOLETA, 50 + 30 * k); l.aro(0, 0, 46, CIAN, 3, 230); l.aro(0, 0, 14 + 12 * k, CUERNO, 2.5, 230)
        for i in range(5): l.linea([(0, 0), (18 * math.cos(i * 1.257), 18 * math.sin(i * 1.257)), (38 * math.cos(i * 1.257 + .3), 38 * math.sin(i * 1.257 + .3))], MAGENTA, 2.2, 120 + 60 * k)
        fr.append(l)
    g('GeodaMarca', fr)
    g('EsquirlaPrisma', [bala(32, 44, [(0, 18), (7, 2), (0, -18), (-7, 2)], VIOLETA, MAGENTA, CUERNO)])
    g('NucleoPrisma', [bala(44, 44, [(15 * math.cos(i * .785 + a), 15 * math.sin(i * .785 + a)) for i in range(8)], MAGENTA, VIOLETA, CUERNO) for a in (0, .39)])

if __name__ == '__main__':
    jefes(); jefe2(); proyectiles()
