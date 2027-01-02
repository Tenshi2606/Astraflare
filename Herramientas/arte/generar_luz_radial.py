"""Textura de VFX_LuzUniversal: degradado radial blanco (1 - r)^2, igual que el sombreador de luz de GDevelop.
Es tecnica (no es arte): el color y el tamano los pone Sistema_ReferenciasJs (lucesSeguir) por instancia.
Uso (desde la raiz del proyecto): python3 Herramientas/arte/generar_luz_radial.py
"""
import os
from PIL import Image

N = 256
RUTA = 'assets/sprites/Efectos/VFX_LuzUniversal/VFX_LuzUniversal_00.png'

img = Image.new('RGBA', (N, N))
c = N / 2
img.putdata([(255, 255, 255, round(255 * max(0.0, 1 - ((x + .5 - c) ** 2 + (y + .5 - c) ** 2) ** .5 / c) ** 2))
             for y in range(N) for x in range(N)])
os.makedirs(os.path.dirname(RUTA), exist_ok=True)
img.save(RUTA)
