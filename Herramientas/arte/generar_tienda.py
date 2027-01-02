"""Monta la tienda (menu Habilidades) con las capas de Tenshi en assets/sprites/Interfaz/FondoVivo/fuente_tienda.
Escribe Tienda_Base.png y un recorte animable por objeto. Imprime en JSON las capas (centro y tamano
en pantalla) para ConfigGame.UI.FondosVivos.Estados.Tienda y los fotogramas de cada animacion.
Uso: python3 Herramientas/arte/generar_tienda.py"""
import json, os
from PIL import Image

VIVO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sprites', 'Interfaz/FondoVivo')
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fuentes', 'tienda')
ESC = (720 / 200, 1280 / 440)
W, H = 200, 440
capas, anims = {}, {}
leer = lambda n: Image.open(os.path.join(SRC, n + '.png')).convert('RGBA')


def cerca(a, b, tol=6):
    return max(abs(a[i] - b[i]) for i in range(3)) <= tol


def capa(nombre, caja, frames):
    """caja en coordenadas del arte; frames: {animacion: [imagenes del tamano de caja]}"""
    x0, y0, x1, y1 = caja
    capas[nombre] = {'X': round((x0 + x1) / 2 * ESC[0], 1), 'Y': round((y0 + y1) / 2 * ESC[1], 1),
                     'Ancho': round((x1 - x0) * ESC[0], 1), 'Alto': round((y1 - y0) * ESC[1], 1)}
    for anim, ims in frames.items():
        vistos, lista = [], []
        for im in ims:
            d = im.tobytes()
            if d not in vistos:
                vistos.append(d)
                im.save(os.path.join(VIVO, f'{anim}_{len(vistos) - 1}.png'))
            lista.append(f'{anim}_{vistos.index(d)}')
        anims[anim] = lista


fondo, brillos = leer('fondo'), [leer(f'brillo_{i}') for i in (1, 2, 3)]
base = fondo.copy()
F, B = fondo.load(), base.load()
REF = 103  # columna de estante vacio: da el color de cada fila detras de las armas


def arma(img, caja, sirve):
    """Recorte de lo que no es estante dentro de la caja."""
    x0, y0, x1, y1 = caja
    out = Image.new('RGBA', (x1 - x0, y1 - y0))
    for y in range(y0, y1):
        for x in range(x0, x1):
            c = img.getpixel((x, y))
            if not cerca(c, F[REF, y]) and sirve(x, y, c):
                out.putpixel((x - x0, y - y0), c)
    return out


rayo = lambda c: c[0] < 160 and c[1] > 200 and c[2] > 200
# Cuchillo galaxia (el rayo del telefono no es suyo)
caja = (5, 173, 92, 190)
g = [arma(i, caja, lambda x, y, c: not rayo(c)) for i in [fondo] + brillos]
capa('CuchilloGalaxia', caja, {'CuchilloGalaxia': [g[0]], 'CuchilloGalaxia_Gesto': [g[1], g[2], g[3], g[0]],
                               'CuchilloGalaxia_Toque': [g[1], g[2], g[3], g[2], g[1], g[2], g[3], g[0]]})
# Telefono con sus rayos, y el cuchillo de cocina que pasa por detras
es_hoja = lambda c: cerca(c, (175, 171, 169), 8) or cerca(c, (57, 30, 8), 8)
caja_t = (4, 186, 40, 232)
t = [arma(i, caja_t, lambda x, y, c: y >= 189 and not es_hoja(c) or rayo(c)) for i in [fondo] + brillos]
# los botones y la pantalla comparten color con nada de la hoja: el telefono queda entero
capa('Telefono', caja_t, {'Telefono': [t[0]], 'Telefono_Gesto': [t[1], t[2], t[3], t[0]],
                          'Telefono_Toque': [t[1], t[2], t[3], t[1], t[2], t[3], t[2], t[0]]})
filas = [y for y in range(195, 222) if any(es_hoja(F[x, y]) for x in range(60, 102))]
colores = {(x, y): F[x, y] for y in filas for x in range(6, 102) if es_hoja(F[x, y])}
xs = [x for x, _ in colores]
caja_c = (min(xs), filas[0], max(xs) + 1, filas[-1] + 1)
cuchillo = Image.new('RGBA', (caja_c[2] - caja_c[0], caja_c[3] - caja_c[1]))
for y in filas:
    hoja = [x for x in range(min(xs), max(xs) + 1) if (x, y) in colores]
    for x in range(min(hoja), max(hoja) + 1):
        cuchillo.putpixel((x - caja_c[0], y - caja_c[1]), colores.get((x, y), F[60, y]))


def destello(k):
    im = cuchillo.copy()
    for y in range(im.height):
        for x in range(im.width):
            if im.getpixel((x, y))[0] > 150 and abs(x - y - k) < 3:
                im.putpixel((x, y), (235, 235, 240, 255))
    return im


capa('Cuchillo', caja_c, {'Cuchillo': [cuchillo], 'Cuchillo_Toque': [destello(k) for k in range(-6, 72, 9)]})
for caja in (caja, caja_t, caja_c):
    for y in range(caja[1], caja[3]):
        for x in range(caja[0], caja[2]):
            B[x, y] = F[REF, y]

# Tele: el soporte azul es parte del fondo, la tele se mueve sola
TV = (8, 199)
tele = [leer('tele'), leer('tele_cara_1'), leer('tele_cara_2')]
corte = next(y for y in range(tele[0].height) for x in range(tele[0].width)
             if tele[0].getpixel((x, y))[3] and tele[0].getpixel((x, y))[2] > 140 and tele[0].getpixel((x, y))[0] < 90
             and tele[0].getpixel((x, y))[1] < 90)
base.alpha_composite(tele[0].crop((0, corte, tele[0].width, tele[0].height)), (TV[0], TV[1] + corte))
n, a, b = [i.crop((0, 0, i.width, corte)) for i in tele]
capa('Tele', (TV[0], TV[1], TV[0] + n.width, TV[1] + corte),
     {'Tele': [n], 'Tele_Gesto': [a, a, b, b, a, a], 'Tele_Toque': [b, b, b, a, a, b, b, b, b, a, a, b, b, n]})

# Figuras de la repisa
REF_POS = (127, 239)
ref = leer('referencias')
for nombre, (x0, x1) in {'Cofre': (5, 21), 'Arbol': (22, 34), 'Gato': (33, 50), 'Bloque': (50, 61), 'Caballero': (60, 72)}.items():
    caja = (REF_POS[0] + x0, REF_POS[1], REF_POS[0] + x1, REF_POS[1] + ref.height)
    im = ref.crop((x0, 0, x1, ref.height))
    fr = {nombre: [im]}
    if nombre in ('Gato', 'Caballero'):  # parpadeo: los ojos (oscuros, por dentro) se tapan con el blanco
        cerr = im.copy()
        ojos = [(x, y) for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))[3] and sum(im.getpixel((x, y))[:3]) < 90]
        arriba = min(y for _, y in ojos)
        for x, y in ojos:
            if y < arriba + 2:
                cerr.putpixel((x, y), (250, 248, 249, 255))
        fr[nombre + '_Gesto'] = [cerr, cerr, im, cerr]
    capa(nombre, caja, fr)

# Planta y vendedor: el mostrador va al fondo y ellos quedan sueltos
MOSTRADOR = 288
for nombre, fuente, pos, ref_x in (('Planta', 'flora', (0, 248), 66), ('Vendedor', 'reaper', (57, 214), 138)):
    estados = []
    for sufijo in ('', '_parpadeo', '_toque'):
        im = leer(fuente + sufijo)
        P = im.load()
        cuerpo = Image.new('RGBA', im.size)
        for y in range(im.height):
            for x in range(im.width):
                c = P[x, y]
                if not c[3]:
                    continue
                if pos[1] + y >= MOSTRADOR and cerca(c, P[ref_x, y]) and P[ref_x, y][3]:
                    continue
                cuerpo.putpixel((x, y), c)
        estados.append(cuerpo)
    x0 = min(e.getbbox()[0] for e in estados)
    y0 = min(e.getbbox()[1] for e in estados)
    x1 = max(e.getbbox()[2] for e in estados)
    y1 = max(e.getbbox()[3] for e in estados)
    n, p, t = [e.crop((x0, y0, x1, y1)) for e in estados]
    capa(nombre, (pos[0] + x0, pos[1] + y0, pos[0] + x1, pos[1] + y1),
         {nombre: [n], nombre + '_Gesto': [p, p, p, n], nombre + '_Toque': [t] * 10 + [p, n]})

# El mostrador, entero y hasta los bordes (la capa del vendedor acaba antes)
R = leer('reaper').load()
for y in range(MOSTRADOR, H):
    c = R[138, min(y - 214, 217)]
    if c[3] > 128:
        for x in range(W):
            B[x, y] = c
base.save(os.path.join(VIVO, 'Tienda_Base.png'))
print(json.dumps({'capas': capas, 'anims': anims}))
