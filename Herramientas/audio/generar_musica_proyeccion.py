"""Cancion de la Carta de amor: parodia original en estilo balada de rock retro (compas ternario, Do mayor) cantada por un gato. Melodia, acompanamiento y letra propios, sin muestras.
Dura lo mismo que el rayo: el acorde final cae en FIN = Datos.Musica.Especiales.DB.Proyeccion.Duracion y se corta con el.
Uso: python3 Herramientas/audio/generar_musica_proyeccion.py   (necesita numpy, scipy y ffmpeg)"""
import os, subprocess
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt
SR, CORCHEA = 44100, 0.3                    # 200 corcheas por minuto, en grupos de tres
FIN, COLA = 28 * CORCHEA, 0.35              # 8,4 s; COLA = resonancia tras el corte
rng = np.random.default_rng(85)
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

# Compas de 12/8 en Do mayor: C = una corchea (0,3 s). Balada de rock de los 60: tresillos, tremolo, organo, coros y mucha sala.
C = CORCHEA
def cuerda(m, dur):
    """Guitarra limpia con tremolo de amplificador."""
    n = int(dur * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * hz(m) * k * t) * np.exp(-(1.6 + .9 * k) * t) / k ** 1.1 for k in range(1, 12))
    return x * (1 - .35 * (.5 + .5 * np.sin(2 * np.pi * 6.6 * t))) * env(n, .003, .05)
def organo(m, dur, sube=.06):
    n = int(dur * SR); t = np.arange(n) / SR; giro = 1 + .0035 * np.sin(2 * np.pi * 6.2 * t)
    fase = np.cumsum(hz(m) * giro) / SR
    return sum(g * np.sin(2 * np.pi * k * fase) for k, g in ((.5, .5), (1, 1), (2, .6), (3, .35), (4, .2))) * env(n, sube, .08)
# Acordes: (corchea de inicio, corcheas, bajo, notas). Do, La menor, Fa, Fa menor, Sol y Do final.
ACORDES = [(2, 6, 36, (60, 64, 67)), (8, 6, 33, (60, 64, 69)), (14, 3, 41, (60, 65, 69)), (17, 3, 41, (60, 65, 68)), (20, 3, 43, (59, 65, 67)), (23, 5, 36, (60, 64, 67))]
for ini, largo, raiz, notas in ACORDES:
    fin = ini == 23; dur = (largo * C + COLA) if fin else largo * C
    r = raiz + 12 if raiz < 40 else raiz
    for i in range(0, largo, 3): pon(bajo(raiz, min(3 * C, dur - i * C) * (.95 if not fin else 1)), (ini + i) * C, .42)
    if fin: pon(bajo(raiz, dur), ini * C, .2)
    for j, m in enumerate(notas): pon(organo(m, dur), ini * C, .075, -.35 + .35 * j)
    pon(guitarra(r, dur), ini * C, .15, -.6); pon(guitarra(r, dur), ini * C + .012, .15, .6)
    arpegio = (notas[0], notas[1], notas[2], notas[0] + 12, notas[2], notas[1])
    for i in range(largo if not fin else 1):
        pon(cuerda(arpegio[i % 6], 3 * C), (ini + i) * C, .3, .25)
    if fin:
        for i, m in enumerate((60, 64, 67, 72, 76)): pon(cuerda(m, dur - i * .045), ini * C + i * .045, .3, .25)
    for m in notas:                                                    # coro de "u"/"a" detras
        x = voz("u" if ini < 14 else "a", m + (12 if m < 62 else 0), dur); pon(x, ini * C, .07, -.7); pon(x, ini * C + .017, .07, .7)
# Bateria: bombo en 1, caja en el segundo pulso de tres, platillo en cada corchea y redoble antes del remate.
for i in range(2, 23):
    b = (i - 2) % 6
    if b == 0 or b == 5: pon(bombo(), i * C, 1 if b == 0 else .55)
    if b == 3: pon(caja(), i * C, .95)
    pon(plato(.12, 24), i * C, .3 if b % 3 == 0 else .17, .35)
for i, v in ((0, .45), (.5, .35), (1, .7), (1.5, .8), (20, .6), (21, .7), (21.5, .6), (22, .8), (22.33, .8), (22.66, .9)): pon(caja(), i * C, v, .15)
for i, g in ((2, .6), (14, .5), (23, .75)): pon(plato(1.8, 2.6), i * C, g, -.2); pon(bombo(), i * C, 1)
# Los ojos se cargan en la anacrusa.
t = np.arange(int(2 * C * SR)) / SR; q = t / t[-1]
pon(np.sin(2 * np.pi * np.cumsum(160 + 1300 * q ** 2.2) / SR) * q ** 1.5, 0, .22)
# "Mi-AAAU... me pro-yec-to, / miAAAU, miau, por ti / miAAAU": melodia y letra propias, con notas largas y vibrato de cantante de balada.
MELODIA = [("o", 67, 1, .9), ("iau", 72, 2, 4.6, 71), ("e", 67, 7, .9), ("o", 69, 8, 1.4), ("e", 72, 9.5, 1.4), ("o", 76, 11, 2.7, 74),
           ("miau", 77, 14, 2.8, 76), ("iau", 80, 17, 1.8, 79), ("o", 77, 19, .9), ("i", 74, 20, 1.4), ("iau", 71, 21.5, 1.4, 74), ("iau", 79, 23, 5, 76)]
for s, m, b, d, *fin in MELODIA:
    x = voz(s, m, d * C * .98, fin[0] if fin else None); pon(x, b * C, .5); pon(x, b * C + .014, .11, -.6); pon(x, b * C + .023, .11, .6)
# Sala: reverberacion por convolucion, distinta en cada lado.
def sala(x):
    n = int(1.5 * SR); r = filtro(filtro(rng.normal(size=n), 5200, "low"), 260, "high") * np.exp(-3.6 * np.arange(n) / SR)
    return x + fftconvolve(x, r / np.sqrt((r ** 2).sum()))[:N] * .3
izq, der = sala(izq), sala(der)

mezcla = np.stack([izq, der], 1)
corte = np.clip((FIN + COLA - np.arange(N) / SR) / COLA, 0, 1) ** 2.2
mezcla *= corte[:, None]
mezcla = np.tanh(mezcla / np.abs(mezcla).max() * 1.7) * .89
destino = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "musica", "MusicaProyeccion.ogg")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "libvorbis", "-q:a", "4", destino], input=mezcla.astype("<f4").tobytes(), check=True)
print("%.2f s, %d kB" % (N / SR, os.path.getsize(destino) // 1024))
