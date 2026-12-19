# Placeholders del selector de universos (fondos, decoraciones, portadas, flecha). Reemplazables: mismo nombre de archivo.
import math, random
from PIL import Image, ImageDraw, ImageFilter
OUT = __import__('os').path.join(__import__('os').path.dirname(__file__), '..', 'assets', 'sprites', 'Universos')
random.seed(7)

def gradiente(w, h, top, bot):
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / (h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    return im

def nebulosas(im, colores, n, rmin, rmax):
    w, h = im.size
    capa = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for _ in range(n):
        c = random.choice(colores); r = random.randint(rmin, rmax)
        x, y = random.randint(0, w), random.randint(0, h)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=c + (random.randint(40, 80),))
    capa = capa.filter(ImageFilter.GaussianBlur(rmin * 0.8))
    return Image.alpha_composite(im.convert('RGBA'), capa)

def estrellas(im, n):
    d = ImageDraw.Draw(im)
    w, h = im.size
    for _ in range(n):
        x, y = random.randint(0, w), random.randint(0, h); a = random.randint(90, 230)
        d.point((x, y), fill=(255, 250, 235, a))
    return im

# Fondo de menu (Universos / Jugar) 720x1280
f = nebulosas(gradiente(720, 1280, (10, 8, 28), (30, 14, 46)), [(120, 60, 200), (40, 90, 200), (220, 90, 140)], 14, 90, 220)
estrellas(f, 260).save(f'{OUT}/Fondo_Espacio.png')
# Fondo del mapa del universo 1 (se estira al tamano del mapa: sin estrellas, van como decoracion)
nebulosas(gradiente(720, 1500, (12, 10, 34), (18, 34, 40)), [(60, 160, 120), (90, 60, 190), (200, 120, 60)], 22, 70, 200).save(f'{OUT}/Fondo_Mundo1.png')
nebulosas(gradiente(720, 1500, (20, 6, 26), (8, 6, 20)), [(160, 40, 160), (60, 40, 160)], 18, 70, 200).save(f'{OUT}/Fondo_Mundo2.png')

def brillo(size, r, color):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = size / 2
    for i in range(int(r), 0, -1):
        a = int(255 * (1 - i / r) ** 2)
        d.ellipse([c - i, c - i, c + i, c + i], fill=color + (a,))
    return im

brillo(16, 8, (255, 250, 230)).save(f'{OUT}/Deco_Estrella.png')
s = brillo(56, 14, (255, 240, 200)); d = ImageDraw.Draw(s)
for k in range(28):
    a = int(220 * (1 - k / 28))
    for (x, y) in ((28 + k, 28), (28 - k, 28), (28, 28 + k), (28, 28 - k)):
        d.point((x, y), fill=(255, 245, 210, a))
s.save(f'{OUT}/Deco_EstrellaBrillante.png')
brillo(384, 190, (120, 80, 220)).filter(ImageFilter.GaussianBlur(20)).save(f'{OUT}/Deco_Nebulosa.png')

def planeta(size, base, sombra, anillo=None, brillo_c=None):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); c = size / 2; r = size * 0.32
    if brillo_c:
        im = Image.alpha_composite(im, brillo(size, size / 2, brillo_c))
    d = ImageDraw.Draw(im)
    if anillo:
        d.ellipse([c - r * 1.6, c - r * 0.35, c + r * 1.6, c + r * 0.35], outline=anillo + (200,), width=max(3, size // 40))
    for i in range(int(r), 0, -1):
        t = i / r
        col = tuple(int(base[j] * (1 - t * 0.5) + sombra[j] * t * 0.5) for j in range(3))
        d.ellipse([c - i - (r - i) * 0.3, c - i - (r - i) * 0.3, c + i - (r - i) * 0.3, c + i - (r - i) * 0.3], fill=col + (255,))
    if anillo:
        d.arc([c - r * 1.6, c - r * 0.35, c + r * 1.6, c + r * 0.35], 0, 180, fill=anillo + (230,), width=max(3, size // 40))
    return im

planeta(160, (230, 160, 90), (90, 40, 40), anillo=(240, 210, 150)).save(f'{OUT}/Deco_Planeta.png')
planeta(80, (220, 220, 235), (80, 80, 110)).save(f'{OUT}/Deco_Luna.png')
planeta(420, (90, 200, 120), (20, 60, 70), brillo_c=(120, 255, 170)).save(f'{OUT}/Portada_Mundo1.png')
planeta(420, (150, 80, 200), (30, 10, 50), anillo=(200, 150, 255), brillo_c=(170, 90, 255)).save(f'{OUT}/Portada_Mundo2.png')

fl = Image.new('RGBA', (64, 72), (0, 0, 0, 0)); d = ImageDraw.Draw(fl)
d.polygon([(8, 20), (56, 20), (32, 68)], fill=(255, 200, 70, 255), outline=(120, 60, 20, 255))
d.rectangle([22, 0, 42, 22], fill=(255, 200, 70, 255), outline=(120, 60, 20, 255))
fl.save(f'{OUT}/Flecha_Nivel.png')
print('ok')
