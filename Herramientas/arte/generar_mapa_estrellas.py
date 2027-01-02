"""Arte del mapa de constelaciones: estrellas de nivel (normal, elegida, bloqueada) y capas que hacen
titilar las estrellas pintadas en el fondo. Los originales no se tocan."""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sprites')
S, K = 157, 4  # tamano del nodo y supermuestreo

def capa(t):
    return Image.new('RGBA', (t * K, t * K), (0, 0, 0, 0))

def disco(img, c, r, color, blur=0):
    l = Image.new('RGBA', img.size, color[:3] + (0,))
    ImageDraw.Draw(l).ellipse([(c - r) * K, (c - r) * K, (c + r) * K, (c + r) * K], fill=color)
    if blur:
        l = l.filter(ImageFilter.GaussianBlur(blur * K))
    img.alpha_composite(l)

def rayo(img, c, ang, largo, ancho, color, blur=0.6):
    l = Image.new('RGBA', img.size, color[:3] + (0,))
    a = math.radians(ang); dx, dy = math.cos(a), math.sin(a)
    pts = [(c + dx * largo, c + dy * largo), (c - dy * ancho, c + dx * ancho), (c + dy * ancho, c - dx * ancho)]
    ImageDraw.Draw(l).polygon([(x * K, y * K) for x, y in pts], fill=color)
    img.alpha_composite(l.filter(ImageFilter.GaussianBlur(blur * K)))

def estrella(i, n, elegida):
    f = 2 * math.pi * i / n
    p = 0.5 + 0.5 * math.sin(f)
    c = S / 2
    img = capa(S)
    halo = (120, 170, 255) if elegida else (255, 196, 110)
    disco(img, c, 34 + 5 * p, halo + (int(70 + 40 * p),), 14)
    disco(img, c, 18 + 2 * p, (255, 228, 170, 150), 6)
    punta = (235, 244, 255) if elegida else (255, 240, 205)
    for ang in (0, 90, 180, 270):
        largo = (72 if ang % 180 else 62) * (0.86 + 0.14 * (p if ang % 180 else 1 - p))
        rayo(img, c, ang, largo, 7, punta + (235,))
    for ang in (45, 135, 225, 315):
        rayo(img, c, ang, 30 + 10 * (1 - p), 4, punta + (170,))
    disco(img, c, 14, (255, 246, 222, 255), 1)
    disco(img, c, 9, (255, 255, 255, 255))
    if elegida:  # anillo de puntos que gira
        for k in range(12):
            a = math.radians(k * 30 + 30 * i / n)
            x, y = c + 46 * math.cos(a), c + 46 * math.sin(a)
            r = 2.6 if k % 2 == 0 else 1.6
            ImageDraw.Draw(img).ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=(200, 226, 255, 220))
    return img.resize((S, S), Image.LANCZOS)

def bloqueada(i, n, t=84):
    """Estrella dormida: orbe violeta con borde iluminado, candado y un destello que la recorre."""
    c = t / 2
    img = capa(t)
    disco(img, c, 34, (120, 100, 200, 80), 7)
    disco(img, c, 28, (58, 46, 100, 255))
    disco(img, c - 3, 23, (78, 64, 132, 255), 4)
    d = ImageDraw.Draw(img)
    d.ellipse([(c - 28) * K, (c - 28) * K, (c + 28) * K, (c + 28) * K], outline=(168, 150, 232, 255), width=2 * K)
    d.arc([(c - 23) * K, (c - 23) * K, (c + 23) * K, (c + 23) * K], 190, 260, fill=(232, 224, 255, 230), width=3 * K)
    d.arc([(c - 8) * K, (c - 15) * K, (c + 8) * K, (c + 3) * K], 180, 360, fill=(226, 218, 250, 255), width=3 * K)
    for x in (c - 8, c + 5):
        d.rectangle([x * K, (c - 6) * K, (x + 3) * K, (c - 1) * K], fill=(226, 218, 250, 255))
    d.rounded_rectangle([(c - 12) * K, (c - 2) * K, (c + 12) * K, (c + 15) * K], 3 * K, fill=(226, 218, 250, 255))
    d.ellipse([(c - 3) * K, (c + 3) * K, (c + 3) * K, (c + 9) * K], fill=(58, 46, 100, 255))
    a = 2 * math.pi * i / n
    disco(img, c, 0.1, (0, 0, 0, 0))
    x, y = c + 28 * math.cos(a), c + 28 * math.sin(a)
    for r, al, b in ((5, 140, 3), (2, 255, 0)):
        l = capa(t)
        ImageDraw.Draw(l).ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=(215, 205, 255, al))
        img.alpha_composite(l.filter(ImageFilter.GaussianBlur(b * K)) if b else l)
    return img.resize((t, t), Image.LANCZOS)

def capas_brillo(n=3):
    """Separa las estrellas del fondo en n capas; el juego sube y baja la opacidad de cada una."""
    fondo = Image.open(os.path.join(R, 'Interfaz/FondoPagina', 'Fondo.png')).convert('L')
    dif = ImageChops.subtract(fondo, fondo.filter(ImageFilter.MedianFilter(7)))
    w, h = fondo.size
    px = dif.load()
    puntos = [(x, y) for y in range(h) for x in range(w) if px[x, y] > 30]
    random.seed(7)
    grupos = {}
    for x, y in puntos:  # una estrella = su celda de 4 px
        grupos.setdefault((x // 4, y // 4), []).append((x, y))
    capas = [Image.new('L', (w, h), 0) for _ in range(n)]
    grandes = [[] for _ in range(n)]
    for celda in sorted(grupos):
        if random.random() > 0.4:
            continue
        k = random.randrange(n)
        d = capas[k].load()
        for x, y in grupos[celda]:
            d[x, y] = 255
        if random.random() < 0.05:
            grandes[k].append(grupos[celda][0])
    out = []
    for k, m in enumerate(capas):
        halo = m.filter(ImageFilter.GaussianBlur(2)).point(lambda v: min(255, v * 4))
        alfa = ImageChops.lighter(m, halo.point(lambda v: v * 2 // 3))
        img = Image.new('RGBA', (w, h), (222, 232, 255, 0))
        img.putalpha(alfa)
        for x, y in grandes[k]:  # unas pocas con destello en cruz
            l = Image.new('RGBA', (w, h), (0, 0, 0, 0))
            d = ImageDraw.Draw(l)
            for r, al in ((7, 70), (4, 130), (2, 230)):
                d.line([(x - r, y), (x + r, y)], fill=(255, 244, 220, al))
                d.line([(x, y - r), (x, y + r)], fill=(255, 244, 220, al))
            img.alpha_composite(l)
        out.append(img)
    return out

if __name__ == '__main__':
    ne = os.path.join(R, 'Escenarios/SpriteEscenario')
    for i in range(8):
        estrella(i, 8, False).save(os.path.join(ne, f'Nivel_Estrella_{i}.png'))
        estrella(i, 8, True).save(os.path.join(ne, f'Nivel_Estrella_Sel_{i}.png'))
        bloqueada(i, 8).save(os.path.join(ne, f'Nivel_Bloqueado_{i}.png'))
    for k, img in enumerate(capas_brillo()):
        img.save(os.path.join(R, 'Escenarios/Universos', f'Deco_Brillo_{k}.png'))
    print('OK')
