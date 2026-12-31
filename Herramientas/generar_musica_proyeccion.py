"""Cancion de la Carta de amor: parodia original de rock de garaje cantada por un gato (melodia y letra propias, sin muestras).
Dura lo mismo que el rayo: el acorde final cae en FIN = Datos.Musica.Especiales.DB.Proyeccion.Duracion y se corta con el.
Uso: python3 Herramientas/generar_musica_proyeccion.py   (necesita numpy, scipy y ffmpeg)"""
import os, subprocess
import numpy as np
from scipy.signal import butter, sosfilt
SR, NEGRA = 44100, 0.5                      # 120 pulsos por minuto
FIN, COLA = 16 * NEGRA, 0.35                # 4 compases exactos; COLA = resonancia tras el corte
rng = np.random.default_rng(84)
N = int((FIN + COLA) * SR)
izq, der = np.zeros(N), np.zeros(N)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
filtro = lambda x, f, tipo, orden=2: sosfilt(butter(orden, f, tipo, fs=SR, output="sos"), x)

def pon(x, t, g=1.0, pan=0.0):
    a = int(t * SR); x = x[:max(0, N - a)]
    izq[a:a + len(x)] += x * g * (1 - max(0, pan)); der[a:a + len(x)] += x * g * (1 + min(0, pan))
def env(n, at, sue):
    t = np.arange(n) / SR
    return np.minimum(1, t / at) * np.clip((n / SR - t) / sue, 0, 1)
def sierra(f, n, det=0.0):
    fase = np.cumsum(np.full(n, f * (1 + det))) / SR + rng.random()
    return sum(np.sin(2 * np.pi * k * fase) / k for k in range(1, int(min(28, 9000 / f)) + 1))
def guitarra(raiz, dur, seca=False):
    """Quinta con octava, tres capas desafinadas y saturacion."""
    n = int(dur * SR); x = np.zeros(n)
    for m, g in ((raiz, 1), (raiz + 7, 0.8), (raiz + 12, 0.6)):
        for d in (-0.003, 0.003): x += g * sierra(hz(m), n, d)
    t = np.arange(n) / SR
    x = np.tanh(x * 1.6 * np.exp(-(9 if seca else 1.2) * t))
    return filtro(filtro(x, 4200, "low"), 110, "high") * env(n, 0.004, 0.03)
def bajo(m, dur):
    n = int(dur * SR)
    return np.tanh(filtro(sierra(hz(m), n), 700, "low") * 1.4) * env(n, 0.005, 0.03)
def bombo():
    t = np.arange(int(0.25 * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-38 * t)) / SR) * np.exp(-13 * t)
def caja():
    t = np.arange(int(0.22 * SR)) / SR
    return (filtro(rng.normal(size=len(t)), 1500, "high") * 0.45 + np.sin(2 * np.pi * 190 * t) * 0.7) * np.exp(-19 * t)
def plato(dur, cae):
    t = np.arange(int(dur * SR)) / SR
    return filtro(rng.normal(size=len(t)), 6500, "high") * np.exp(-cae * t) * 0.5
# Voz de gato: armonicos con tres formantes que se mueven por la silaba. "mi-AU" = i > a > u.
VOCAL = {"m": (280, 1100, 2300, .25), "i": (330, 2400, 3100, .9), "e": (520, 1950, 2700, 1), "a": (850, 1350, 2700, 1), "o": (520, 950, 2600, 1), "u": (360, 800, 2400, .8)}
def voz(silaba, m0, dur, m1=None):
    n = int(dur * SR); t = np.arange(n) / SR; u = t / dur
    nota = m0 + ((m1 if m1 is not None else m0) - m0) * np.clip((u - .55) / .35, 0, 1) - 2.5 * np.exp(-28 * t)
    f0 = hz(nota) * (1 + 0.014 * np.sin(2 * np.pi * 6 * t) * np.clip((t - .14) / .15, 0, 1))
    puntos = np.linspace(0, .8, len(silaba)) if len(silaba) > 1 else [0]
    F = [np.interp(u, puntos, [VOCAL[c][k] * 1.12 for c in silaba]) for k in range(4)]
    gan = np.interp(u, puntos, [VOCAL[c][3] for c in silaba])
    fase = np.cumsum(f0) / SR; x = np.zeros(n)
    for k in range(1, 26):
        f = k * f0
        amp = sum(g / (1 + ((f - F[j]) / b) ** 2) for j, (g, b) in enumerate(((1, 130), (.8, 170), (.35, 260))))
        x += np.sin(2 * np.pi * k * fase) * (amp + .015) * (f < 9000) / k ** .35
    x += filtro(rng.normal(size=n), [2500, 7000], "band") * .04
    return np.tanh(x * gan * 1.3) * env(n, .018, .05)

P = NEGRA
# Compas 1-3 en Re mayor (Re, Sol, Si menor, La) y remate en el 4. La guitarra entra con el rayo (0,5 s).
ACORDES = [(1, 1, 38), (2, 2, 43), (4, 2, 35), (6, 2, 45), (8, 2, 38), (10, 2, 43), (12, 1, 40), (13, 1, 45)]
for ini, largo, raiz in ACORDES:
    for i in range(largo * 2):
        t = (ini + i / 2) * P
        pon(guitarra(raiz + 12, P / 2 * .92, seca=i % 2 == 1), t, .22, -.55); pon(guitarra(raiz + 12, P / 2 * .92, seca=i % 2 == 1), t + .011, .22, .55)
        pon(bajo(raiz if raiz > 36 else raiz + 12, P / 2 * .9), t, .34)
for b in range(1, 14):
    pon(bombo(), b * P, .95 if b % 2 == 0 or b == 1 else .0)
    if b % 2 == 1 and b > 1: pon(caja(), b * P, .8)
    if b % 4 == 2: pon(bombo(), (b + 1.5) * P, .7)
    for h in (0, .5): pon(plato(.07, 45), (b + h) * P, .28, .3)
pon(plato(1.6, 3), P, .55, -.2); pon(plato(1.4, 3.2), 8 * P, .5, .2)
# Carga de los ojos: barrido que sube hasta el primer golpe.
t = np.arange(int(P * SR)) / SR
pon(np.sin(2 * np.pi * np.cumsum(180 + 1500 * (t / P) ** 2.2) / SR) * (t / P) ** 1.3 + filtro(rng.normal(size=len(t)), 3000, "high") * (t / P) ** 3 * .3, 0, .38)
# "¡Miau! me pro-yec-to, / miau, miau, a tu co-ra-zón / me pro-yec-to... ¡miAU!" (melodia propia)
MELODIA = [("miau", 74, 1, 1.0, 69), ("me", 66, 2, .5), ("o", 69, 2.5, .5), ("e", 74, 3, .75), ("o", 73, 3.75, 1.1, 71),
           ("miau", 71, 5, .5), ("miau", 74, 5.5, .5), ("a", 73, 6, .5), ("u", 71, 6.5, .5), ("o", 69, 7, .33), ("a", 71, 7.33, .33), ("o", 73, 7.66, .34),
           ("me", 74, 8, .5), ("o", 74, 8.5, .5), ("e", 78, 9, .9), ("o", 76, 9.9, 1.0, 74),
           ("miau", 71, 11, .5), ("miau", 74, 11.5, .5), ("iau", 76, 12, 1, 74), ("iau", 73, 13, .95, 76)]
for s, m, b, d, *fin in MELODIA:
    x = voz(s, m, d * P * .96, fin[0] if fin else None); pon(x, b * P, .52); pon(x, b * P + .013, .12, -.6); pon(x, b * P + .021, .12, .6)
# Remate: tres golpes y acorde final; todo se apaga con el rayo en FIN.
for b, d in ((14, .3), (14.5, .3), (15, 1.0)):
    g = guitarra(50, d * P if b < 15 else P + COLA)
    pon(g, b * P, .36, -.5); pon(guitarra(50, len(g) / SR), b * P, .36, .5); pon(bajo(38, len(g) / SR), b * P, .4); pon(bombo(), b * P, 1); pon(caja(), b * P, .7)
pon(plato(P + COLA, 2.5), 15 * P, .6); pon(voz("miau", 78, P, 74), 15 * P, .6)

mezcla = np.stack([izq, der], 1)
corte = np.clip((FIN + COLA - np.arange(N) / SR) / COLA, 0, 1) ** 2.2
mezcla *= corte[:, None]
mezcla = np.tanh(mezcla / np.abs(mezcla).max() * 1.7) * .89
destino = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "musica", "MusicaProyeccion.ogg")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "libvorbis", "-q:a", "4", destino], input=mezcla.astype("<f4").tobytes(), check=True)
print("%.2f s, %d kB" % (N / SR, os.path.getsize(destino) // 1024))
