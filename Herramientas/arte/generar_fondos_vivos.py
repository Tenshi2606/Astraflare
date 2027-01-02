"""Separa por capas los fondos de Mejoras y Opciones y anima al Brote Guardian.
Lee el arte original (no lo modifica) y escribe PNG nuevos. Uso: python3 Herramientas/arte/generar_fondos_vivos.py
Imprime en JSON las capas (centro y tamano en pantalla) para ConfigGame.UI.FondosVivos.Estados."""
import json, math, os, random
from PIL import Image

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sprites')
VIVO = os.path.join(RAIZ, 'Interfaz/FondoVivo')
BROTE = os.path.join(RAIZ, 'Jefes/Constelacion1/Bosque/BroteGuardian')
PORTAL = os.path.join(RAIZ, 'Jefes/Comunes/PortalInvocacion')
capas = {'Mejoras': {}, 'Opciones': {}}
anims = {}


def guardar(carpeta, nombre, im):
    os.makedirs(carpeta, exist_ok=True)
    im.save(os.path.join(carpeta, nombre + '.png'))


def capa(estado, nombre, caja, frames, escala):
    """frames: {animacion: [imagenes del tamano de caja]}"""
    x0, y0, x1, y1 = caja
    capas[estado][nombre] = {'X': round((x0 + x1) / 2 * escala[0], 1), 'Y': round((y0 + y1) / 2 * escala[1], 1),
                             'Ancho': round((x1 - x0) * escala[0], 1), 'Alto': round((y1 - y0) * escala[1], 1)}
    for anim, ims in frames.items():
        vistos, lista = [], []
        for im in ims:
            datos = im.tobytes()
            if datos not in vistos:
                vistos.append(datos)
                guardar(VIVO, f'{anim}_{len(vistos) - 1}', im)
            lista.append(f'{anim}_{vistos.index(datos)}')
        anims[anim] = lista


def mezcla(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


# La tienda (Habilidades) se monta con generar_tienda.py

def cerca(c, d, tol):
    return max(abs(c[i] - d[i]) for i in range(3)) <= tol


def tinte(im, regla):
    out = im.copy()
    p = out.load()
    for y in range(out.height):
        for x in range(out.width):
            if p[x, y][3]:
                n = regla(x, y, p[x, y][:3])
                if n is None:
                    p[x, y] = (0, 0, 0, 0)
                elif n:
                    p[x, y] = tuple(n) + (255,)
    return out


# ---------- Mejoras ----------
ESC_M = (736 / 120, 1312 / 212)
mej = Image.open(os.path.join(RAIZ, '../../Herramientas/arte/fuentes/fondos/Fondo_Mejoras_original.png')).convert('RGB')
M = mej.load()
W, H = mej.size
NOCHE = (4, 11, 32)
# Base: la misma noche con una neblina muy tenue en 5 tonos tramados
base = Image.new('RGB', (W, H), NOCHE)
Bm = base.load()
manchas = [(20, 40, 46, (34, 26, 84)), (104, 96, 50, (12, 52, 84)), (30, 150, 48, (14, 44, 80)), (98, 188, 44, (44, 24, 78))]
trama = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
for y in range(H):
    for x in range(W):
        c = NOCHE
        for mx, my, r, col in manchas:
            f = max(0, 1 - math.hypot(x - mx, y - my) / r) ** 1.3 * 0.75
            f = math.floor(f * 6 + trama[y % 4][x % 4] / 16) / 6
            c = mezcla(c, col, min(1, f))
        Bm[x, y] = c
guardar(VIVO, 'Mejoras_Base', base)
# Estrellas originales: cada grupo de pixeles grises va a una capa de profundidad
grises = {(x, y) for x in range(W) for y in range(H) if M[x, y] not in (NOCHE, (255, 255, 255))}
grupos = []
libres = set(grises)
while libres:
    pila, g = [min(libres)], []
    while pila:
        q = pila.pop()
        if q in libres:
            libres.remove(q)
            g.append(q)
            pila += [(q[0] + dx, q[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
    grupos.append(g)
random.Random(7).shuffle(grupos)
n = len(grupos)
lejos, cercanas, brillo = grupos[:int(n * .58)], grupos[int(n * .58):int(n * .88)], grupos[int(n * .88):]
def pintar(gs, color):
    im = Image.new('RGBA', (W, H))
    for g in gs:
        for q in g:
            im.putpixel(q, color + (255,))
    return im
capa('Mejoras', 'EstrellasLejos', (0, 0, W, H), {'EstrellasLejos': [pintar(lejos, (92, 96, 110))]}, ESC_M)
capa('Mejoras', 'EstrellasCerca', (0, 0, W, H), {'EstrellasCerca': [pintar(cercanas, (150, 162, 190))]}, ESC_M)
for i, nombre in enumerate(('BrillosA', 'BrillosB')):
    im = Image.new('RGBA', (W, H))
    for g in brillo[i::2]:
        x, y = g[0]
        for dx, dy, a in ((0, 0, 255), (1, 0, 130), (-1, 0, 130), (0, 1, 130), (0, -1, 130), (2, 0, 50), (-2, 0, 50), (0, 2, 50), (0, -2, 50)):
            if 0 <= x + dx < W and 0 <= y + dy < H:
                im.putpixel((x + dx, y + dy), ((255, 255, 255) if a == 255 else (150, 215, 255)) + (a,))
    capa('Mejoras', nombre, (0, 0, W, H), {nombre: [im]}, ESC_M)
# Constelacion: mismas lineas; un destello recorre el dibujo en circulo
caja = (0, 6, W, 146)
lineas = [(x, y) for x in range(W) for y in range(caja[1], caja[3]) if M[x, y] == (255, 255, 255)]
cx, cy = 59.5, 75
fr = []
for k in range(16):
    im = Image.new('RGBA', (W, caja[3] - caja[1]))
    for x, y in lineas:
        a = math.atan2(y - cy, x - cx) / (2 * math.pi)
        d = (k / 16 - a) % 0.5  # dos destellos opuestos
        t = max(0, 1 - d / 0.16)
        im.putpixel((x, y - caja[1]), mezcla((168, 190, 232), (255, 255, 255), t) + (255,))
    fr.append(im)
capa('Mejoras', 'Constelacion', caja, {'Constelacion': fr}, ESC_M)
# Estrella fugaz: vacia en reposo
vacia = Image.new('RGBA', (52, 30))
fr = []
for k in range(9):
    im = vacia.copy()
    for s in range(18):
        t = k * 6 - s
        x, y = 50 - t, round(2 + t * 0.52)
        if 0 <= x < 52 and 0 <= y < 30 and t >= 0:
            im.putpixel((x, y), ((255, 255, 255) if s < 3 else (150, 205, 255)) + (max(0, 255 - s * 14),))
    fr.append(im)
for nombre, caja in {'FugazA': (62, 6, 114, 36), 'FugazB': (30, 150, 82, 180)}.items():
    capa('Mejoras', nombre, caja, {'Fugaz': [vacia], 'Fugaz_Gesto': fr + [vacia]}, ESC_M)

# ---------- Opciones: flores que brillan, motas que suben, reflejo en la ventana y hojas ----------
ESC_O = (736 / 120, 1312 / 212)
opc = Image.open(os.path.join(RAIZ, 'Interfaz/Fondo', 'Fondo_Opciones_01.png')).convert('RGB')
O_ = opc.load()
OW, OH = opc.size
flores = []
libres = {(x, y) for x in range(OW) for y in range(140, OH) if O_[x, y][1] > 185 and O_[x, y][2] > 175 and O_[x, y][0] < 150}
while libres:
    pila, g = [min(libres)], []
    while pila:
        q = pila.pop()
        if q in libres:
            libres.remove(q)
            g.append(q)
            pila += [(q[0] + dx, q[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
    flores.append((sum(x for x, _ in g) / len(g), sum(y for _, y in g) / len(g), g))
flores.sort()
random.Random(11).shuffle(flores)
def sumar(p, x, y, color, a):
    if 0 <= x < OW and 0 <= y < OH and a > p[x, y][3]:
        p[x, y] = color + (a,)
for i, nombre in enumerate(('FloresA', 'FloresB', 'FloresC')):
    im = Image.new('RGBA', (OW, OH))
    p = im.load()
    for cx, cy, g in flores[i::3]:
        for dx in range(-5, 6):
            for dy in range(-5, 6):
                d = math.hypot(dx, dy)
                if d <= 5:
                    sumar(p, round(cx) + dx, round(cy) + dy, (90, 255, 235), int(95 * (1 - d / 5.5) ** 1.3))
        for x, y in g:
            p[x, y] = (205, 255, 248, 210)
    capa('Opciones', nombre, (0, 0, OW, OH), {nombre: [im]}, ESC_O)
N = 48
ALTO = (100, OH)
def motas(seed):
    rnd = random.Random(seed)
    origen = rnd.sample(flores, 11)
    datos = [(cx, cy, rnd.random(), rnd.uniform(26, 52), rnd.uniform(1.2, 3.2), rnd.random() * 6.28) for cx, cy, _ in origen]
    fr = []
    for k in range(N):
        im = Image.new('RGBA', (OW, ALTO[1] - ALTO[0]))
        p = im.load()
        for cx, cy, fase, subida, vaiven, f2 in datos:
            t = (k / N + fase) % 1
            x = round(cx + vaiven * math.sin(t * 6.28 + f2))
            y = round(cy - 2 - t * subida) - ALTO[0]
            a = int(235 * min(1, t * 5) * (1 - t) ** 0.7)
            for dx, dy, m in ((0, 0, 1), (1, 0, .3), (-1, 0, .3), (0, 1, .3), (0, -1, .3)):
                if 0 <= x + dx < im.width and 0 <= y + dy < im.height and a * m > p[x + dx, y + dy][3]:
                    p[x + dx, y + dy] = (190, 255, 240, int(a * m))
        fr.append(im)
    return fr
for nombre, seed in (('MotasA', 3), ('MotasB', 5)):
    capa('Opciones', nombre, (0, ALTO[0], OW, ALTO[1]), {nombre: motas(seed)}, ESC_O)
# Reflejo que cruza los cristales de vez en cuando
caja = (24, 57, 80, 115)
crist = [(26, 59, 50, 83), (54, 59, 78, 83), (26, 88, 50, 113), (54, 88, 78, 113)]
def reflejo(k):
    im = Image.new('RGBA', (caja[2] - caja[0], caja[3] - caja[1]))
    for x0, y0, x1, y1 in crist:
        for x in range(x0, x1):
            for y in range(y0, y1):
                d = (x - 24) + (y - 57) * 0.7 - k
                if 0 <= d < 7 and O_[x, y][2] > O_[x, y][0] + 8:
                    im.putpixel((x - caja[0], y - caja[1]), (215, 245, 250, 85 if 2 <= d < 5 else 40))
    return im
vacio = Image.new('RGBA', (caja[2] - caja[0], caja[3] - caja[1]))
capa('Opciones', 'Reflejo', caja, {'Reflejo': [vacio], 'Reflejo_Gesto': [reflejo(k) for k in range(0, 100, 7)] + [vacio]}, ESC_O)
# Unas pocas hojas que caen del arbol
caja = (30, 30, 120, 170)
def hojas():
    rnd = random.Random(9)
    datos = [(rnd.uniform(62, 105), rnd.uniform(34, 70), i / 4, rnd.uniform(70, 95), rnd.random() * 6.28) for i in range(4)]
    fr = []
    for k in range(96):
        im = Image.new('RGBA', (caja[2] - caja[0], caja[3] - caja[1]))
        for x0, y0, fase, largo, f2 in datos:
            t = (k / 96 + fase) % 1
            x = round(x0 - t * 24 + 5 * math.sin(t * 18.85 + f2)) - caja[0]
            y = round(y0 + t * largo) - caja[1]
            a = int(230 * min(1, t * 8) * min(1, (1 - t) * 3))
            forma = ((0, 0), (1, 0), (1, 1)) if math.sin(t * 37.7 + f2) > 0 else ((0, 1), (1, 1), (1, 0))
            for i, (dx, dy) in enumerate(forma):
                if 0 <= x + dx < im.width and 0 <= y + dy < im.height:
                    im.putpixel((x + dx, y + dy), ((150, 235, 225) if i else (95, 190, 190)) + (a,))
        fr.append(im)
    return fr
capa('Opciones', 'Hojas', caja, {'Hojas': hojas()}, ESC_O)

# ---------- Anillo de los niveles bloqueados ----------
im = Image.new('RGBA', (48, 48))
for i in range(12):
    for j in range(3):
        a = (i + j * 0.22) / 12 * 6.283
        im.putpixel((round(23.5 + 21 * math.cos(a)), round(23.5 + 21 * math.sin(a))), (175, 190, 255, 230 - j * 60))
guardar(os.path.join(RAIZ, 'Escenarios/Universos'), 'Deco_Anillo', im)

# ---------- Brote Guardian ----------
a = Image.open(os.path.join(RAIZ, '../../Herramientas/arte/fuentes/brote/BroteGuardian_Reposo_01.png')).convert('RGBA')
b = Image.open(os.path.join(RAIZ, '../../Herramientas/arte/fuentes/brote/BroteGuardian_Reposo_02.png')).convert('RGBA')
A = a.load()
runas = [(x, y) for y in range(80, 185) for x in range(40, 150) if A[x, y][1] > 220 and A[x, y][0] < 190 and A[x, y][2] < 60 and A[x, y][3] > 200]
ojo = {}
for y in range(110, 131):
    xs = [x for x in range(70, 122) if A[x, y][:3] == (0, 255, 255) and 72 <= x <= 119]
    if xs:
        ojo[y] = (min(xs), max(xs))
def brote(fase, cierre):
    im = a.copy()
    p = im.load()
    for x, y in runas:
        luz = 0.5 + 0.5 * math.cos((x / 110 - fase) * 2 * math.pi)
        p[x, y] = mezcla((30, 105, 45), (150, 255, 70), luz) + (255,)
    if cierre:
        corte = 111 + round(18 * cierre)
        for y, (x0, x1) in ojo.items():
            for x in range(x0, x1 + 1):
                if y < corte:
                    p[x, y] = (30, 40, 63, 255)
                elif y == corte:
                    p[x, y] = (0, 255, 255, 255)
    return im
N = 20
for k in range(N):
    guardar(BROTE, f'Idle_Vivo_{k:02d}', brote(k / N, 0))
for i, c in enumerate((0.45, 1, 0.45)):
    guardar(BROTE, f'Idle_Parpadeo_{i}', brote((N - 3 + i) / N, c))
for i, t in enumerate((0.35, 0.6, 0.85, 1.0)):
    guardar(BROTE, f'Invocar_{i}', Image.blend(a, b, t))

# ---------- Portal de invocacion: runas del Brote, luz hacia abajo ----------
PW, PH, CY = 72, 120, 20
VERDE_R, CIAN = (110, 255, 60), (0, 255, 255)
def portal(giro, k):
    im = Image.new('RGBA', (PW, PH))
    p = im.load()
    rx, ry = 31 * k, 11 * k
    for y in range(PH):
        for x in range(PW):
            dx, dy = x - PW / 2 + .5, y - CY + .5
            d = math.hypot(dx / max(rx, 1), dy / max(ry, 1))
            if dy > 0 and d > .95:  # haz: marca el carril por donde bajaran
                ancho = rx * (0.92 - 0.25 * dy / (PH - CY))
                largo = (PH - CY) * k
                if abs(dx) < ancho and dy < largo:
                    f = (1 - dy / largo) * (0.55 + 0.45 * (abs(dx) / ancho))
                    n = math.floor(f * 5 + trama[y % 4][x % 4] / 16) / 5
                    if n > 0:
                        p[x, y] = (20, 215, 205, int(105 * n))
            if d <= 1.02:
                if d > .86:
                    p[x, y] = CIAN + (255,)
                elif d > .62:
                    ang = (math.atan2(dy / ry, dx / rx) / (2 * math.pi) + giro) % 1
                    p[x, y] = (VERDE_R + (255,)) if int(ang * 24) % 3 == 0 else (12, 40, 58, 235)
                elif d > .54:
                    p[x, y] = (20, 170, 175, 255)
                else:
                    esp = (math.atan2(dy / ry, dx / rx) / (2 * math.pi) + d * 1.4 - giro * 3) % 1
                    p[x, y] = (24, 96, 110, 245) if esp < .3 else (6, 14, 30, 245)
    return im
for i, k in enumerate((.25, .5, .8, 1.08, 1)):
    guardar(PORTAL, f'Abrir_{i}', portal(i * .02, k))
for i in range(6):
    guardar(PORTAL, f'Portal_{i}', portal(i / 6 / 8, 1))
for i in range(4):
    im = Image.new('RGBA', (PW, PH))
    p = im.load()
    r = (6, 7, 8, 7)[i]
    for y in range(PH):
        for x in range(PW):
            d = math.hypot(x - PW / 2 + .5, y - CY + .5)
            if d < r * .45:
                p[x, y] = (235, 255, 240, 255)
            elif d < r * .75:
                p[x, y] = VERDE_R + (255,)
            elif d < r:
                p[x, y] = CIAN + (200,)
            elif d < r * 1.5 and (x + y) % 2:
                p[x, y] = CIAN + (90,)
    guardar(PORTAL, f'Semilla_{i}', im)

print(json.dumps({'capas': capas, 'anims': anims}, ensure_ascii=False))
