"""Carta provisional RevivirCompanero: marco de la carta Curacion con dos llamas (una da vida a la otra).
Uso: python3 Herramientas/arte/generar_carta_revivir.py"""
import os
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "sprites", "Interfaz/CartaMejora")
LLAMA = ["......#.....", ".....##.....", ".....###..#.", "..#..###..#.", "..##.####.##", ".###.#######", ".###########", "############",
         "####oooo####", "###oooooo###", "###o#oo#o###", "###oooooo###", ".###oooo###.", "..########.."]
CRUZ = ["..#..", "..#..", "#####", "..#..", "..#.."]
carta = Image.open(os.path.join(D, "CartaMejora_Curacion_01.png")).convert("RGBA")
for y in range(28, 148):  # borra el icono: dentro del marco el fondo es liso por fila
    for x in range(40, 160):
        carta.putpixel((x, y), carta.getpixel((30, y)))
def pinta(mapa, x0, y0, k, claro, medio):
    for j, fila in enumerate(mapa):
        for i, c in enumerate(fila):
            if c != ".":
                carta.paste(claro if c == "#" else medio, (x0 + i * k, y0 + j * k, x0 + i * k + k, y0 + j * k + k))
pinta(LLAMA, 38, 54, 5, (255, 255, 255, 255), (216, 216, 216, 255))
pinta(LLAMA, 118, 80, 4, (150, 142, 142, 255), (120, 112, 112, 255))
pinta(CRUZ, 126, 40, 5, (255, 255, 255, 255), (216, 216, 216, 255))
carta.save(os.path.join(D, "CartaMejora_RevivirCompanero_01.png"), optimize=True)
