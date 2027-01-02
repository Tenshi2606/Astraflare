# Vista previa del Bosque (menu de Escenarios) compuesta con las capas reales del nivel
# (Datos.Escenarios.DB.Bosque.Ambiente: Cielo, Arbol, Nubes, Laterales) y una escena de juego encima.
# Salida: assets/sprites/Escenarios/VistaPreviaNivel/Vista_Bosque.png (480x270, mismo tamano que la anterior).
from PIL import Image, ImageEnhance
import os
R = os.path.join(os.path.dirname(__file__), '..', '..')
def img(f): return Image.open(os.path.join(R, f)).convert('RGBA')
CAPAS = ['assets/sprites/Escenarios/Fondos/Bosque_Capa_Cielo.png', 'assets/sprites/Escenarios/Fondos/Bosque_Capa_Nubes.png', 'assets/sprites/Escenarios/Fondos/Bosque_Capa_Arboles.png', 'assets/sprites/Escenarios/Fondos/Bosque_Capa_Laterales.png']
W, H = 720, 1280
lienzo = Image.new('RGBA', (W, H), (0, 0, 0, 255))
for f in CAPAS:
    im = img(f)
    for y in range(0, H, im.height):
        for x in range(0, W, im.width):
            lienzo.alpha_composite(im, (x, y))
Y0 = 640; ALTO = W * 9 // 16  # recorte 16:9 de la zona de juego
# escena: jugador abajo, enemigos arriba (escala 2 como en el juego aprox.)
def pon(f, cx, cy, esc=2.0, rot=0):
    im = img(f); im = im.resize((int(im.width * esc), int(im.height * esc)), Image.NEAREST).rotate(rot, expand=True)
    lienzo.alpha_composite(im, (int(cx - im.width / 2), int(Y0 + cy - im.height / 2)))
pon('Dash5.png', 250, 80, 1.6); pon('Dash5.png', 470, 60, 1.6); pon('Dash5.png', 360, 125, 1.6)
pon('assets/sprites/Enemigos/Constelacion1/Bosque/Flor_Explosiva/Flor_Explosiva_Idle_01.png', 600, 120)
pon('assets/sprites/Jugador/Jugador_Idle_01.png', 360, 330, 1.1)
recorte = lienzo.crop((0, Y0, W, Y0 + ALTO)).resize((480, 270), Image.LANCZOS)
recorte = ImageEnhance.Color(recorte).enhance(1.15)
recorte.save(os.path.join(R, 'assets/sprites/Escenarios/VistaPreviaNivel', 'Vista_Bosque.png'))
assert recorte.size == (480, 270) and recorte.getbbox()
print('ok')
