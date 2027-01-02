# Musica del Bosque de noche: los mismos temas y acordes que generar_musica_5.py, mas lento, con vibrafono y clarinete,
# tambores suaves, colchon de cuerdas y grillos. Uso: cd Herramientas/audio; python3 generar_musica_bosque_noche.py
import os
exec(open('generar_musica_5.py').read().split('T = mk(')[0])
def vibrafono(f, d):
    t = tt(d); trem = 1 + 0.22 * np.sin(2 * np.pi * 5 * t)
    return (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-7 * t)) * np.exp(-2.6 * t) * trem * env(len(t), 0.004, 0.05, 0.3) * 0.45
def colchon(f, d):
    t = tt(d); x = sum(np.sin(2 * np.pi * f * m * t) for m in (0.997, 1.003)) + 0.2 * np.sin(4 * np.pi * f * t)
    return x * np.clip(t / 0.5, 0, 1) * np.clip((d - t) / 0.5, 0, 1) * 0.12
def grillo(f=4200):
    t = tt(0.22); return np.sin(2 * np.pi * f * t) * (np.sin(2 * np.pi * 28 * t) > 0.3) * np.sin(np.pi * t / 0.22) * 0.1
def buho(f):
    t = tt(0.5); return np.sin(2 * np.pi * f * (1 - 0.06 * t) * t) * np.sin(np.pi * t / 0.5) ** 2 * 0.3
suave = lambda f, d: clar(f, d, True)
CAMBIO = {sordina: suave, trompeta: vibrafono, clar: vibrafono, saxo: saxo}
T = mk(138, 48, 505); B = T.spb
at = lambda bar, e: (bar * 4 + e // 2 + (2 / 3 if e % 2 else 0)) * B
TOMS = [(0, 82, 1), (1, 82, .45), (2, 110, .8), (3, 82, .5), (4, 82, .9), (5, 147, .7), (6, 110, .85), (7, 147, .55)]  # tambores de selva, corcheas con swing
MADERA = [0, 2, 1, 3, 2, 1, 3, 2]  # arpegio de marimba (indice del acorde)
acordes = [c for s in SECC for c in s[0]]
for s, (prog, voces, k) in enumerate(SECC):
    for i, nombre in enumerate(prog):
        bar = s * 8 + i; r, iv = chord(nombre); b0 = bassnote(r)
        for v in (0, 1, 2): T.put(colchon(n2f(48 + (r + iv[v]) % 12), B * 4.3), bar * 4 * B, wet=.5, g=.8)
        for beat, n in enumerate((b0, b0 + iv[2])):
            T.put(upright(n2f(n), B * 1.7), at(bar, beat * 4), g=.6)
            T.put(kik(.5), at(bar, beat * 4), g=.2 + .2 * k)
        for e, f, v in TOMS[::2]:
            T.put(tom(f * rng.uniform(.98, 1.02), .32, .9), at(bar, e), wet=.45, g=v * .11)
        for e in (1, 3, 5, 7): T.put(hat(.05, .1), at(bar, e), g=.18 + .2 * k)
        for e, g in enumerate(MADERA):
            if e % 2 == 0: T.put(marimba(n2f(60 + (r + iv[g]) % 12)), at(bar, e), wet=.45, g=.2)
        for fr, ins, g, tr in voces:
            for m, e, l in fr[i % len(fr)]: T.put(CAMBIO.get(ins, ins)(n2f(m + tr), max(.18, l * .5 * B * 1.1)), at(bar, e), wet=.6, g=g * (.55 if ins is saxo else .8))
        for e in ((1, 2) if bar % 2 else (5,)): T.put(grillo(4200 if bar % 4 < 2 else 3900), at(bar, e), wet=.2, g=.55)
        if bar % 8 == 7:
            T.put(buho(392), (bar * 4 + 2) * B, wet=.6, g=.5); T.put(buho(330), (bar * 4 + 3) * B, wet=.6, g=.5)
finish2(T, '../../assets/musica/MusicaNivelBosqueNoche', peak=.45, drive=1.05, rev=1.0)
os.remove('../../assets/musica/MusicaNivelBosqueNoche.wav')
