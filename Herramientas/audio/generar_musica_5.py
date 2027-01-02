# Musica del Bosque v5: aventura salvaje. Swing a 168 en Re menor (tono del Tronco Aeronautico), tambores de selva como los del
# Brote, marimba de madera, metales con sordina y clarinete. 48 compases, bucle sin corte. Uso: cd Herramientas/audio; python3 generar_musica_5.py
exec(open('generar_musica_3.py').read().split('# --- BOSQUE')[0])
NOTA = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def midi(s): return NOTA[s[0]] + s.count('#') - s.count('b') + 12 * (int(s[-1]) + 1)
def frase(txt):
    """'A4 0 1, D5 1 2 | ...' = nota, corchea del compas (0-7), duracion en corcheas; | separa compases."""
    return [[(midi(n), int(e), int(l)) for n, e, l in (x.split() for x in c.split(',') if x.strip())] for c in txt.split('|')]
TEMA = frase('A4 0 1, D5 1 2, F5 3 1, E5 4 1, D5 5 1, A4 6 2 | C5 0 1, D5 1 3, D5 6 1, F5 7 1 | G5 0 3, F5 3 1, D5 4 2, Bb4 6 2 | C#5 0 1, E5 1 3, A4 6 1, C#5 7 1 |'
             'D5 0 1, F5 1 2, A5 3 1, G5 4 1, F5 5 1, D5 6 2 | Ab5 0 3, F5 3 1, D5 4 2, F5 6 2 | G5 0 1, Bb5 1 2, A5 3 1, G5 4 1, E5 5 1, C#5 6 1, E5 7 1 | D5 0 4')
PUENTE = frase('C5 0 3, F5 3 5 | G5 0 3, E5 3 5 | A5 0 3, G5 3 1, F5 4 4 | F#5 0 2, A5 2 2, C6 4 4 | Bb5 0 3, A5 3 1, G5 4 4 | Db6 0 3, Bb5 3 1, F5 4 4 | A5 0 3, C6 3 5 | C#6 0 2, A5 2 2, E5 4 2, C#5 6 2')
GRUNIDO = frase('D3 0 2, F3 2 1, G3 3 1, Ab3 4 1, G3 5 1, F3 6 2 | D3 0 3 | D3 0 2, F3 2 1, G3 3 1, Ab3 4 1, A3 5 3 | C4 0 1, Ab3 1 1, G3 2 1, F3 3 1, D3 4 3')
RESPUESTA = frase(' | A5 3 1, C6 4 1, D6 5 1, C6 6 1, Ab5 7 1 | | D5 0 0 ')
RESPUESTA[3] = frase('G5 5 1, A5 6 1, C6 7 1')[0]
C_TEMA = 'Dm Dm Gm A7 Dm Bb7 Gm Dm'.split(); C_PUENTE = 'F C7 F D7 Gm Bbm F A7'.split(); C_VAMP = 'Dm Dm Dm Dm Dm Dm Gm A7'.split()
# (acordes, voces melodicas = (frase, instrumento, volumen, transporte), intensidad 0-1)
def sordina(f, d):  # trompeta con sordina "wah": gruñe y se abre
    t = tt(d); return brassv(f, d, False, 0.3) * (0.55 + 0.45 * np.sin(2 * np.pi * 6.5 * t - 1.2)) * (1 + 0.25 * np.sin(2 * np.pi * 29 * t))
def marimba(f, d=0.4):
    t = tt(d); return (np.sin(2 * np.pi * f * t) * np.exp(-9 * t) + 0.3 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-28 * t)) * env(len(t), 0.002, 0.03, 0.5) * 0.5
saxo = lambda f, d: sax(f, d, 0.3); trompeta = lambda f, d: brassv(f, d, False, 0.26)
SECC = [(C_VAMP, [(GRUNIDO, sordina, .55, 0)], .45), (C_TEMA, [(TEMA, clar, .75, 0)], .6),
        (C_TEMA, [(TEMA, trompeta, .5, 0), (TEMA, saxo, .28, -12)], .85), (C_PUENTE, [(PUENTE, saxo, .5, 0), (PUENTE, clar, .3, 12)], .7),
        (C_VAMP, [(GRUNIDO, sordina, .75, 0), (RESPUESTA, clar, .6, 0)], .9), (C_TEMA, [(TEMA, trompeta, .52, 0), (TEMA, clar, .35, 12), (TEMA, saxo, .3, -12)], 1.0)]
T = mk(168, 48, 505); B = T.spb
at = lambda bar, e: (bar * 4 + e // 2 + (2 / 3 if e % 2 else 0)) * B
TOMS = [(0, 82, 1), (1, 82, .45), (2, 110, .8), (3, 82, .5), (4, 82, .9), (5, 147, .7), (6, 110, .85), (7, 147, .55)]  # tambores de selva, corcheas con swing
MADERA = [0, 2, 1, 3, 2, 1, 3, 2]  # arpegio de marimba (indice del acorde)
acordes = [c for s in SECC for c in s[0]]
for s, (prog, voces, k) in enumerate(SECC):
    for i, nombre in enumerate(prog):
        bar = s * 8 + i; r, iv = chord(nombre); b0 = bassnote(r); sig = bassnote(chord(acordes[(bar + 1) % 48])[0])
        for beat, n in enumerate((b0, b0 + iv[2], b0 + iv[1], sig + (1 if bar % 2 else -1))):
            T.put(upright(n2f(n), B * .85), at(bar, beat * 2), g=.62)
            T.put(kik(.5), at(bar, beat * 2), g=.35 + .35 * k)
            if beat % 2: T.put(snr(.3), at(bar, beat * 2), wet=.15, g=k * .8)
            T.put(hat(.05, .1), at(bar, beat * 2 + 1), g=.5 + .5 * k)
        for e, f, v in TOMS:
            T.put(tom(f * rng.uniform(.98, 1.02), .32, .9), at(bar, e), wet=.25, g=v * (.30 if s in (0, 4) else .17))
        for e, g in enumerate(MADERA):
            T.put(marimba(n2f(60 + (r + iv[g]) % 12)), at(bar, e), wet=.2, g=.2 if e % 2 else .28)
        if k > .6 and i % 2:  # golpes de metal a contratiempo
            for e in (3, 6):
                for v in (1, 2, 3): T.put(brassv(n2f(60 + (r + iv[v]) % 12), .2, True, .2), at(bar, e), wet=.3, g=.7 * k)
        for fr, ins, g, tr in voces:
            for m, e, l in fr[i % len(fr)]: T.put(ins(n2f(m + tr), max(.12, l * .5 * B * .95)), at(bar, e), wet=.35, g=g)
        if i == 7:  # redoble de tambores hacia la seccion siguiente
            for j in range(6): T.put(tom(180 - 18 * j, .3, .9), (bar * 4 + 2 + j / 3) * B, wet=.3, g=.2 + .03 * j)
    if k > .55: T.put(crash(.2), at(s * 8, 0), wet=.2, g=k)
finish2(T, '../../assets/musica/MusicaNivelBosque', peak=.5, drive=1.15, rev=.8)
