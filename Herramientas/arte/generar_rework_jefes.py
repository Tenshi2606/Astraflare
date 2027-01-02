"""Dibujos PROVISIONALES del rework de los jefes de la Caverna (r90): pinza abierta, brazo, cristales con vida, avisos y balas.
Uso: python3 Herramientas/arte/generar_rework_jefes.py [carpeta de prueba]. Arte final: sustituir cada PNG por otro del mismo nombre y tamano."""
import math
from generar_caverna_prismatica import Lienzo, giro, espejo, par, rota, bala, CIAN, VIOLETA, MAGENTA, NOCHE, ENEMIGOS, S
from generar_caverna_jefes import colosal, CUARZO, NACAR, PIZARRA, ORO, CUERNO, ROCA_G, JEFES, BALAS
BL = (255, 255, 255)
def serie(ruta, fr):
    for i, l in enumerate(fr): l.guarda(f'{ruta}_{i:02d}.png', getattr(l, 'alfa', 1))
def b_(n, fr): serie(f'{BALAS}/ProyectilesEnemigos_{n}', fr)

# ---------- Cangrejo ----------
def pinza_abierta(lado):  # mismas medidas que la pinza cerrada: hombro arriba, dedos separados y boca encendida
    l = Lienzo(90, 130); e = lambda p: [(lado * x, y) for x, y in p]
    l.gema(e([(-10, -58), (10, -58), (16, -30), (12, -18), (-12, -18), (-16, -30)]), PIZARRA)
    l.gema(e([(-30, -18), (-14, -30), (16, -28), (34, -8), (32, 14), (8, 18), (-22, 14), (-34, 2)]), CUARZO, grosor=1.8)
    l.gema(e([(-20, -14), (0, -22), (14, -10), (4, 8), (-16, 8)]), NACAR)
    l.gema(e([(-34, 0), (-16, 12), (-22, 30), (-24, 58), (-42, 44), (-44, 20)]), CUARZO, grosor=1.6)
    l.gema(e([(34, -4), (43, 16), (40, 44), (24, 60), (26, 34), (14, 12)]), (210, 165, 255), grosor=1.6)
    l.nucleo(0, 24, 10, MAGENTA, 1.2); l.halo(MAGENTA, 1.1, 4); return l
def eslabon():
    l = Lienzo(96, 44); l.gema([(-46, 0), (-34, -15), (-8, -12), (2, -17), (30, -13), (46, 0), (30, 13), (2, 17), (-8, 12), (-34, 15)], PIZARRA, grosor=2)
    l.gema([(-26, -6), (6, -9), (28, 0), (6, 9), (-26, 6)], CUARZO); l.linea([(-30, 0), (30, 0)], MAGENTA, 2, 200); l.halo(MAGENTA, .4, 2); return l
def circulo(r, c, n, dientes):  # zona de golpe: anillo con dientes que se cierra
    fr = []
    for k in range(n):
        l = Lienzo(2 * r + 16); l.disco(0, 0, r, c, 46 + 26 * k); l.aro(0, 0, r, c, 4, 245); l.aro(0, 0, r * (1 - .22 * k), BL, 2.5, 225)
        for i in range(dientes):
            a = i * 360 / dientes; l.gema(giro([(r - 20 + 4 * k, -6), (r - 4, -10), (r - 4, 10), (r - 20 + 4 * k, 6)], a), NACAR, 235)
        fr.append(l)
    return fr
def pasillo(largo, ancho, c):  # camino seguro: dos lineas y flechas que huyen del golpe. Origen arriba
    fr = []
    for k in range(3):
        l = Lienzo(ancho, largo); m = largo / 2; l.capa(lambda d: d.polygon(l.p([(-14, -m), (14, -m), (ancho / 2 - 4, m), (-ancho / 2 + 4, m)]), fill=c + (44,)))
        for s in (-1, 1): l.linea([(14 * s, -m), (s * (ancho / 2 - 4), m)], c, 3, 210)
        for y in range(int(-m) + 50 + 22 * k, int(m) - 10, 66): l.linea([(-15, y), (0, y + 15), (15, y)], BL, 4, 230)
        fr.append(l)
    return fr
def grieta_ruta():  # huella del camino de la embestida: apunta hacia abajo
    fr = []
    for k in range(2):
        l = Lienzo(150, 120); c = (255, 90, 150); l.capa(lambda d: d.polygon(l.p([(-66, -44), (66, -44), (66, 6), (0, 54), (-66, 6)]), fill=c + (52 + 34 * k,)))
        l.linea([(-62, 4), (0, 50), (62, 4)], BL, 5, 235); l.linea([(-62, -32), (0, 14), (62, -32)], c, 5, 230); fr.append(l)
    return fr
def franja():  # fila que van a cerrar las pinzas (720 de ancho a escala 2)
    fr = []
    for k in range(2):
        l = Lienzo(360, 62); l.capa(lambda d: d.rectangle(l.p([(-180, -24)])[0] + l.p([(180, 24)])[0], fill=MAGENTA + (50 + 34 * k,)))
        for y in (-26, 26): l.linea([(-180, y), (180, y)], BL, 2.4, 220)
        for i in range(5):
            x = 20 + i * 34 - 8 * k
            for s in (-1, 1): l.linea([(s * (x + 9), -11), (s * (x - 3), 0), (s * (x + 9), 11)], BL, 3.4, 225)
        fr.append(l)
    return fr
def mina(k=0, carga=0.0):
    l = Lienzo(96); g = 7 * math.sin(k * 1.57); r = 24 + 4 * carga
    for i in range(6): l.gema(giro([(-7, -r + 6), (0, -r - 14 - 5 * carga), (7, -r + 6)], i * 60 + g), CUARZO if i % 2 else VIOLETA)
    l.gema(giro([(r * math.cos(i * 1.047), r * math.sin(i * 1.047)) for i in range(6)], g), PIZARRA, grosor=2)
    l.nucleo(0, 0, 9 + 6 * carga, MAGENTA if carga < .6 else ORO, 1 + .5 * carga); l.halo(MAGENTA if carga < .6 else ORO, .7 + .6 * carga, 4); return l
def muerte(l, n=6): return [rota(l, n, k) for k in range(n)]
def nodo(n, idle, carga, mun=ENEMIGOS): serie(f'{mun}/{n}/{n}_Idle', idle); serie(f'{mun}/{n}/{n}_Carga', carga); serie(f'{mun}/{n}/{n}_Dead', muerte(idle[0]))
def cangrejo():
    for n, s in (('PinzaCuarzoI', -1), ('PinzaCuarzoD', 1)): serie(f'{JEFES}/Cangrejo_Colosal/PiezaBoss_{n}_Abierta', [pinza_abierta(s)])
    serie(f'{JEFES}/Cangrejo_Colosal/PiezaBoss_EslabonCuarzo', [eslabon()])
    for f in (2, 3):  # cambio de fase: se encoge, vibra y estalla la corona
        serie(f'{JEFES}/Cangrejo_Colosal/Cangrejo_Colosal_Cambio_F{f}', [colosal(0, f - 1, .5, 1), colosal(2, f - 1, 1.2, .9, -10), colosal(1, f, 2.2, .3, 18), colosal(3, f, 2.6, 0, 24)])
    nodo('Cristal_Mina', [mina(k) for k in range(4)], [mina(0, .5), mina(2, 1)])
    b_('CuarzoZona', circulo(96, MAGENTA, 3, 10)); b_('CuarzoPasillo', pasillo(330, 150, CIAN)); b_('CuarzoRuta', grieta_ruta()); b_('CuarzoFranja', franja())
    b_('CuarzoDormido', [bala(56, 56, giro([(0, 24), (12, 8), (24, -4), (8, -10), (0, -24), (-9, -9), (-23, -2), (-11, 9)], a), PIZARRA, MAGENTA, NACAR) for a in (0, 14)])
    b_('CuarzoCarga', [bala(24, 30, [(0, 12), (5, 0), (0, -12), (-5, 0)], ORO, MAGENTA, NACAR)])

# ---------- Coloso ----------
def prisma(k=0, carga=0.0, c=CIAN):
    l = Lienzo(120); b = 2 * math.sin(k * 1.57)
    l.gema([(0, -50 - b), (20, -20), (16, 22), (0, 50 + b), (-16, 22), (-20, -20)], c, grosor=2); l.gema([(0, -36), (9, -14), (6, 16), (0, 30), (-6, 16), (-9, -14)], NACAR if carga > .6 else CUERNO)
    for s in (1, -1): l.gema([(s * 24, -12 - b), (s * 33, 0 - b), (s * 24, 16 - b), (s * 20, 0 - b)], VIOLETA)
    l.nucleo(0, 0, 6 + 7 * carga, c if carga < .6 else MAGENTA, 1 + .5 * carga); l.halo(c, .8 + .6 * carga, 4); return l
def nucleo_suelto(k=0, carga=0.0):
    l = Lienzo(120); a = k * 15
    for i in range(3): l.gema(giro([(34, -11), (50 + 5 * carga, 0), (34, 11), (40, 0)], a + i * 120), CUERNO)
    for i in range(3): l.gema(giro([(30, -7), (41, 0), (30, 7)], -a + 60 + i * 120), VIOLETA)
    l.aro(0, 0, 27, CIAN, 3, 230); l.nucleo(0, 0, 18 + 4 * carga, MAGENTA, 1.2 + .5 * carga); l.halo(MAGENTA, 1 + .5 * carga, 5); return l
def rayo(colores, w=72, alto=700):
    fr = []
    for q in range(2):
        l = Lienzo(w, alto); m = alto / 2
        for (x, c, a) in zip((.8 + .08 * q, .56, .38, .17), colores + [BL], (110, 200, 255, 255)): l.linea([(0, -m), (0, m)], c, w * x, a)
        fr.append(l)
    return fr
def barrido(s):  # aviso del rayo que gira: flechas hacia donde va a barrer (s = 1 derecha). Origen arriba
    fr = []
    for k in range(3):
        l = Lienzo(72, 700); l.linea([(0, -350), (0, 350)], ORO, 5, 235)
        for y in range(-330 + 26 * k, 350, 78): l.linea([(s * 4, y - 12), (s * 26, y), (s * 4, y + 12)], BL, 4, 220)
        fr.append(l)
    return fr
def hilo():  # energia del nucleo al cristal: 200 de largo, origen arriba
    fr = []
    for k in range(2):
        l = Lienzo(40, 200); l.linea([(0, -100), (0, 100)], VIOLETA, 20 - 5 * k, 120); l.linea([(0, -100), (0, 100)], CIAN, 9 + 3 * k, 230); l.linea([(0, -100), (0, 100)], BL, 4, 255); fr.append(l)
    return fr
def coloso():
    nodo('Cristal_Prisma', [prisma(k) for k in range(4)], [prisma(0, .5), prisma(2, 1)]); nodo('Cristal_Nucleo', [nucleo_suelto(k) for k in range(4)], [nucleo_suelto(0, .5), nucleo_suelto(2, 1)])
    b_('MeridianoRayo', rayo([ORO, MAGENTA, (255, 150, 90)])); b_('MeridianoAvisoD', barrido(1)); b_('MeridianoAvisoI', barrido(-1)); b_('PrismaHilo', hilo())
    b_('GeodaGrande', [bala(104, 104, giro([(0, 46), (30, 32), (46, 2), (34, -30), (4, -46), (-30, -34), (-46, -4), (-32, 32)], a), ROCA_G, CIAN, VIOLETA) for a in (0, 11)])
    b_('GeodaMedia', [bala(64, 64, giro([(0, 27), (20, 14), (26, -8), (6, -27), (-18, -20), (-26, 6)], a), ROCA_G, MAGENTA, CIAN) for a in (0, 16)])
    b_('DestinoGeoda', circulo(54, CIAN, 3, 6))
    fr = []
    for k in range(3):  # aguja: brota del suelo, crece y se enciende
        l = Lienzo(44, 120); l.gema([(0, 54), (11, 20), (8, -40), (0, -50), (-8, -40), (-11, 20)], (CIAN, VIOLETA, MAGENTA)[k], grosor=2); l.linea([(0, 46), (0, -36)], BL, 2 + 2 * k, 120 + 60 * k); l.halo((CIAN, VIOLETA, MAGENTA)[k], .5 + .5 * k, 4); fr.append(l)
    b_('AgujaBrote', fr); l = Lienzo(44, 120); l.gema([(0, 56), (12, 16), (7, -46), (0, -54), (-7, -46), (-12, 16)], MAGENTA, grosor=2); l.linea([(0, 48), (0, -40)], BL, 7, 255); l.halo(MAGENTA, 1.6, 5); b_('AgujaLista', [l])
if __name__ == '__main__': cangrejo(); coloso()
