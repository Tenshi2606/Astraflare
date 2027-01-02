"""Arte provisional del jefe a medida de los mods (Jefe_Plantilla) y de sus manos. Uso, desde la raiz: python3 Herramientas/arte/generar_plantilla_jefe.py
Es un maniqui neutro: el creador de mods lo viste con dibujos propios. Se puede cambiar por arte definitivo con los mismos nombres."""
import math, os
from PIL import Image, ImageDraw

D = 'assets/sprites/Jefes/Plantillas/Jefe_Plantilla/'; os.makedirs(D, exist_ok=True)
LINEA, CUERPO, LUZ, SOMBRA, VISOR = (28, 24, 48), (122, 116, 156), (170, 164, 204), (84, 78, 118), (34, 28, 60)

def guarda(i, n, escala=2): i.resize((i.width * escala, i.height * escala), Image.NEAREST).save(D + n, optimize=True)
def cuerpo(ojo=(255, 190, 90), abre=0, dy=0, brilla=0, trozos=0):
    i = Image.new('RGBA', (110, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(i); c = lambda x, y, r, f: d.ellipse((x - r, y - r + dy, x + r, y + r + dy), fill=f, outline=LINEA, width=2)
    for s in (-1, 1): c(55 + s * 31, 34, 13, SOMBRA); c(55 + s * 31, 31, 9, CUERPO) # hombros: de ahi salen las manos
    c(55, 50, 32, CUERPO); d.pieslice((27, 22 + dy, 83, 78 + dy), 190, 300, fill=LUZ); d.ellipse((31, 27 + dy, 79, 77 + dy), fill=CUERPO)
    for a in range(20, 161, 35): x, y = 55 + 27 * math.cos(math.radians(a)), 50 + 27 * math.sin(math.radians(a)); d.rectangle((x - 1, y - 1 + dy, x + 1, y + 1 + dy), fill=SOMBRA)
    d.rounded_rectangle((35, 38 - abre + dy, 75, 58 + abre + dy), 8, fill=VISOR, outline=LINEA, width=2); r = 5 + abre // 2 + brilla; d.ellipse((55 - r, 48 - r + dy, 55 + r, 48 + r + dy), fill=ojo); d.ellipse((53, 45 + dy, 56, 48 + dy), fill=(255, 255, 255))
    if trozos: # se deshace en bandas que se separan
        j = Image.new('RGBA', i.size, (0, 0, 0, 0))
        for k in range(5): b = i.crop((0, k * 20, 110, k * 20 + 20)); j.paste(b, (int((-1) ** k * trozos * (3 + k)), k * 20 + trozos))
        j.putalpha(j.getchannel('A').point(lambda v: int(v * (1 - trozos / 6)))); i = j
    return i
ROJO, CLARO = (255, 90, 90), (255, 240, 190)
for n, L in {'Idle': [dict(), dict(dy=1)], 'Preparar': [dict(ojo=ROJO, brilla=1), dict(ojo=CLARO, brilla=3)], 'Ataque': [dict(ojo=ROJO, abre=4)], 'Golpe': [dict(ojo=(150, 150, 170), dy=2)], 'Abierto': [dict(ojo=CLARO, abre=8, brilla=3)],
             'Cambio': [dict(ojo=ROJO, abre=6), dict(ojo=CLARO, abre=6, brilla=4)], 'Dead': [dict(ojo=CLARO, abre=6, trozos=k) for k in range(5)]}.items():
    for k, q in enumerate(L): guarda(cuerpo(**q), f'Jefe_Plantilla_{n}_{k:02d}.png')
def mano(abierta):
    i = Image.new('RGBA', (60, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(i); d.ellipse((12, 10, 48, 46), fill=CUERPO, outline=LINEA, width=2); d.ellipse((17, 14, 35, 28), fill=LUZ)
    for k in range(4): x = 15 + k * 8; d.rounded_rectangle((x - (1.5 - k) * 2 * abierta, 34, x + 7 - (1.5 - k) * 2 * abierta, 46 + 10 * abierta), 3, fill=CUERPO, outline=LINEA, width=1)
    return i
for a in (0, 1):
    q = mano(a); s = '_Abierta' if a else ''; guarda(q, f'PiezaBoss_ManoPlantillaI{s}_00.png'); guarda(q.transpose(Image.FLIP_LEFT_RIGHT), f'PiezaBoss_ManoPlantillaD{s}_00.png')
i = Image.new('RGBA', (42, 20), (0, 0, 0, 0)); ImageDraw.Draw(i).ellipse((15, 4, 27, 16), fill=SOMBRA, outline=LINEA, width=2); guarda(i, 'PiezaBoss_EslabonPlantilla_00.png')
print('OK', len(os.listdir(D)), 'imagenes')
