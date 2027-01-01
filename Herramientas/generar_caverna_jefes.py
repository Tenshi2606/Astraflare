"""Dibujos PROVISIONALES de los jefes de la Caverna Prismatica y sus balas (r89). Uso: python3 Herramientas/generar_caverna_jefes.py [carpeta de prueba]
Para poner el arte final basta con sustituir cada PNG por otro del mismo nombre y tamano."""
import math, os, random, sys
from generar_caverna_prismatica import Lienzo, giro, espejo, par, rota, bala, CIAN, VIOLETA, MAGENTA, NOCHE, S
from PIL import Image
JEFES, BALAS = 'assets/sprites/Jefes/Constelacion1/CavernaPrismatica', 'assets/sprites/ProyectilesEnemigos'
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
def muerte(l, n=7):
    """rota() trabaja en cuadrado: centra, rompe y recorta."""
    q = Lienzo(l.w); q.im.paste(l.im, (0, (l.w - l.h) // 2 * S)); fr = []
    for k in range(n):
        m = rota(q, n, k); m.im = m.im.crop((0, (l.w - l.h) // 2 * S, l.w * S, (l.w + l.h) // 2 * S)); m.h = l.h; fr.append(m)
    return fr
def guarda(n, an):
    for a, fr in an.items():
        for i, l in enumerate(fr): l.guarda(f'{JEFES}/{n}/{n}_{a}_{i:02d}.png', getattr(l, 'alfa', 1))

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

if __name__ == '__main__':
    jefes(); proyectiles()
