"""Animaciones PROVISIONALES (pixel art dibujado por codigo) de los enemigos y jefes del bosque nocturno.
Para poner el arte definitivo basta con cambiar los fotogramas de cada animacion en GDevelop (mismo nombre de animacion).
Uso: python Herramientas/generar_placeholders_bosque.py [carpeta del proyecto] [Objeto u Objeto_Animacion ...]
Con nombres de objeto solo se generan esos: sin ellos se sobrescriben TODAS las imagenes, tambien las que ya tengan arte definitivo."""
import math, os, sys
from PIL import Image, ImageDraw
RAIZ = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SOLO = sys.argv[2:]
BORDE = (14, 18, 38, 255)
NAVY, AZUL, GRIS = (28, 34, 66, 255), (44, 58, 104, 255), (72, 92, 144, 255)
CIAN, CIANC, TEAL = (30, 214, 226, 255), (176, 255, 250, 255), (24, 128, 132, 255)
VERDE, VERDEC = (96, 224, 92, 255), (210, 255, 150, 255)
ROSA, ROSAC, MORA = (232, 62, 156, 255), (255, 150, 206, 255), (122, 36, 140, 255)
AMBAR, AMBARC, MARRON = (236, 160, 52, 255), (255, 226, 130, 255), (92, 56, 48, 255)
BLANCO = (255, 255, 255, 255)

def lienzo(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def contorno(im, color=BORDE):
    a = im.getchannel('A').point(lambda v: 255 if v > 200 else 0); w, h = im.size
    s = Image.new('L', im.size, 0)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): s.paste(255, (dx, dy), a)
    base = Image.new('RGBA', im.size, (0, 0, 0, 0)); base.paste(color, (0, 0), s); base.alpha_composite(im); return base
def elipse(d, cx, cy, rx, ry, c): d.ellipse((round(cx - rx), round(cy - ry), round(cx + rx), round(cy + ry)), fill=c)
def bola(d, cx, cy, rx, ry, osc, med, cla):
    elipse(d, cx, cy, rx, ry, osc); elipse(d, cx - rx * .12, cy - ry * .15, rx * .8, ry * .78, med); elipse(d, cx - rx * .35, cy - ry * .42, rx * .3, ry * .24, cla)
def petalo(d, cx, cy, ang, largo, ancho, c, claro=None):
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)
    def p(t, s): return (cx + ux * largo * t - uy * ancho * s, cy + uy * largo * t + ux * ancho * s)
    d.polygon([p(0, 0), p(.35, .42), p(.7, .5), p(1, 0), p(.7, -.5), p(.35, -.42)], fill=c)
    if claro: d.line([p(.25, 0), p(.85, 0)], fill=claro, width=1)
def liana(d, x, y, ang, largo, fase, c, g=1):
    pts = []
    for i in range(largo // 3 + 1):
        a = math.radians(ang); s = math.sin(i * .8 + fase) * 1.8
        pts.append((x + math.cos(a) * i * 3 - math.sin(a) * s, y + math.sin(a) * i * 3 + math.cos(a) * s))
    d.line(pts, fill=c, width=g)
def tinte(im, color, k):
    r = Image.blend(im, Image.new('RGBA', im.size, color), k); r.putalpha(im.getchannel('A')); return r
def muerte(im, n, chispa):
    """Se marchita: destello, oscurece y se deshace en pixeles que caen."""
    out = []; w, h = im.size
    for f in range(n):
        t = f / (n - 1); b = tinte(im, BLANCO if f == 0 else BORDE, .75 if f == 0 else .25 + .45 * t); px = b.load()
        s = Image.new('RGBA', im.size, (0, 0, 0, 0)); q = s.load()
        for y in range(h):
            for x in range(w):
                if px[x, y][3] and ((x // 2) * 7 + (y // 2) * 13 + (x // 2) * (y // 2)) % 17 / 17 >= t * 1.05:
                    y2 = y + int(t * t * 10 * (((x // 2) * 5) % 4))
                    if y2 < h: q[x, y2] = px[x, y]
        if f:
            d = ImageDraw.Draw(s)
            for i in range(7):
                a = i * .9 + f; d.point((w / 2 + math.cos(a) * w * .42 * t, h / 2 + math.sin(a) * h * .38 * t - 4 * t), fill=chispa)
        out.append(s)
    return out
def guardar(obj, anim, frames, escala=1):
    if SOLO and obj not in SOLO and obj + '_' + anim not in SOLO: return
    base = os.path.join(RAIZ, 'assets', 'sprites')  # la carpeta del objeto puede estar en Enemigos/, Jefes/, Ambiente/...
    c = next((d for d, _, _ in os.walk(base) if os.path.basename(d) == obj), os.path.join(base, obj)); os.makedirs(c, exist_ok=True)
    for i, im in enumerate(frames):
        if escala != 1: im = im.resize((im.width * escala, im.height * escala), Image.NEAREST)
        im.save(os.path.join(c, f'{obj}_{anim}_{i:02d}.png'))

# ---------------------------------------------------------------- enemigos (64x64, escala 2.5 en GDevelop)
def semillero(ap, brillo=0, fase=0):
    im, d = lienzo(64, 64)
    for s in (-1, 1):
        liana(d, 32 + s * 7, 44, 90 + s * -28, 18, fase + s, TEAL, 2); petalo(d, 32 + s * 8, 46, 90 - s * 62, 17, 8, TEAL, VERDE)
    n = 8 * ap
    if ap > 0:
        elipse(d, 32, 30, 11, 14, MORA); elipse(d, 32, 30, 7 + brillo, 9 + brillo, VERDE); elipse(d, 32, 30, 4, 5 + brillo, VERDEC if not brillo else BLANCO)
    for s in (-1, 1):
        cx = 32 + s * (6 + n)
        d.pieslice((cx - 13, 12 - ap * 2, cx + 13, 48 + ap), 90 if s < 0 else 270, 270 if s < 0 else 450, fill=MARRON) if ap else d.pieslice((19, 11, 45, 49), 90 if s < 0 else 270, 270 if s < 0 else 450, fill=MARRON)
        for f in range(5):
            y = 17 + f * 7; w = [6, 9, 10, 9, 6][f]
            for k in range(2):
                x = (32 if not ap else cx) + s * (3 + k * w * .55)
                d.polygon([(x - 3, y - 2), (x + 3, y - 2), (x, y + 4)], fill=AMBAR if (f + k) % 2 else (190, 116, 46, 255)); d.point((x - 1, y - 1), fill=AMBARC)
    if not ap: d.line((32, 13, 32, 47), fill=BORDE)
    return contorno(im)
def hongo(aplasta=0, brillo=0, humo=0, fase=0):
    im, d = lienzo(64, 64); y = 26 + aplasta
    for s in (-1, 0, 1): liana(d, 32 + s * 6, 50, 90 - s * 25, 10, fase + s, TEAL)
    d.polygon([(25, y + 6), (39, y + 6), (43, 52), (21, 52)], fill=GRIS); d.polygon([(25, y + 6), (31, y + 6), (29, 52), (21, 52)], fill=(104, 126, 178, 255))
    d.rectangle((26, 42, 28, 44), fill=BORDE); d.rectangle((36, 42, 38, 44), fill=BORDE); d.point((26, 42), fill=CIANC); d.point((36, 42), fill=CIANC)
    d.pieslice((9 - aplasta // 2, y - 15, 55 + aplasta // 2, y + 21), 180, 360, fill=MORA); d.pieslice((12, y - 13, 48, y + 16), 180, 330, fill=(158, 52, 168, 255))
    d.rectangle((9 - aplasta // 2, y + 3, 55 + aplasta // 2, y + 6), fill=NAVY)
    for x, yy, r in ((17, y - 3, 2), (46, y - 4, 3), (24, y - 9, 1), (40, y - 1, 1)): elipse(d, x, yy, r, r, VERDEC if brillo else VERDE)
    elipse(d, 32, y - 13, 9, 4, NAVY); elipse(d, 32, y - 13, 6, 2, VERDEC if brillo else BORDE)
    if humo:
        for i in range(5): elipse(d, 32 + (i - 2) * 4, y - 17 - humo * (3 - abs(i - 2)), 2, 2, VERDE if i % 2 else VERDEC)
    return contorno(im)
def polilla(ala, brillo=0):
    im, d = lienzo(64, 64)
    for s in (-1, 1):
        for a, l, w, c in ((-28 - ala, 19, 13, TEAL), (32 + ala * .6, 14, 10, MORA)):
            ang = a if s > 0 else 180 - a
            petalo(d, 32, 31, ang, l + 2, w, c, CIANC if brillo else VERDE)
            r = math.radians(ang); elipse(d, 32 + math.cos(r) * l * .68, 31 + math.sin(r) * l * .68, 2, 2, BLANCO if brillo else VERDEC)
        d.line((32 + s, 26, 32 + s * 5, 20), fill=GRIS)
    bola(d, 32, 33, 3, 8, NAVY, GRIS, CIANC); elipse(d, 32, 27, 3, 3, GRIS); d.point((31, 28), fill=ROSA); d.point((33, 28), fill=ROSA)
    return contorno(im)
def enredadera(fase=0, brillo=0):
    im, d = lienzo(64, 320)
    pts = [(32 + math.sin(y * .05 + fase) * 5 * min(1, (300 - y) / 60), y) for y in range(0, 300, 2)]
    for r, c in ((9, NAVY), (6, AZUL), (3, TEAL)):
        for x, y in pts: elipse(d, x - (9 - r) * .3, y, r, 2, c)
    for i, (x, y) in enumerate(pts[6::11]):
        s = 1 if i % 2 else -1
        d.polygon([(x + s * 7, y - 4), (x + s * 7, y + 5), (x + s * 17, y + 9)], fill=GRIS); petalo(d, x - s * 7, y, 90 + s * 50, 13, 7, TEAL, VERDE)
        elipse(d, x, y + 6, 2, 2, VERDEC if brillo else VERDE)
    d.polygon([(22, 288), (42, 288), (37, 304), (32, 317), (27, 304)], fill=ROSA); d.polygon([(27, 290), (37, 290), (32, 311)], fill=BLANCO if brillo else ROSAC)
    return contorno(im)
def zafiro_luz(k):
    out = []
    for i in range(2):
        im = Image.open(os.path.join(RAIZ, 'assets', 'sprites', 'Enemigos/Constelacion1/BosqueNoche/Hexaptero_Zafiro', f'Hexaptero_Zafiro_Idle_{i}.png')).convert('RGBA'); px = im.load()
        for y in range(64):
            for x in range(64):
                r, g, b, a = px[x, y]
                if a and b > 170 and b > r + 50: q = k - .25 * i; px[x, y] = (int(r + (190 - r) * q), int(g + (255 - g) * q), 255, a)
        out.append(im)
    return out

# ---------------------------------------------------------------- jefes (se dibujan a 1/3 y se amplian sin suavizado)
def flora(fase2=0, ataque=0, t=0, invoca=0):
    im, d = lienzo(84, 88); cx, cy = 42, 38; r = 1.5 * math.sin(t * math.tau)
    for i in range(7): liana(d, cx + (i - 3) * 4, cy + 20, 90 - (i - 3) * 9, 24 - abs(i - 3) * 3, t * 6.28 + i, TEAL if i % 2 else NAVY, 2)
    ab = 4 if fase2 else 0
    for i in range(10): petalo(d, cx, cy, i * 36 + 18, 34 + ab + r + ataque * 2, 17, MORA, (170, 60, 180, 255))
    for i in range(10): petalo(d, cx, cy, i * 36, 28 + ab - r + ataque * 2, 15, ROSA, ROSAC)
    if not fase2:
        for i in range(6): petalo(d, cx, cy, i * 60 + 30, 17 + ataque * 3, 13, (176, 40, 128, 255), ROSA)
        elipse(d, cx, cy, 7 + ataque, 7 + ataque, NAVY); elipse(d, cx, cy, 4 + ataque, 5 + ataque, AMBARC if ataque or invoca else AMBAR)
        d.line((cx - 5, cy, cx + 5, cy), fill=BORDE if not ataque else AMBARC)
    else:
        elipse(d, cx, cy, 16, 16, NAVY); elipse(d, cx, cy, 13 + r * .6, 13 + r * .6, TEAL); elipse(d, cx, cy, 10, 10, VERDE); elipse(d, cx, cy, 6 + ataque * 2, 7 + ataque * 2, VERDEC); elipse(d, cx, cy + 1, 2, 5, BORDE)
        for i in range(8): a = i * .785 + t; d.point((cx + math.cos(a) * 15, cy + math.sin(a) * 15), fill=AMBARC)
    if invoca:
        for i in range(6): a = i * 1.047 + t * 3; elipse(d, cx + math.cos(a) * 36, cy + math.sin(a) * 33, 2, 2, VERDEC)
    return contorno(im)
def arbol(fase=1, abierto=0, ataque=0, t=0, invoca=0):
    im, d = lienzo(100, 100); s = math.sin(t * math.tau); osc = (18, 14, 32, 255) if fase == 3 else NAVY; med = (46, 26, 70, 255) if fase == 3 else AZUL
    hoja, hojac = {1: (TEAL, CIAN), 2: ((96, 30, 110, 255), (178, 60, 170, 255)), 3: ((40, 18, 60, 255), (110, 40, 150, 255))}[fase]
    for i in range(9): liana(d, 50 + (i - 4) * 6, 80, 90 - (i - 4) * 10, 18 - abs(i - 4), t * 6.28 + i, osc if i % 2 else med, 2)
    d.polygon([(32, 18), (68, 18), (66, 60), (76, 84), (24, 84), (34, 60)], fill=osc); d.polygon([(36, 20), (56, 20), (54, 60), (58, 82), (32, 82), (38, 60)], fill=med)
    for x in (40, 46, 60, 65): d.line((x, 40, x + (x - 50) * .15, 80), fill=osc)
    for k in (-1, 1):
        d.line([(50 + k * 18, 44), (50 + k * 32, 38 - ataque * 4 + s), (50 + k * 44, 48 - ataque * 9 + s)], fill=osc, width=6); d.line([(50 + k * 18, 43), (50 + k * 32, 37 - ataque * 4 + s)], fill=med, width=2)
        for g in (-1, 0, 1): d.line((50 + k * 44, 48 - ataque * 9 + s, 50 + k * 48, 54 + g * 4 - ataque * 9), fill=osc, width=2)
    for x, y, r in ((20, 26, 14), (80, 26, 14), (34, 16, 15), (66, 16, 15), (50, 14, 15)): elipse(d, x, y + s, r, r * .8, hoja)
    for x, y, r in ((17, 22, 8), (31, 11, 9), (49, 8, 9), (66, 11, 8), (80, 21, 8)): elipse(d, x, y + s, r, r * .6, hojac)
    ojo = CIANC if fase == 1 else ((255, 90, 90, 255) if fase == 2 else (230, 130, 255, 255))
    for k in (-1, 1): d.polygon([(50 + k * 5, 43), (50 + k * 14, 39), (50 + k * 13, 45)], fill=ojo)
    if abierto:
        n = (VERDE, VERDEC) if fase == 1 else ((228, 50, 96, 255), (255, 190, 160, 255)) if fase == 2 else ((150, 60, 240, 255), (240, 200, 255, 255))
        elipse(d, 50, 62, 12, 13, BORDE); elipse(d, 50, 62, 9 + s, 10 + s, n[0]); elipse(d, 50, 62, 5 + ataque * 2, 6 + ataque * 2, n[1])
    else:
        elipse(d, 50, 62, 11, 12, BORDE); elipse(d, 50, 62, 4, 5, TEAL if fase < 3 else (90, 40, 140, 255))
        for i in range(5): d.line((40 + i * 5, 50, 42 + i * 4, 75), fill=med, width=2)
    if fase == 3:
        for i in range(9): a = math.pi + i * math.pi / 8; d.line((50 + math.cos(a) * 33, 20 + math.sin(a) * 14, 50 + math.cos(a) * 42, 20 + math.sin(a) * 19), fill=(200, 110, 255, 255))
    if invoca:
        for i in range(7): elipse(d, 14 + i * 12, 90 - abs(i - 3) * 2 + s * 2, 2, 2, hojac)
    return contorno(im)
def rama():
    im, d = lienzo(40, 40)
    for i in range(5):
        x = 6 + i * 7; d.line([(x, 4), (x + 3 - i, 20), (x - 3 + i, 36)], fill=NAVY, width=5); d.line([(x - 1, 5), (x + 2 - i, 20)], fill=GRIS, width=1)
    for x, y in ((8, 12), (28, 9), (18, 24), (32, 28)): petalo(d, x, y, 40 + x * 3, 9, 6, TEAL, CIAN)
    return contorno(im)

# ---------------------------------------------------------------- proyectiles
def disco(tam, r, colores, puntos=0, t=0):
    im, d = lienzo(tam, tam); c = tam / 2 - .5
    for k, col in colores: elipse(d, c, c, r * k, r * k, col)
    for i in range(puntos): a = i * math.tau / puntos + t; elipse(d, c + math.cos(a) * r * .95, c + math.sin(a) * r * .95, 1, 1, colores[-1][1])
    return im
def con_alfa(c, a): return c[:3] + (a,)
def zona(tam, r, c, cl, t, a):
    im, d = lienzo(tam, tam); m = tam / 2 - .5
    elipse(d, m, m, r, r, con_alfa(cl, 230)); elipse(d, m, m, r - 3, r - 3, con_alfa(c, a))
    for i in range(6):
        k = i * 1.047 + t; elipse(d, m + math.cos(k) * r * .55, m + math.sin(k) * r * .55, 3, 3, con_alfa(cl, min(255, a + 60)))
    return im
def petalo_grande(t):
    im, d = lienzo(48, 48); petalo(d, 8 - t, 23.5, 0, 34, 16, ROSA, ROSAC); petalo(d, 12, 23.5, 0, 22, 8, ROSAC, BLANCO); return contorno(im)

FURIA = (255, 78, 70, 255); FURIAC = (255, 214, 150, 255); VIOLETA, VIOLETAC = (150, 92, 255, 255), (226, 200, 255, 255)
ALAS = {1: (AZUL, CIAN, CIANC), 2: ((64, 44, 128, 255), VIOLETA, VIOLETAC), 3: ((112, 28, 66, 255), FURIA, FURIAC)}
def ala(d, x, y, ang, largo, ancho, base, luz, claro, brillo):
    """Ala alargada: membrana oscura, nervio y borde bioluminiscente segun brillo (0..1)."""
    petalo(d, x, y, ang, largo, ancho, base)
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)
    petalo(d, x + ux * largo * .22, y + uy * largo * .22, ang, largo * (.55 + .22 * brillo), ancho * .55, luz)
    if brillo > .4: petalo(d, x + ux * largo * .4, y + uy * largo * .4, ang, largo * .42 * brillo, ancho * .28, claro)
def vengativo(fase=1, giro=(0, 0, 0), brillo=(.4, .4, .4), ojos=1, estirado=0):
    """Hexaptero Vengativo mirando abajo. giro y brillo por par de alas: (delanteras, centrales, traseras)."""
    im, d = lienzo(110, 92); base, luz, claro = ALAS[fase]; cx = 55
    pares = ((60, 4, 50 - estirado * 6, 15), (50, -14, 53 - estirado * 14, 16), (39, -34 - estirado * 16, 42, 14))
    for i in (2, 1, 0):
        y, ang, largo, ancho = pares[i]; an = ang + giro[i]
        ala(d, cx + 6, y, an, largo, ancho, base, luz, claro, brillo[i]); ala(d, cx - 6, y, 180 - an, largo, ancho, base, luz, claro, brillo[i])
    for i in range(7):                                                      # cola segmentada
        y = 12 + i * 4; r = 2 + i * .45; elipse(d, cx, y, r, 2, NAVY if i % 2 else AZUL)
        if i in (1, 3, 5): d.point((cx, y), fill=luz)
    bola(d, cx, 45, 9, 11, NAVY, AZUL, GRIS); bola(d, cx, 61, 11, 11, NAVY, AZUL, GRIS)   # torax robusto
    for s in (-1, 1): d.polygon([(cx + s * 9, 53), (cx + s * 17, 48), (cx + s * 11, 61)], fill=NAVY)
    elipse(d, cx, 46, 3, 5, luz); elipse(d, cx, 46, 1, 3, claro); elipse(d, cx, 59, 3, 3, luz)
    bola(d, cx, 75, 10, 9, NAVY, AZUL, GRIS)                                # cabeza
    for s in (-1, 1):
        d.line([(cx + s * 5, 82), (cx + s * 9, 88), (cx + s * 5, 90)], fill=GRIS, width=2)
        elipse(d, cx + s * 6, 76, 3, 4, luz if ojos else NAVY)
        if ojos: elipse(d, cx + s * 6, 77, 1, 2, BLANCO)
    return contorno(im)
def estela(fase=1):
    """Silueta de luz que deja el jefe al acelerar."""
    im = vengativo(fase, (0, 0, -10), (.9, .9, 1), 1, 1); luz = ALAS[fase][1]
    r = Image.new('RGBA', im.size, luz); r.putalpha(im.getchannel('A').point(lambda v: 150 if v else 0)); return r
def niebla(fase):
    im = Image.new('RGBA', (160, 80), (0, 0, 0, 0)); px = im.load()
    for y in range(80):
        for x in range(160):
            v = sum(max(0, 1 - ((x - 80 - ox) / rx) ** 2 - ((y - 40 - oy) / ry) ** 2) for ox, oy, rx, ry in ((-30 + fase * 4, 5, 48, 26), (24 - fase * 3, -4, 54, 30), (0, 8, 72, 24)))
            n = int(min(1, v * .75) * 5) / 5
            if n: px[x, y] = (110, 214, 214, int(150 * n))
    return im
def espora(t, c, cl):
    im, d = lienzo(16, 16); r = 2.4 + .6 * math.sin(t * 1.57)
    elipse(d, 7.5, 7.5, r + 3, r + 3, con_alfa(c, 60)); elipse(d, 7.5, 7.5, r + 1, r + 1, con_alfa(c, 150)); elipse(d, 7.5, 7.5, r - .6, r - .6, cl); return im
def generar_eclipse():
    V = 'Hexaptero_Vengativo'; seno = lambda i, n, a: a * math.sin(i * 6.2832 / n)
    for f, suf in ((1, ''), (2, '_F2'), (3, '_F3')):
        b = .25 + .15 * f
        g = lambda n, fr: guardar(V, n + suf, fr, 3)
        g('Idle', [vengativo(f, (seno(i, 4, 6), seno(i + 1, 4, 10), seno(i + 2, 4, 6)), (b, b + .1, b)) for i in range(4)])
        g('Vuelo', [vengativo(f, (seno(i, 4, 8), seno(i, 4, 20), seno(i + 1, 4, 8)), (b, .9, b + .2), 1, .3) for i in range(4)])
        g('Aviso', [vengativo(f, (-26, -20 + 6 * i, -10), (.2 + .8 * i, .2, .2 + .8 * i)) for i in range(2)])
        g('Picado', [vengativo(f, (-30, -34, -10 + 5 * i), (.6, .5, 1), 1, 1) for i in range(2)])
        g('Ataque', [vengativo(f, (seno(i, 4, 24), seno(i, 4, 10), 0), (1, .5, b)) for i in range(4)])
        g('Invocacion', [vengativo(f, (-14, seno(i, 3, 8), 8), (b, .5 + .25 * i, .5 + .25 * i)) for i in range(3)])
        g('Vortice', [vengativo(f, (16, 0, -16 + 6 * i), (.8, 1, .8 + .2 * i), 1, .15) for i in range(2)])
        guardar('EstelaJefe', V + suf, [estela(f)], 3)
    guardar(V, 'Dead', muerte(vengativo(3, (6, 20, 10), (.3, .3, .3)), 9, FURIAC), 3)
    def pluma(k):
        im, d = lienzo(40, 40); petalo(d, 20, 6, 90, 28, 13, AZUL); petalo(d, 20, 9, 90, 24, 9, CIAN); petalo(d, 20, 14, 90, 17 + 2 * k, 5, BLANCO if k else CIANC); return contorno(im)
    guardar('ProyectilesEnemigos', 'PlumaLuz', [pluma(k) for k in range(2)])
    guardar('Amb_Espora', 'Espora', [espora(t, CIAN, CIANC) for t in range(4)]); guardar('Amb_Espora', 'Peligro', [espora(t, FURIA, AMBARC) for t in range(4)])
    guardar('Amb_Niebla', 'Niebla', [niebla(i) for i in range(3)], 3)
    ic = vengativo(1, (0, 0, 0), (1, 1, 1)); ic = ic.crop(ic.getbbox()); ic.thumbnail((33, 33), Image.NEAREST)
    c = Image.new('RGBA', (35, 35), (0, 0, 0, 0)); c.alpha_composite(ic, ((35 - ic.width) // 2, (35 - ic.height) // 2)); guardar('IconoBossMarcador', V, [c])
    dia = Image.open(os.path.join(RAIZ, 'assets', 'sprites', 'VistaPreviaNivel', 'VistaPreviaNivel_Bosque_01.png')).convert('RGBA')  # misma vista del bosque con la luz de noche
    r, v, a, op = dia.split(); guardar('VistaPreviaNivel', 'BosqueNoche', [Image.merge('RGBA', (r.point(lambda x: x * .38), v.point(lambda x: x * .48), a.point(lambda x: x * .74), op))])

def generar():
    S = 'Semillero_Blindado'
    guardar(S, 'Idle', [semillero(0, 0, f) for f in (0, 2)]); guardar(S, 'Abriendo', [semillero(a) for a in (0, .3, .65, 1)])
    guardar(S, 'Abierto', [semillero(1, 0, 0), semillero(1, 1, 2)]); guardar(S, 'Disparo', [semillero(1, 3), semillero(1, 2), semillero(1, 0)])
    guardar(S, 'Cerrando', [semillero(a) for a in (1, .6, .3, 0)]); guardar(S, 'Dead', muerte(semillero(1), 6, AMBARC))
    H = 'Hongo_Mortero'
    guardar(H, 'Idle', [hongo(0, 0, 0, 0), hongo(1, 0, 0, 2)]); guardar(H, 'Aviso', [hongo(3, 0), hongo(4, 1)])
    guardar(H, 'Lanzar', [hongo(5, 1), hongo(-2, 1, 1), hongo(-1, 1, 3), hongo(0, 0, 4)]); guardar(H, 'Dead', muerte(hongo(), 6, VERDEC))
    E = 'Enredadera_Acechante'
    guardar(E, 'Idle', [enredadera(f * 1.57) for f in range(4)]); guardar(E, 'Aviso', [enredadera(0, 0), enredadera(0, 1)])
    guardar(E, 'Ataque', [enredadera(f * 1.57, f % 2) for f in range(4)]); guardar(E, 'Dead', muerte(enredadera(), 6, ROSAC))
    P = 'Polilla_Espora'
    guardar(P, 'Idle', [polilla(a) for a in (0, 14, 28, 14)]); guardar(P, 'Aviso', [polilla(30, 0), polilla(34, 1)])
    guardar(P, 'Ataque', [polilla(-22, 1), polilla(-14, 1)]); guardar(P, 'Dead', muerte(polilla(10), 5, VERDEC))
    Z = 'Hexaptero_Zafiro'
    guardar(Z, 'Aviso', zafiro_luz(.55)); guardar(Z, 'Picado', zafiro_luz(1))
    F = 'Flora'
    for suf, k in (('', 0), ('_F2', 1)):
        guardar(F, 'Idle' + suf, [flora(k, 0, i / 4) for i in range(4)], 3); guardar(F, 'Ataque' + suf, [flora(k, 1, 0), flora(k, 2, .25)], 3); guardar(F, 'Invocacion' + suf, [flora(k, 0, i / 3, 1) for i in range(3)], 3)
    guardar(F, 'Dead', muerte(flora(1, 0, 0), 9, ROSAC), 3)
    A = 'ArbolGuardian'
    for suf, f, ab in (('', 1, 0), ('_F2', 2, 1), ('_F3', 3, 0), ('_F3_Abierto', 3, 1)):
        guardar(A, 'Idle' + suf, [arbol(f, ab, 0, i / 4) for i in range(4)], 3); guardar(A, 'Ataque' + suf, [arbol(f, ab, 1, 0), arbol(f, ab, 2, .25)], 3); guardar(A, 'Invocacion' + suf, [arbol(f, ab, 0, i / 3, 1) for i in range(3)], 3)
    guardar(A, 'Dead', muerte(arbol(3, 1), 10, (240, 200, 255, 255)), 3)
    guardar('PiezaBoss', 'RamaGuardian', [rama()], 3)
    guardar('IconoBossMarcador', 'Flora', [flora().resize((35, 37), Image.NEAREST).crop((0, 0, 35, 35))]); guardar('IconoBossMarcador', 'ArbolGuardian', [arbol().resize((35, 35), Image.NEAREST)])
    Q = 'ProyectilesEnemigos'
    guardar(Q, 'Espora', [contorno(disco(32, 7 + i, [(1, TEAL), (.75, VERDE), (.4, VERDEC)], 6, i)) for i in range(2)])
    guardar(Q, 'EsporaMortero', [contorno(disco(48, 14 + i, [(1, MORA), (.8, (158, 52, 168, 255)), (.45, VERDEC if i else VERDE)], 8, i * .4)) for i in range(2)])
    guardar(Q, 'EsporaFlotante', [zona(64, 26 + i, TEAL, VERDEC, i * .5, 110) for i in range(3)])
    guardar(Q, 'SemillaSuspendida', [contorno(disco(32, 9 + i, [(1, MARRON), (.75, AMBAR), (.35 + .2 * i, AMBARC)])) for i in range(2)])
    guardar(Q, 'SemillaLuminosa', [contorno(disco(32, 8, [(1, AMBAR), (.7, AMBARC), (.4 + .15 * i, BLANCO)])) for i in range(2)])
    guardar(Q, 'PetaloGrande', [petalo_grande(t) for t in (0, 2)])
    guardar(Q, 'EnergiaMarca', [zona(64, 28, (150, 60, 240, 255), (240, 200, 255, 255), 0, a) for a in (40, 90)])
    guardar(Q, 'EnergiaZona', [zona(64, 29, (150, 60, 240, 255), (240, 200, 255, 255), i * .4, 170) for i in range(3)])
generar()
generar_eclipse()
