"""Genera las cartas de mejora sin arte propio (ReaccionCadena, InstintoLetal) a partir de
'CartaMejora_Cadencia_01.png' (marco) + glifo del icono HUD en assets/iconos_mejoras. Placeholder coherente
hasta que exista arte final. Uso: python Herramientas/generar_cartas_faltantes.py (desde la raiz)."""
from PIL import Image
CARTA_DIR = 'assets/sprites/CartaMejora/'
BASE, FONDO = 'CartaMejora_Cadencia_01.png', (90, 83, 83, 255)
CARTAS = {'CartaMejora_ReaccionCadena_01.png': 'icono_ReaccionCadena.png', 'CartaMejora_NucleoReforzado_01.png': 'icono_NucleoReforzado.png'}
for salida, icono in CARTAS.items():
    c = Image.open(CARTA_DIR + BASE).convert('RGBA'); px = c.load()
    for y in range(12, 167):            # borra el dibujo blanco/gris del panel del icono, respeta el marco dorado
        for x in range(12, 189):
            r, g, b, a = px[x, y]
            if abs(r - g) < 12 and abs(g - b) < 12 and r >= 120: px[x, y] = FONDO
    ic = Image.open('assets/iconos_mejoras/' + icono).convert('RGBA')
    gl = Image.new('RGBA', ic.size, (0, 0, 0, 0)); gp, ip = gl.load(), ic.load()
    for y in range(ic.height):          # glifo crema -> blanco, solo dentro del cuadro azul
        for x in range(10, ic.width - 10):
            r, g, b, a = ip[x, y]
            if 10 <= y < ic.height - 10 and r > 180 and g > 170 and b > 110 and a > 0: gp[x, y] = (255, 255, 255, 255)
    gl = gl.crop(gl.getbbox()); gl = gl.resize((gl.width * 2, gl.height * 2), Image.NEAREST)
    c.alpha_composite(gl, (100 - gl.width // 2, 89 - gl.height // 2))
    c.save(CARTA_DIR + salida); print('ok', salida, gl.size)
