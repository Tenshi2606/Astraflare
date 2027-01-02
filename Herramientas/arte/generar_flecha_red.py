"""Flecha blanca del cooperativo (provisional): el juego la tine con Datos.Red.Jugadores.<Rol>.Color.
Uso: python Herramientas/arte/generar_flecha_red.py"""
from pathlib import Path
from PIL import Image, ImageDraw
K = 8
im = Image.new("RGBA", (44 * K, 36 * K))
d = ImageDraw.Draw(im)
def flecha(pts, grosor, color):
    pts = [(x * K, y * K) for x, y in pts]
    d.polygon(pts, fill=color)
    d.line(pts + pts[:2], fill=color, width=grosor * K, joint="curve")
P = [(9, 9), (22, 14), (35, 9), (22, 28)]
flecha(P, 9, (30, 16, 40, 255))
flecha(P, 3, (255, 255, 255, 255))
sal = Path(__file__).resolve().parent.parent.parent / "assets/sprites/Jugador/FlechaRed/FlechaRed_Flecha_01.png"
sal.parent.mkdir(parents=True, exist_ok=True)
im.resize((44, 36), Image.LANCZOS).save(sal)
