"""Tic de la cuenta atras al elegir carta en cooperativo (sfx_cuenta_tic). Uso: python Herramientas/audio/generar_sfx_cuenta.py assets/sfx"""
exec(open('Herramientas/audio/generar_sfx_equipar.py').read().split('# Equipar:')[0])
save('sfx_cuenta_tic', mezclar(int(SR * .16), [(campana(880, .15, 42), 0, 1), (campana(1760, .06, 90), 0, .35)]), .5)
