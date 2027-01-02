"""Icono "?" de la pista de fusion sin descubrir (mismo marco que icono_Generico)."""
import os
from PIL import Image, ImageDraw
K = 4
img = Image.new('RGBA', (96 * K, 96 * K), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
def rr(a, r, **kw):
    d.rounded_rectangle([v * K for v in a], r * K, **kw)
rr((2, 2, 93, 93), 22, fill=(27, 16, 32, 255))
rr((7, 7, 88, 88), 18, fill=(122, 74, 176, 255))
rr((8, 8, 87, 87), 17, outline=(255, 215, 106, 255), width=3 * K)
crema = (255, 244, 214, 255)
d.arc([v * K for v in (32, 22, 64, 52)], 180, 90, fill=crema, width=9 * K)
d.line([(48 * K, 48 * K), (48 * K, 60 * K)], fill=crema, width=9 * K)
d.ellipse([v * K for v in (42, 66, 54, 78)], fill=crema)
d.ellipse([v * K for v in (31.5, 33, 41.5, 43)], fill=crema)
ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets/sprites/Interfaz/IconosMejoras', 'icono_Incognita.png')
img.resize((96, 96), Image.LANCZOS).save(ruta)
print('OK')
