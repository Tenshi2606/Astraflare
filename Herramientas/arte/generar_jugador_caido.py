"""Animacion Caido del Jugador: el ultimo cuadro de la muerte (chispas) con la lucecita del cuadro 9 encendiendose y apagandose.
Uso (desde la raiz): python3 Herramientas/arte/generar_jugador_caido.py"""
from PIL import Image, ImageFilter
D = 'assets/sprites/Jugador/Jugador_'
ultimo, luz = (Image.open(f'{D}Dead_{n}.png').convert('RGBA') for n in ('11', '09'))
halo = Image.new('RGBA', luz.size, (255, 200, 110, 0))
halo.putalpha(luz.getchannel('A').point(lambda a: 255 if a > 120 else 0).filter(ImageFilter.GaussianBlur(9)).point(lambda a: min(255, a * 3)))
for n, k in enumerate((0.3, 0.65, 1), 1):  # apagada = Jugador_Dead_11.png tal cual
    img = ultimo.copy()
    for capa in (halo, luz):
        c = capa.copy(); c.putalpha(capa.getchannel('A').point(lambda a: int(a * k))); img.alpha_composite(c)
    img.save(f'{D}Caido_{n:02d}.png')
