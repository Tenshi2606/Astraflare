"""Barra de vida del jugador (SaludJugador) y su tramo de escudo (EscudoJugador). Margenes de 6 px en GDevelop."""
from pathlib import Path
from PIL import Image

DESTINO = Path(__file__).resolve().parent.parent.parent / 'assets/sprites/Interfaz/Comunes'
ANCHO, ALTO, BORDE = 48, 22, 4  # BORDE: grosor del marco; el relleno empieza ahi


def marco():
    im = Image.new('RGBA', (ANCHO, ALTO))
    for y in range(ALTO):
        for x in range(ANCHO):
            d = min(x, y, ANCHO - 1 - x, ALTO - 1 - y)
            if min(x, ANCHO - 1 - x) + min(y, ALTO - 1 - y) < 2:
                continue  # esquinas redondeadas
            arriba = y < ALTO / 2
            color = [(38, 18, 30), (255, 206, 104) if arriba else (206, 112, 44), (150, 70, 34), (24, 12, 22)][min(d, 3)]
            if d > 3:
                color = (46, 26, 40) if y < 8 else (34, 18, 32)
            im.putpixel((x, y), (*color, 235 if d > 3 else 255))
    return im


def relleno(tonos):
    """tonos: brillo, claro, medio, oscuro."""
    im = Image.new('RGBA', (ANCHO, ALTO))
    alto = ALTO - 2 * BORDE
    for y in range(alto):
        k = y / (alto - 1)
        tono = tonos[0] if y == 1 else tonos[1] if k < .4 else tonos[2] if k < .75 else tonos[3]
        for x in range(BORDE, ANCHO - BORDE):
            im.putpixel((x, y + BORDE), (*(tonos[1] if x in (BORDE, ANCHO - BORDE - 1) and y != 1 else tono), 255))
    return im


if __name__ == '__main__':
    marco().save(DESTINO / 'Barra2.png')
    relleno([(226, 255, 170), (120, 236, 84), (64, 196, 62), (34, 140, 60)]).save(DESTINO / 'Interior.png')
    relleno([(255, 255, 255), (255, 240, 200), (255, 226, 160), (240, 190, 120)]).save(DESTINO / 'Interior_de_la_barra2_png2.png')
    relleno([(236, 252, 255), (120, 214, 255), (56, 150, 255), (40, 92, 220)]).save(DESTINO.parent.parent / 'Jugador/Escudo_Jugador.png')
