"""Dibuja la marca de "nuevo" (insignia con !). Uso, desde la raiz: python3 Herramientas/arte/generar_marca_nuevo.py"""
from PIL import Image

FILAS = [
    "...oooooo...",
    "..orrrrrro..",
    ".orhrwwrrro.",
    "orhrrwwrrrro",
    "orrrrwwrrrro",
    "orrrrwwrrrro",
    "orrrrwwrrrro",
    "orrrrrrrrrro",
    "orrrrwwrrrdo",
    ".orrrwwrrdo.",
    "..orrrrddo..",
    "...oooooo...",
]
COLOR = {'.': (0, 0, 0, 0), 'o': (36, 22, 48, 255), 'r': (232, 58, 62, 255), 'd': (178, 34, 56, 255), 'h': (255, 142, 120, 255), 'w': (255, 244, 214, 255)}
img = Image.new('RGBA', (12, 12))
for y, fila in enumerate(FILAS):
    for x, c in enumerate(fila):
        img.putpixel((x, y), COLOR[c])
img.resize((36, 36), Image.NEAREST).save('assets/sprites/Interfaz/Avisos/Marca_Nuevo.png')
