"""Separa por capas los fondos de Mejoras y Habilidades y anima al Brote Guardian.
Lee el arte original (no lo modifica) y escribe PNG nuevos. Uso: python3 Herramientas/generar_fondos_vivos.py
Imprime en JSON las capas (centro y tamano en pantalla) para ConfigGame.UI.FondosVivos.Estados."""
import json, math, os, random
from PIL import Image

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sprites')
VIVO = os.path.join(RAIZ, 'FondoVivo')
BROTE = os.path.join(RAIZ, 'BroteGuardian')
PORTAL = os.path.join(RAIZ, 'PortalBrote')
capas = {'Habilidades': {}, 'Mejoras': {}, 'Opciones': {}}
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


# ---------- Habilidades (Tienda) ----------
ESC_T = (720 / 200, 1280 / 440)
tienda = Image.open(os.path.join(RAIZ, 'Fondo', 'Tienda.png')).convert('RGB')
T = tienda.load()
base = tienda.copy()
B = base.load()


def cerca(c, d, tol):
    return max(abs(c[i] - d[i]) for i in range(3)) <= tol


def recortar(caja, es_fondo):
    """Recorta lo que no es fondo y conectado: devuelve RGBA y la mascara en coordenadas del arte."""
    x0, y0, x1, y1 = caja
    im = Image.new('RGBA', (x1 - x0, y1 - y0))
    mascara = set()
    for y in range(y0, y1):
        for x in range(x0, x1):
            if not es_fondo(x, y, T[x, y]):
                im.putpixel((x - x0, y - y0), T[x, y] + (255,))
                mascara.add((x, y))
    return im, mascara


def rellenar(mascara):
    """Tapa el hueco con el pixel de fondo mas cercano de la misma fila."""
    for x, y in mascara:
        for d in range(1, 200):
            lados = [x + s * d for s in (1, -1) if 0 <= x + s * d < 200 and (x + s * d, y) not in mascara]
            if lados:
                B[x, y] = T[lados[0], y]
                break


def fila(xref):
    return lambda x, y, c: cerca(c, T[xref, y], 6)


def exterior(caja, igual):
    """Fondo = pixeles parecidos al de referencia alcanzables desde el borde (conserva los oscuros de dentro)."""
    x0, y0, x1, y1 = caja
    vistos = set()
    pila = [(x, y) for x in range(x0, x1) for y in range(y0, y1) if x in (x0, x1 - 1) or y in (y0, y1 - 1)]
    while pila:
        x, y = pila.pop()
        if (x, y) in vistos or not (x0 <= x < x1 and y0 <= y < y1) or not igual(x, y, T[x, y]):
            continue
        vistos.add((x, y))
        pila += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return lambda x, y, c: (x, y) in vistos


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


# Cuchillo de cocina (el telefono tapa parte de la hoja: se continua)
caja = (18, 28, 114, 42)
im = Image.new('RGBA', (caja[2] - caja[0], caja[3] - caja[1]))
masc = set()
for y in range(32, 38):
    for x in range(20, 84):
        im.putpixel((x - 18, y - 28), (175, 171, 169, 255))
        masc.add((x, y))
for y in range(30, 40):
    for x in range(84, 112):
        im.putpixel((x - 18, y - 28), T[x, y] + (255,))
        masc.add((x, y))
brillos = [tinte(im, lambda x, y, c, k=k: (235, 235, 240) if x < 66 and abs(x - y - k) < 3 else 0) for k in range(-6, 72, 9)]
capa('Habilidades', 'Cuchillo', caja, {'Cuchillo': [im], 'Cuchillo_Toque': brillos}, ESC_T)
pared = masc

# Telefono
caja = (20, 13, 46, 58)
fondo_tel = lambda x, y, c: cerca(c, T[2, y], 8) or cerca(c, (175, 171, 169), 8) or x < 22 or x > 43 or y > 55 or y < 15
im, masc = recortar(caja, exterior(caja, fondo_tel))
VERDE = (95, 220, 55)
def pantalla(c2):
    return lambda x, y, c: c2 if c[1] > 180 and c[0] < 140 else 0
dib = tinte(im, pantalla((190, 255, 150)))
mensaje = dib.copy()
for y in range(26, 31):  # sobre de mensaje en la pantalla
    for x in range(30, 37):
        if x in (30, 36) or y in (26, 30) or abs(x - 33) == 3 - (y - 26) * 1:
            mensaje.putpixel((x - 20, y - 13), (30, 70, 40, 255))
capa('Habilidades', 'Telefono', caja, {'Telefono': [im], 'Telefono_Gesto': [dib, mensaje, dib, mensaje, mensaje, mensaje],
                                       'Telefono_Toque': [dib, mensaje, dib, mensaje, dib, mensaje, mensaje, mensaje]}, ESC_T)
rellenar(pared | masc)

# Cuchillo galaxia
caja = (5, 171, 88, 189)
GRANATE = T[100 - 2, 180]
im, masc = recortar(caja, exterior(caja, lambda x, y, c: cerca(c, T[90, y], 8)))
def galaxia(k):
    rnd = random.Random(k)
    return tinte(im, lambda x, y, c: rnd.choice([(255, 255, 255), (120, 220, 255), (255, 150, 240), (60, 50, 110)]) if c == (255, 255, 255) and x < 58 else 0)
g = [galaxia(k) for k in range(5)]
capa('Habilidades', 'CuchilloGalaxia', caja, {'CuchilloGalaxia': [im], 'CuchilloGalaxia_Gesto': g, 'CuchilloGalaxia_Toque': g + g[::-1]}, ESC_T)
rellenar(masc)

# Tele (con antenas) y escopeta detras
caja_tv = (20, 197, 75, 252)
def antena(x, y):
    return 199 <= y < 219 and cerca(T[x, y], (150, 146, 145), 14) and (
        (31 <= x <= 50 and abs(x - (31 + (y - 199) * 0.93)) < 4.2) or (51 <= x <= 73 and abs(x - (72.5 - (y - 202) * 1.25)) < 4.2 and y >= 202))
SOMBRERO = (82, 70, 68)
def es_tv(x, y):
    if antena(x, y):
        return True
    if not (219 <= y < 252 and 21 <= x < 72):
        return False
    return T[x, y] != T[4, y] and not (x < 32 and (cerca(T[x, y], T[8, y], 10) or cerca(T[x, y], (119, 94, 122), 10)) )
im = Image.new('RGBA', (55, 55))
masc_tv = set()
for y in range(197, 252):
    for x in range(20, 75):
        if es_tv(x, y):
            c = T[x, y]
            if 222 <= y < 234 and x >= 57 and cerca(c, SOMBRERO, 14):
                continue  # el ala del sombrero va por delante
            im.putpixel((x - 20, y - 197), c + (255,))
            masc_tv.add((x, y))
def en_pantalla(x, y):
    return 38 <= x + 20 <= 66 and 224 <= y + 197 <= 245
def ruido(k):
    rnd = random.Random(k)
    def r(x, y, c):
        if en_pantalla(x, y):
            v = rnd.choice([40, 90, 150, 210, 240])
            return (v, v, min(255, v + 12))
        return 0
    return r
def raya(k):
    return lambda x, y, c: mezcla(c, (255, 255, 255), 0.45) if en_pantalla(x, y) and (y - k) % 22 < 3 else 0
def cara(ojos):
    def r(x, y, c):
        if not en_pantalla(x, y):
            return 0
        px, py = x + 20 - 52, y + 197 - 234
        if (abs(abs(px) - 5) <= 1 and -5 <= py <= (0 if ojos else -5)) or (py == 4 and abs(px) <= 4) or (py == 3 and abs(px) == 5):
            return (20, 70, 90)
        return (67, 230, 230)
    return r
rayas = [tinte(im, raya(k)) for k in range(27, 49, 3)]
nieve = [tinte(im, ruido(k)) for k in range(5)]
capa('Habilidades', 'Tele', caja_tv, {'Tele': [im], 'Tele_Gesto': rayas + nieve[:2],
     'Tele_Toque': nieve + [tinte(im, cara(True))] * 7 + [tinte(im, cara(False))] * 2 + [tinte(im, cara(True))] * 5 + nieve[:3]}, ESC_T)

caja = (5, 194, 101, 215)
im = Image.new('RGBA', (96, 21))
masc = set()
fuera = exterior(caja, lambda x, y, c: cerca(c, T[3 + 99, y], 8))
for y in range(195, 214):
    fila_ok = [x for x in range(5, 101) if not antena(x, y) and not fuera(x, y, None)]
    for x in range(5, 101):
        if x in fila_ok:
            c = T[x, y]
        elif antena(x, y) and any(o < x for o in fila_ok) and any(o > x for o in fila_ok) and min(abs(o - x) for o in fila_ok) < 6:
            c = T[min(fila_ok, key=lambda o: abs(o - x)), y]
        else:
            continue
        im.putpixel((x - 5, y - 194), c + (255,))
        masc.add((x, y))
capa('Habilidades', 'Escopeta', caja, {'Escopeta': [im]}, ESC_T)
# Hueco de tele y escopeta: estante y pared se repiten por filas, pero sin invadir el sombrero
hueco_tv = {(x, y) for x in range(20, 73) for y in range(219, 252) if not (y >= 222 and x >= 57 and (x + y > 303 or T[x, y][2] < 72 and T[x, y][0] < 90 and not cerca(T[x, y], (71, 80, 80), 9) and not cerca(T[x, y], T[34, 240], 6)))}
for x, y in masc | masc_tv | hueco_tv:
    if y >= 222 and x >= 57 and cerca(T[x, y], SOMBRERO, 14):
        continue
    B[x, y] = T[100, y] if y < 216 else T[7, y] if y >= 227 else T[14, y]
for y in range(234, 252):  # canto derecho de la tele
    for x in range(57, 73):
        B[x, y] = T[75, y]

# Figuras de la estanteria: cada una tiembla o salta sola
for nombre, caja in {'Cofre': (132, 241, 148, 257), 'Arbol': (149, 241, 161, 257), 'Gato': (160, 237, 177, 256),
                     'Bloque': (177, 244, 188, 257), 'Caballero': (187, 242, 199, 257)}.items():
    im, masc = recortar(caja, exterior(caja, lambda x, y, c: cerca(c, T[130 + 60, y] if y < 236 else T[131, y], 9)))
    fr = {nombre: [im]}
    if nombre in ('Gato', 'Caballero'):
        fy = (244, 248) if nombre == 'Gato' else (250, 254)
        blanco = T[168, 241] if nombre == 'Gato' else T[192, 249]
        cerr = tinte(im, lambda x, y, c: ((0, 0, 0) if y + caja[1] == fy[1] - 2 else blanco) if fy[0] <= y + caja[1] < fy[1] and sum(c) < 90 and (nombre == 'Caballero' or not 167 <= x + 160 <= 170) else 0)
        fr[nombre + '_Gesto'] = [cerr, cerr, im, cerr]
    capa('Habilidades', nombre, caja, fr, ESC_T)
    rellenar(masc)

# Ojos del vendedor y de la planta: solo el parche de los ojos
def parpado(caja, es_ojo, piel, linea):
    x0, y0, x1, y1 = caja
    im = tienda.crop(caja).convert('RGBA')
    filas = [y for y in range(y0, y1) if any(es_ojo(T[x, y]) for x in range(x0, x1))]
    ini, fin = filas[0], filas[-1]
    def cerrado(k):
        corte = ini + (fin - ini + 1) * k
        return tinte(im, lambda x, y, c: 0 if not es_ojo(c) else piel if y + y0 < corte - 1 else linea if y + y0 < corte else 0)
    return im, cerrado
blanco_puro = lambda c: min(c) > 235
caja = (93, 233, 119, 241)
im, cerr = parpado(caja, blanco_puro, (32, 32, 33), (90, 90, 95))
rojos = [tinte(im, lambda x, y, c, k=k: mezcla((255, 255, 255), (255, 40, 25), k) if blanco_puro(c) else 0) for k in (.4, .8, 1)]
cuerpo = (57, 214, 147, 292)
def en_cuerpo(ojos):
    out = Image.new('RGBA', (cuerpo[2] - cuerpo[0], cuerpo[3] - cuerpo[1]))
    out.paste(ojos, (caja[0] - cuerpo[0], caja[1] - cuerpo[1]))
    return out
capa('Habilidades', 'Vendedor', cuerpo, {k: [en_cuerpo(o) for o in v] for k, v in {
     'Vendedor': [im], 'Vendedor_Gesto': [cerr(.5), cerr(1), cerr(1), cerr(.5)],
     'Vendedor_Toque': [cerr(.5), cerr(1)] + rojos + [rojos[2]] * 8 + rojos[::-1]}.items()}, ESC_T)

# Planta entera (tiembla al tocarla) con sus ojos
caja = (0, 247, 60, 300)
def es_planta(x, y):
    r, g, b = T[x, y]
    calido = r > 160 and g < 90 and b < 60
    verde = g > r + 12 and g > b + 4 and b < 130
    return calido or verde
nucleo = {(x, y) for x in range(0, 60) for y in range(247, 300) if es_planta(x, y)}
ojos = {(x, y) for x in range(11, 38) for y in range(281, 293) if T[x, y][0] > 200 or sum(T[x, y]) < 60}
oscuro = {(x, y) for x in range(8, 42) for y in range(276, 292) if cerca(T[x, y], (0, 75, 65), 22)}
masc = nucleo | ojos | oscuro
im = Image.new('RGBA', (60, 53))
for x, y in masc:
    im.putpixel((x, y - 247), T[x, y] + (255,))
amarillo = lambda c: c[0] > 230 and c[1] > 200
def cerrar(k):
    ini, fin = 284, 291
    return tinte(im, lambda x, y, c: 0 if not amarillo(c) else (117, 164, 96) if y + 247 < ini + (fin - ini) * k - 1 else (20, 60, 40) if y + 247 < ini + (fin - ini) * k else 0)
capa('Habilidades', 'Planta', caja, {'Planta': [im], 'Planta_Gesto': [cerrar(.5), cerrar(1), cerrar(1), cerrar(.5)],
     'Planta_Toque': [cerrar(1)] * 3 + [im, cerrar(1), im]}, ESC_T)
rellenar(masc)
guardar(VIVO, 'Tienda_Base', base)

# ---------- Mejoras ----------
ESC_M = (736 / 120, 1312 / 212)
mej = Image.open(os.path.join(RAIZ, 'Fondo', 'A-Menu de mejoras.png')).convert('RGB')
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
opc = Image.open(os.path.join(RAIZ, 'Fondo', '480 sin título9_20261215164804.png')).convert('RGB')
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
guardar(os.path.join(RAIZ, 'Universos'), 'Deco_Anillo', im)

# ---------- Brote Guardian ----------
a = Image.open(os.path.join(BROTE, '663 sin título_20261123203913.png')).convert('RGBA')
b = Image.open(os.path.join(BROTE, '663 sin título_20261123204035.png')).convert('RGBA')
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
