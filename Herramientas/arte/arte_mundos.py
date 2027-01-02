"""Piezas comunes para dibujar el arte PROVISIONAL de los mundos nuevos (r89). Lo usan generar_mundo_*.py.
Cada criatura es una funcion que devuelve un Lienzo mirando hacia abajo. Para el arte final basta con sustituir cada PNG por otro del mismo nombre y tamano."""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter
import generar_caverna_prismatica as base
from generar_caverna_prismatica import Lienzo, giro, espejo, par, ala, rota, bala, S
ENE, JEF, BAL = 'assets/sprites/Enemigos/Constelacion1/%s/%s/%s_%s_%02d.png', 'assets/sprites/Jefes/Constelacion1/%s/%s/%s_%s_%02d.png', 'assets/sprites/Proyectiles/ProyectilesEnemigos/ProyectilesEnemigos_%s_%02d.png'
ICO = 'assets/sprites/Jefes/Comunes/IconoBossMarcador/IconoBossMarcador_%s_00.png'
BLANCO = (255, 255, 255)
seno = lambda t, k=0: math.sin(t * math.pi / 2 + k)

def poli(l, pts, color, a=255, borde=None, w=1.2):
    l.capa(lambda d: d.polygon(l.p(pts), fill=color + (a,)))
    if borde: l.linea(list(pts) + [pts[0], pts[1]], borde, w, a)
def rayo(l, x1, y1, x2, y2, color, w=3, n=6, amp=8, semilla=0, a=255):
    """Arco electrico quebrado con centro blanco."""
    r = random.Random(semilla); L = math.hypot(x2 - x1, y2 - y1) or 1; nx, ny = -(y2 - y1) / L, (x2 - x1) / L
    p = [(x1 + (x2 - x1) * i / n + nx * (0 if i in (0, n) else r.uniform(-amp, amp)), y1 + (y2 - y1) * i / n + ny * (0 if i in (0, n) else r.uniform(-amp, amp))) for i in range(n + 1)]
    l.linea(p, color, w * 2.4, int(a * .45)); l.linea(p, color, w, a); l.linea(p, BLANCO, w * .4, a)
def llama(l, x, y, h, w, color, punta, fase=0):
    dx = math.sin(fase) * w * .5
    l.gema([(x - w, y), (x - w * .7, y - h * .45), (x + dx, y - h), (x + w * .7, y - h * .5), (x + w, y)], color, grosor=.9)
    poli(l, [(x - w * .45, y), (x + dx * .6, y - h * .62), (x + w * .45, y)], punta, 235)
def regular(n, r, a0=0, ry=None): return [(r * math.cos(a0 + i * 2 * math.pi / n), (ry or r) * math.sin(a0 + i * 2 * math.pi / n)) for i in range(n)]
def ojo(l, x, y, r, color, pupila=(20, 14, 40), px=0, py=0):
    l.disco(x, y, r, BLANCO); l.disco(x + px, y + py, r * .68, color); l.disco(x + px, y + py, r * .34, pupila); l.disco(x - r * .3, y - r * .35, r * .2, BLANCO)

def muerte(l, n=6):
    """rota() trabaja en cuadrado: centra, rompe y recorta."""
    m = max(l.w, l.h); q = Lienzo(m); ox, oy = (m - l.w) // 2 * S, (m - l.h) // 2 * S; q.im.paste(l.im, (ox, oy)); fr = []
    for k in range(n):
        f = rota(q, n, k); f.im = f.im.crop((ox, oy, ox + l.w * S, oy + l.h * S)); f.w, f.h = l.w, l.h; fr.append(f)
    return fr
def guarda(ruta, mundo, n, an):
    for a, fr in an.items():
        for i, l in enumerate(fr): l.guarda(ruta % (mundo, n, n, a, i), getattr(l, 'alfa', 1))
def enemigo(mundo, n, an): guarda(ENE, mundo, n, an)
def jefe(mundo, n, an):
    guarda(JEF, mundo, n, an); l = an['Idle'][0]; i = l.im.resize((l.w, l.h), Image.LANCZOS); i = i.crop(i.getbbox()); i.thumbnail((35, 35), Image.LANCZOS)
    c = Image.new('RGBA', (35, 35)); c.alpha_composite(i, ((35 - i.width) // 2, (35 - i.height) // 2)); r = os.path.join(base.RAIZ, ICO % n); os.makedirs(os.path.dirname(r), exist_ok=True); c.save(r, optimize=True)
def balas(**k):
    for n, fr in k.items():
        for i, l in enumerate(fr): l.guarda(BAL % (n, i))
def haz(w, colores, avis, alto=700):
    """Rayo vertical: devuelve (aviso, rayo), dos fotogramas cada uno. Origen arriba."""
    A, R = [], []
    for q in range(2):
        l = Lienzo(w, alto); m = alto / 2
        l.linea([(0, -m), (0, m)], avis, 3.5, 225)
        for x in (-w * .38, w * .38):
            for y in range(int(-m) + 14 * q, int(m), 28): l.linea([(x, y), (x, y + 12)], avis, 2.2, 150)
        A.append(l); l = Lienzo(w, alto)
        for i, c in enumerate(colores): l.linea([(0, -m), (0, m)], c, w * (.84 - i * .7 / len(colores)) + 4 * q * (i == 0), [120, 200, 255, 255][min(i, 3)])
        l.linea([(0, -m), (0, m)], BLANCO, w * .16); R.append(l)
    return A, R
def circulo_aviso(r, color, n=3):
    fr = []
    for k in range(n): l = Lienzo(2 * r + 12); l.disco(0, 0, r, color, 45 + 28 * k); l.aro(0, 0, r, color, 3, 235); l.aro(0, 0, r * (.3 + .28 * k), BLANCO, 2, 210); fr.append(l)
    return fr
def fondo(mundo, arriba, abajo, medio):
    """Dos capas de 720 x 1280 que encajan al repetirse en vertical: cielo opaco y siluetas transparentes."""
    W, H = 720, 1280; im = Image.new('RGB', (1, H))
    for y in range(H): k = .5 - .5 * math.cos(2 * math.pi * y / H); im.putpixel((0, y), tuple(int(a + (b - a) * k) for a, b in zip(arriba, abajo)))
    d = os.path.join(base.RAIZ, 'assets/sprites/Escenarios/Fondos'); os.makedirs(d, exist_ok=True); im = im.resize((W, H)); c = Image.new('RGBA', (W, H)); medio(ImageDraw.Draw(im, 'RGBA'), ImageDraw.Draw(c))
    v = im.convert('RGBA'); v.alpha_composite(c); v = v.crop((0, 300, 720, 705)).resize((480, 270), Image.LANCZOS); v.convert('RGB').quantize(128).save(f'{d}/Vista_{mundo}.png', optimize=True)  # vista previa del menu
    im.quantize(96).save(f'{d}/Fondo_{mundo}_Cielo.png', optimize=True); c.quantize(64).save(f'{d}/Fondo_{mundo}_Medio.png', optimize=True)
def repite(f, y, alto=1280):
    """Dibuja tambien la copia de arriba y abajo para que la repeticion no se corte."""
    for k in (-alto, 0, alto): f(y + k)
