# SFX del menu Habilidades: equipar (arpegio brillante que "encaja") y ya equipada (doble toque suave de confirmacion).
# Uso: python3 Herramientas/audio/generar_sfx_equipar.py assets/sfx
import numpy as np, wave, sys
SR=44100; out=sys.argv[1]
def lp(x,a):
    y=np.zeros_like(x)
    for i in range(1,len(x)): y[i]=y[i-1]+a*(x[i]-y[i-1])
    return y
def campana(f,d,dec):
    tt=np.arange(int(SR*d))/SR
    x=(np.sin(2*np.pi*f*tt)+0.35*np.sin(2*np.pi*2*f*tt)+0.12*np.sin(2*np.pi*3.01*f*tt))*np.exp(-dec*tt)
    k=int(SR*0.004); x[:k]*=np.linspace(0,1,k); return x
def mezclar(n,partes):
    x=np.zeros(n)
    for s,o,g in partes:
        i=int(SR*o); m=min(len(s),n-i); x[i:i+m]+=s[:m]*g
    return x
def save(name,x,peak):
    x=x/max(1e-9,np.abs(x).max())*peak; k=int(SR*0.01); x[-k:]*=np.linspace(1,0,k)
    w=wave.open(f'{out}/{name}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
# Equipar: "clac" grave de encaje + arpegio ascendente (Do-Mi-Sol-Do) y un brillo final
n=int(SR*0.75); tt=np.arange(int(SR*0.06))/SR
clac=np.sin(2*np.pi*np.cumsum(220*(0.5**(tt/0.06)))/SR)*np.exp(-60*tt)
x=mezclar(n,[(clac,0,0.9)]+[(campana(f,0.6,7),o,g) for f,o,g in ((523,0.03,0.7),(659,0.09,0.7),(784,0.15,0.75),(1047,0.21,0.9))]+[(campana(2093,0.4,10),0.25,0.25)])
save('sfx_equipar',lp(x,0.5),0.42)
# Ya equipada: dos notas suaves descendentes (Sol-Mi), sin brillo: confirma sin celebrar
n=int(SR*0.4)
x=mezclar(n,[(campana(784,0.3,14),0,0.7),(campana(659,0.3,14),0.09,0.6)])
save('sfx_ya_equipada',lp(x,0.35),0.3)
print('ok')
