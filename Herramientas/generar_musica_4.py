# Musica del Bosque v4: "bosque magico" estilo jazz de los anos 30 (swing con clarinete, celesta, arpa y escobillas).
# Reutiliza los instrumentos de generar_musica_3.py (solo su parte de definiciones, antes de "# --- BOSQUE").
# Uso (desde Herramientas/): python generar_musica_4.py  -> ../assets/musica/MusicaNivelBosque.ogg
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'generar_musica_3.py'), encoding='utf-8').read().split('# --- BOSQUE')[0])
DOR = [0, 2, 3, 5, 7, 9, 10]  # re dorico: misterioso pero luminoso
prog = ['Dm', 'Dm', 'Gdom', 'Gdom', 'Dm', 'Bbmaj', 'Edim', 'Adom',
        'Dm', 'Dm', 'Gdom', 'Gdom', 'Bbmaj', 'Adom', 'Dm', 'Dm',
        'Fmaj', 'Fmaj', 'Cdom', 'Cdom', 'Bbmaj', 'Gm6', 'Esus', 'Adom',
        'Dm', 'Dm', 'Gdom', 'Gdom', 'Bbmaj', 'Adom', 'Dm', 'Adom']
mA = [[(4, 0, 1), (5, 1, 1), (7, 2, 2), (5, 4, 1), (4, 5, 1), (2, 6, 2)], [(0, 0, 3), (None, 3, 1), (2, 4, 1), (4, 5, 3)],
      [(6, 0, 2), (5, 2, 1), (4, 3, 1), (3, 4, 2), (1, 6, 2)], [(2, 0, 6)]]
mB = [[(7, 0, 1), (9, 1, 1), (11, 2, 2), (9, 4, 2), (7, 6, 2)], [(8, 0, 4), (7, 4, 4)],
      [(5, 0, 1), (6, 1, 1), (7, 2, 1), (9, 3, 1), (7, 4, 4)], [(4, 0, 2), (3, 2, 2), (1, 4, 4)]]
T = mk(150, 32, 33); B = T.spb
for bar in range(32):
    names = prog[bar].split(); r, iv = chord(names[0]); t0 = bar * 4 * B
    for beat in range(4):  # contrabajo + escobillas + charles suave
        b0 = bassnote(r); note = [b0, b0 + iv[2], b0 + 12, b0 + iv[2]][beat]
        T.put(upright(n2f(note), B * 0.8), t0 + beat * B, g=0.8)
        T.put(brush(0.16 if beat % 2 else 0.1), t0 + beat * B, g=1)
        if beat % 2: T.put(hat(0.04, 0.07), t0 + (beat + 2 / 3) * B, g=1)
    # arpa: arpegio ascendente en tresillos cada compas
    for k in range(6):
        m = 50 + (r - 50) % 12 + [0, iv[1], iv[2], 12, 12 + iv[1], 12 + iv[2]][k]
        T.put(epiano(n2f(m), 0.9), t0 + k * (2 / 3) * B, wet=0.35, g=0.18)
    # celesta: destellos en contratiempo (bosque magico)
    for pos in ((1 + 2 / 3), (3 + 2 / 3)):
        m = 79 + (r + iv[rng.integers(1, 4)] - 79) % 12
        T.put(bell(n2f(m), 1.4), t0 + pos * B, wet=0.5, g=0.16)
    T.put(pad(n2f(57 + (r - 57) % 12), 4 * B), t0, wet=0.5, g=0.12)
    mot = (mB if 16 <= bar < 24 else mA)[bar % 4]
    lead = clar if bar < 16 or bar >= 24 else (lambda f, d: brassv(f, d, False, 0.22))  # puente con trompeta con sordina
    for (d, e, l) in mot:
        if d is None: continue
        m = deg(r, iv, DOR, d, 62); tp = (bar * 4 + e // 2 + (2 / 3 if e % 2 else 0)) * B
        T.put(lead(n2f(m), max(0.1, l * 0.5 * B * 0.95)), tp, wet=0.3, g=0.5)
    if bar % 8 == 0: T.put(crash(0.18), t0, wet=0.3, g=1)
    if bar % 8 == 7:
        for k in range(4): T.put(bell(n2f(86 - 3 * k), 0.8), t0 + (2 + k / 2) * B, wet=0.5, g=0.12)  # cascada de campanitas
finish2(T, '../assets/musica/MusicaNivelBosque', peak=0.42, drive=1.3, rev=1.1)
