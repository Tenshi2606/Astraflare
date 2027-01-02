# SFX que faltaban: cambio de fase de jefe, raiz que sale disparada, flor que revienta, objetivo del tutorial y ficha del Codice.
# Uso (desde la raiz): python3 Herramientas/audio/generar_sfx_6.py assets/sfx
exec(open('Herramientas/audio/generar_sfx_equipar.py', encoding='utf-8').read().split('# Equipar:')[0])
rng = np.random.default_rng(37)
t = lambda d: np.arange(int(SR * d)) / SR
def barrido(f0, f1, d): return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t(d) / d)) / SR)
def golpe(d, caida, a): return lp(rng.standard_normal(int(SR * d)), a) * np.exp(-caida * t(d)) * np.minimum(1, t(d) / .003)
# Jefe cambia de fase: rugido que baja (sierra con vibrato) sobre un golpe grave
d = 1.1; f = 130 * (.5 ** (t(d) / d)) * (1 + .05 * np.sin(2 * np.pi * 23 * t(d))); ph = 2 * np.pi * np.cumsum(f) / SR
rugido = sum(np.sin(h * ph) / h for h in range(1, 12)) * np.minimum(1, t(d) / .06) * np.exp(-2.6 * t(d))
save('sfx_jefe_fase', lp(mezclar(int(SR * 1.2), [(rugido, .04, .6), (barrido(120, 34, .7) * np.exp(-5 * t(.7)), 0, 1.1), (golpe(.9, 4, .12), 0, 2.2)]), .4), .6)
# Raiz: crujido corto de madera y latigazo de aire
crujido = mezclar(int(SR * .3), [(golpe(.03, 90, .7), k, g) for k, g in zip(np.sort(rng.uniform(0, .16, 9)), rng.uniform(.5, 1, 9))])
aire = golpe(.45, 0, .16) * np.sin(np.pi * t(.45) / .45) ** 2
save('sfx_raiz_sale', mezclar(int(SR * .6), [(crujido, 0, .8), (aire, .08, 2.4), (barrido(190, 70, .3) * np.exp(-9 * t(.3)), .05, .6)]), .5)
# Flor: "pop" elastico y petalos que tintinean
save('sfx_flor_florece', lp(mezclar(int(SR * .6), [(barrido(260, 720, .09) * np.exp(-14 * t(.09)), 0, .9), (golpe(.16, 26, .45), .06, 1.0)] +
     [(campana(fr, .35, 13), .08 + .035 * i, .28) for i, fr in enumerate((988, 1319, 1175, 1568, 1760))]), .55), .45)
# Objetivo cumplido: tres notas que suben (Re-Fa#-La) y remate
save('sfx_objetivo', lp(mezclar(int(SR * .8), [(campana(fr, .6, 8), o, g) for fr, o, g in ((587, 0, .7), (740, .08, .7), (880, .16, .8), (1175, .27, .9))]), .5), .42)
# Ficha del Codice: hoja de papel que se pasa
papel = golpe(.22, 0, .6) - golpe(.22, 0, .15)
save('sfx_ficha', papel * np.sin(np.pi * t(.22) / .22) ** 1.5 * (1 + .5 * np.sin(2 * np.pi * 31 * t(.22))), .28)
print('ok')
