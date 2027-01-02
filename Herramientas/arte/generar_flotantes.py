"""Reparte "Objetos flotando" en tres capas de profundidad para el fondo del selector de universos.
Lee el arte original (no lo modifica). Uso: python3 Herramientas/arte/generar_flotantes.py"""
import os
from PIL import Image

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sprites')
art = Image.open(os.path.join(RAIZ, '../../Herramientas/arte/fuentes/fondos/Objetos_Flotando.png')).convert('RGBA')
W, H = art.size
alfa = art.getchannel('A').load()
libres = {(x, y) for y in range(H) for x in range(W) if alfa[x, y]}
piezas = []
while libres:
    pila, pieza = [libres.pop()], []
    while pila:
        x, y = pila.pop()
        pieza.append((x, y))
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                q = (x + dx, y + dy)
                if q in libres:
                    libres.remove(q)
                    pila.append(q)
    piezas.append(pieza)
piezas.sort(key=len)
n = len(piezas)
# las pequenas van al fondo y las grandes delante
for nombre, grupo in (('EsquirlasLejos', piezas[:n // 2]), ('EsquirlasMedio', piezas[n // 2:n - 6]), ('EsquirlasCerca', piezas[n - 6:])):
    im = Image.new('RGBA', (W, H))
    for pieza in grupo:
        for q in pieza:
            im.putpixel(q, art.getpixel(q))
    im.save(os.path.join(RAIZ, 'Interfaz/FondoVivo', nombre + '_0.png'))
