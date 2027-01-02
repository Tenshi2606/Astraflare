#!/usr/bin/env python3
"""Marco de ventanas y fondo de la pantalla de resultados, a partir de Pausa2.png (placeholder)."""
from PIL import Image, ImageDraw
ORIGEN = "assets/sprites/Interfaz/Comunes/Pausa2.png"
DESTINO = "assets/sprites/Interfaz/Comunes/"
base = Image.open(ORIGEN).convert("RGBA")
ESQ = 14  # px de la esquina ornamentada en el original


def marco(w, h, f):
    """Nine-slice de Pausa2: las esquinas se amplian x f sin deformarse."""
    bw, bh = base.size
    out = Image.new("RGBA", (w, h))
    xs, xd = [0, ESQ, bw - ESQ, bw], [0, ESQ * f, w - ESQ * f, w]
    ys, yd = [0, ESQ, bh - ESQ, bh], [0, ESQ * f, h - ESQ * f, h]
    for i in range(3):
        for j in range(3):
            trozo = base.crop((xs[i], ys[j], xs[i + 1], ys[j + 1]))
            out.paste(trozo.resize((xd[i + 1] - xd[i], yd[j + 1] - yd[j]), Image.NEAREST), (xd[i], yd[j]))
    return out


marco(63 * 7, 112 * 7, 7).save(DESTINO + "Marco_Panel.png")

fondo = marco(720, 1280, 6)
d = ImageDraw.Draw(fondo)
ORO, CAJA = (214, 190, 84, 255), (28, 28, 34, 255)


def caja(x0, y0, x1, y1):
    d.rounded_rectangle((x0, y0, x1, y1), 14, fill=CAJA, outline=ORO, width=3)


caja(90, 62, 630, 178)                    # titulo
for x in (50, 370):
    for y in (212, 336):
        caja(x, y, x + 300, y + 108)      # tiempo, enemigos, dano causado y recibido
caja(50, 682, 670, 892)                   # rendimiento
caja(50, 910, 670, 1070)                  # recompensas
for y in (466, 664):                      # separadores de la zona de mejoras
    d.line((110, y, 610, y), fill=ORO, width=2)
fondo.save(DESTINO + "Panel_Resultados.png")
assert Image.open(DESTINO + "Panel_Resultados.png").size == (720, 1280)
