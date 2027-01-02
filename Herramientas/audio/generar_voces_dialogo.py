"""Voces de dialogo estilo dibujos/Wii: una silaba corta por vocal y por timbre (voz_<timbre>_<vocal>.wav).

Timbre nuevo = una linea en TIMBRES, ejecutar, importar los 5 WAV en GDevelop y anadir la entrada en
Datos.Dialogos.Voces. El tono, el volumen y el ritmo se ajustan alli sin regenerar nada.
Uso: python Herramientas/audio/generar_voces_dialogo.py
"""
import wave
from pathlib import Path
import numpy as np

SALIDA = Path(__file__).resolve().parent.parent.parent / "assets/sfx/voces"
FS = 22050
VOCALES = {"a": (850, 1350), "e": (520, 1950), "i": (330, 2350), "o": (520, 950), "u": (370, 800)}
TIMBRES = {  # nombre: (tono Hz, duracion s, escala de formantes, caida de tono, onda cuadrada)
    "gato": (430, 0.085, 1.25, 0.18, False),
    "arbol": (135, 0.130, 0.80, -0.12, False),
    "maquina": (230, 0.090, 1.00, 0.0, True),
}


def resonar(x, f, ancho):
    r = np.exp(-np.pi * ancho / FS)
    a1, a2 = 2 * r * np.cos(2 * np.pi * f / FS), -r * r
    y = np.zeros_like(x)
    y1 = y2 = 0.0
    for i, v in enumerate(x):
        y1, y2 = (1 - r) * v + a1 * y1 + a2 * y2, y1
        y[i] = y1
    return y


def silaba(vocal, tono, dur, escala, caida, cuadrada):
    t = np.arange(int(FS * dur)) / FS
    f = tono * (1 + caida * np.sin(np.pi * t / dur) - 0.04 * t / dur)
    fase = np.cumsum(f) / FS
    fuente = np.sign(np.sin(2 * np.pi * fase)) * 0.6 if cuadrada else 2 * (fase % 1) - 1
    f1, f2 = (v * escala for v in VOCALES[vocal])
    y = resonar(fuente, f1, 110) + 0.7 * resonar(fuente, f2, 160) + 0.04 * fuente
    env = np.minimum(1, t / 0.008) * np.minimum(1, (dur - t) / (dur * 0.45))
    y *= env
    return y / np.abs(y).max() * 0.8


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    for nombre, par in TIMBRES.items():
        for vocal in VOCALES:
            datos = (silaba(vocal, *par) * 32767).astype("<i2")
            assert len(datos) > 1000 and np.abs(datos).max() > 20000
            with wave.open(str(SALIDA / f"voz_{nombre}_{vocal}.wav"), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(FS); w.writeframes(datos.tobytes())
    print("voces:", len(TIMBRES) * len(VOCALES))
