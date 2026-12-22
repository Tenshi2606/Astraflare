"""Arte del cuadro de dialogo (nueve cortes): DialogoPanel.png (margenes 32) y DialogoPlaca.png (margenes 30).
Uso: python Herramientas/generar_ui_dialogo.py
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

SALIDA = Path(__file__).resolve().parent.parent / "assets/sprites/DialogoUI"
SS = 4


def caja(ancho, alto, radio, arriba, abajo, borde=(255, 196, 92), sombra=(20, 10, 34)):
    def mascara(m):
        im = Image.new("L", (ancho * SS, alto * SS), 0)
        ImageDraw.Draw(im).rounded_rectangle([m * SS, m * SS, (ancho - m) * SS - 1, (alto - m) * SS - 1], max(1, radio - m) * SS, fill=255)
        return im.resize((ancho, alto), Image.LANCZOS)
    k = np.linspace(0, 1, alto)[:, None, None]
    grad = (np.array(arriba) * (1 - k) + np.array(abajo) * k).repeat(ancho, 1).astype("uint8")
    sal = Image.new("RGBA", (ancho, alto))
    for m, color in ((0, sombra), (3, borde), (8, sombra), (11, (96, 70, 138))):
        sal.paste(Image.new("RGBA", sal.size, color + (255,)), (0, 0), mascara(m))
    sal.paste(Image.fromarray(grad).convert("RGBA"), (0, 0), mascara(13))
    return sal


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    caja(96, 96, 28, (58, 36, 92), (28, 18, 52)).save(SALIDA / "DialogoPanel.png")
    caja(96, 68, 30, (92, 52, 112), (50, 28, 78)).save(SALIDA / "DialogoPlaca.png")
    print("ok")
