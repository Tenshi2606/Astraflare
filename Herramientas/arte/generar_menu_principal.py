"""Separa por capas el fondo del menu principal: estrellas, halo de luna, personajes, brillo de las flores y luciernagas.
Lee el arte original (no lo modifica). Uso: python3 Herramientas/arte/generar_menu_principal.py
Imprime en JSON las capas (centro y tamano en pantalla) y sus animaciones."""
import json, math, os, random
from PIL import Image

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sprites')
VIVO = os.path.join(RAIZ, 'Interfaz/FondoVivo')
art = Image.open(os.path.join(RAIZ, '../../Herramientas/arte/fuentes/fondos/Fondo_MenuPrincipal_original.png')).convert('RGB')
W, H = art.size
O = art.load()
ESC = (736 / W, 1312 / H)
capas, anims = {}, {}
LUNA, RADIO = (53.5, 43.5), 17.6
CAJAS = {'Segador': (8, 105, 74, 165), 'Gatito': (76, 141, 99, 186)}
TODO = (0, 0, W, H)


def capa(nombre, caja, frames):
    x0, y0, x1, y1 = caja
    capas[nombre] = {'X': round((x0 + x1) / 2 * ESC[0], 1), 'Y': round((y0 + y1) / 2 * ESC[1], 1),
                     'Ancho': round((x1 - x0) * ESC[0], 1), 'Alto': round((y1 - y0) * ESC[1], 1)}
    for anim, ims in frames.items():
        vistos, lista = [], []
        for im in ims:
            datos = im.tobytes()
            if datos not in vistos:
                vistos.append(datos)
                im.crop(caja).save(os.path.join(VIVO, f'{anim}_{len(vistos) - 1}.png'))
            lista.append(f'{anim}_{vistos.index(datos)}')
        anims[anim] = lista


def vacia():
    return Image.new('RGBA', (W, H))


def cerca_luna(x, y, extra=1.5):
    return math.hypot(x + .5 - LUNA[0], y + .5 - LUNA[1]) < RADIO + extra


# ---------- que es cada pixel ----------
def flor(c):  # cabezas, tallos y halo fuerte: van por delante de los personajes
    return c[1] > 120 and c[1] - c[0] > 60


figuras = {n: {(x, y) for x in range(a, c) for y in range(b, d)
               if O[x, y][1] - O[x, y][0] <= 22 and O[x, y][2] - O[x, y][0] <= 22} for n, (a, b, c, d) in CAJAS.items()}
for f in figuras.values():  # huecos tintados por el brillo de las flores: se mueven con el cuerpo
    for _ in range(2):
        f |= {(x, y) for x in range(1, W - 1) for y in range(1, H - 1)
              if (x, y) not in f and not flor(O[x, y])
              and sum((x + i, y + j) in f for i in (-1, 0, 1) for j in (-1, 0, 1)) >= 5}
ocupado = set().union(*figuras.values())
estrellas = [(x, y) for y in range(150) for x in range(W)
             if min(O[x, y]) > 150 and (x, y) not in ocupado and not cerca_luna(x, y, 2.5)]

# ---------- base: la misma noche sin estrellas y sin personajes ----------
base = art.copy()
B = base.load()
huecos = ocupado | set(estrellas)
for x, y in sorted(huecos):
    lados = []
    for paso in (-1, 1):
        i = x + paso
        while 0 <= i < W and ((i, y) in huecos or flor(O[i, y])):
            i += paso
        if 0 <= i < W:
            lados.append((abs(i - x), O[i, y]))
    total = sum(1 / d for d, _ in lados)
    B[x, y] = tuple(round(sum(c[k] / d for d, c in lados) / total) for k in range(3))
base.save(os.path.join(VIVO, 'Principal_Base.png'))

# ---------- estrellas en tres ritmos ----------
orden = estrellas[:]
random.Random(5).shuffle(orden)
n = len(orden)
for nombre, grupo in (('CieloA', orden[:int(n * .42)]), ('CieloB', orden[int(n * .42):int(n * .84)]),
                      ('CieloC', orden[int(n * .84):])):
    im = vacia()
    for x, y in grupo:
        im.putpixel((x, y), O[x, y] + (255,))
    capa(nombre, (0, 0, W, 150), {nombre: [im]})

# ---------- halo de la luna: degradado liso, como el resplandor del dibujo ----------
for nombre, alcance, fuerza in (('HaloLuna', 10, 70), ('HaloLejano', 24, 32)):
    im = vacia()
    for y in range(H):
        for x in range(W):
            t = (math.hypot(x + .5 - LUNA[0], y + .5 - LUNA[1]) - RADIO + 2) / (alcance + 2)
            if t < 1 and not cerca_luna(x, y, -1):
                im.putpixel((x, y), (205, 238, 245, round(fuerza * (1 - max(0, t)) ** 2)))
    r = int(RADIO + alcance) + 1
    capa(nombre, (int(LUNA[0]) - r, max(0, int(LUNA[1]) - r), int(LUNA[0]) + r, int(LUNA[1]) + r), {nombre: [im]})


# ---------- personajes: respiran moviendo pixeles enteros, sin estirar el dibujo ----------
def pose(nombre, mover):
    im = vacia()
    for x, y in sorted(figuras[nombre], key=lambda q: q[1]):
        dx, dy = mover(x, y)
        q = (x + dx, y + dy)
        if not flor(O[q]):
            im.putpixel(q, O[x, y] + (255,))
    return im


def segador(k):  # 32 cuadros: el cuerpo de cintura para arriba baja un pixel al soltar el aire
    baja = 1 if k >= 17 else 0
    return pose('Segador', lambda x, y: (0, baja if y < 137 else 0))


def gatito(k, oreja=0):  # 24 cuadros: cabeceo al respirar y la punta de la cola
    baja = 1 if k % 24 >= 12 else 0
    cola = 1 if 4 <= k % 24 < 15 else 0
    def mover(x, y):
        dy = baja if y < 157 else 0
        if oreja and y < 146 and x >= 89:
            dy += oreja
        return (cola if y >= 172 and x >= 84 else 0, dy)
    return pose('Gatito', mover)


capa('Segador', CAJAS['Segador'], {'Segador': [segador(k) for k in range(32)]})
capa('Gatito', CAJAS['Gatito'], {'Gatito': [gatito(k) for k in range(24)],
                                 'Gatito_Gesto': [gatito(0, o) for o in (1, 1, 0, 0, 1, 1, 0, 0)]})

# ---------- flores: mismo brillo y polen que en Opciones ----------
libres = {(x, y) for x in range(W) for y in range(125, H) if O[x, y][1] > 185 and O[x, y][2] > 175 and O[x, y][0] < 150}
flores = []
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
for i, nombre in enumerate(('PradoA', 'PradoB', 'PradoC')):
    im = vacia()
    p = im.load()
    for cx, cy, g in flores[i::3]:
        for dx in range(-5, 6):
            for dy in range(-5, 6):
                d, x, y = math.hypot(dx, dy), round(cx) + dx, round(cy) + dy
                if d <= 5 and 0 <= x < W and 0 <= y < H:
                    a = int(70 * (1 - d / 5.5) ** 1.3)
                    if a > p[x, y][3] and not flor(O[x, y]):
                        p[x, y] = (90, 255, 235, a)
    capa(nombre, (0, 120, W, H), {nombre: [im]})

N, TOPE = 96, 118  # 12 s de vuelta; solo sobre el prado
rnd = random.Random(21)
bichos = [(rnd.uniform(0, W), rnd.uniform(TOPE + 8, H - 12), (i + rnd.random() * .5) / 11, rnd.choice((-1, 1)) * rnd.uniform(16, 30),
           rnd.random() * 6.28) for i in range(11)]
fr = []
for k in range(N):
    im = vacia()
    p = im.load()
    for x0, y0, fase, avance, f2 in bichos:
        t = (k / N + fase) % 1
        x = round(x0 + avance * t) % W
        y = round(y0 + 2 * math.sin(t * 12.57 + f2))
        luz = math.sin(math.pi * t) * (.75 + .25 * math.sin(t * 50 + f2))
        for dx, dy, m in ((0, 0, 1), (1, 0, .25), (-1, 0, .25), (0, 1, .25), (0, -1, .25)):
            if 0 <= x + dx < W and 0 <= y + dy < H and m * luz > 0:
                p[x + dx, y + dy] = (255, 232, 120, int(235 * m * luz))
    fr.append(im)
capa('Luciernaga', (0, TOPE, W, H), {'Luciernaga': fr})

print(json.dumps({'capas': capas, 'anims': anims}, ensure_ascii=False))
