"""Genera los iconos redondos de los dialogos (objeto DialogoIcono, una animacion por personaje).

Personaje nuevo: anade una linea a RETRATOS (sprite de origen y recorte cuadrado x, y, lado en pixeles
del sprite; None = todo el sprite), ejecuta el script y anade la animacion con el mismo nombre al objeto
y la entrada en Datos.Dialogos.Personajes.
Uso: python Herramientas/generar_iconos_dialogo.py
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "assets/sprites/DialogoIcono"
LADO, ANILLO, SS = 192, 10, 4  # tamano final, grosor del anillo y supermuestreo del circulo
RETRATOS = {
    # nombre: (recurso de imagen, recorte, color del anillo, fondo)
    "Jugador": ("Jugador_Idle_01.png", (37, 47, 118), (255, 150, 40), (70, 30, 45)),
    "BroteGuardian": ("BroteGuardian_Reposo_01.png", None, (40, 220, 220), (24, 40, 62)),
    "TroncoAeronautico": ("TroncoAeronautico_Idle_01.png", (54, 34, 148), (190, 110, 255), (92, 70, 140)),
}


def disco(radio, color):
    m = Image.new("L", (LADO * SS, LADO * SS), 0)
    c = LADO * SS / 2
    ImageDraw.Draw(m).ellipse([c - radio * SS, c - radio * SS, c + radio * SS, c + radio * SS], fill=255)
    capa = Image.new("RGBA", (LADO, LADO), color + (0,))
    capa.putalpha(m.resize((LADO, LADO), Image.LANCZOS))
    return capa


def retrato(archivo, recorte, anillo, fondo):
    im = Image.open(archivo).convert("RGBA")
    if recorte:
        x, y, lado = recorte
        im = im.crop((x, y, x + lado, y + lado))
    else:
        im = im.crop(im.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox())
    interior = LADO - 2 * ANILLO
    hueco = interior if recorte else round(interior * 0.8)
    esc = hueco / max(im.size)
    im = im.resize((max(1, round(im.width * esc)), max(1, round(im.height * esc))), Image.NEAREST)
    dentro = disco(LADO / 2 - ANILLO, fondo)
    mascara = dentro.getchannel("A")
    luz = Image.new("RGBA", dentro.size, anillo + (0,))  # halo del color del anillo detras del personaje
    luz.putalpha(Image.radial_gradient("L").resize(dentro.size).point(lambda v: max(0, 150 - v)))
    dentro.alpha_composite(luz)
    dentro.alpha_composite(im, ((LADO - im.width) // 2, (LADO - im.height) // 2))
    dentro.putalpha(mascara)
    sal = disco(LADO / 2, (24, 14, 32))
    sal.alpha_composite(disco(LADO / 2 - 3, anillo))
    sal.alpha_composite(disco(LADO / 2 - ANILLO + 2, (24, 14, 32)))
    sal.alpha_composite(dentro)
    return sal


if __name__ == "__main__":
    proyecto = json.loads((RAIZ / "Astraflare.json").read_text(encoding="utf-8"))
    archivos = {r["name"]: r["file"] for r in proyecto["resources"]["resources"]}
    SALIDA.mkdir(parents=True, exist_ok=True)
    for nombre, (recurso, *resto) in RETRATOS.items():
        retrato(RAIZ / archivos.get(recurso, f"assets/sprites/BroteGuardian/{recurso}"), *resto).save(SALIDA / f"Dialogo_{nombre}.png")
        print("Dialogo_%s.png" % nombre)
