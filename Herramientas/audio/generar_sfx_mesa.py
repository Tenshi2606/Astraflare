# SFX de la Mesa de cartas y del aviso de descubrimiento. Uso: python3 generar_sfx_mesa.py <carpeta_salida>
import numpy as np, wave, sys
SR=44100; rng=np.random.default_rng(11); out=sys.argv[1]
t=lambda d:np.arange(int(SR*d))/SR
def lp(x,a):
    y=np.zeros_like(x)
    for i in range(1,len(x)): y[i]=y[i-1]+a*(x[i]-y[i-1])
    return y
def save(name,x,peak):
    k=int(SR*0.005); x[:k]*=np.linspace(0,1,k); x[-k:]*=np.linspace(1,0,k); x=x/np.abs(x).max()*peak
    w=wave.open(f'{out}/{name}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def notas(d,lista,caida=7):
    n=int(SR*d); x=np.zeros(n)
    for f,o,g in lista:
        s=int(SR*o); tt=np.arange(n-s)/SR; x[s:]+=g*(np.sin(2*np.pi*f*tt)+0.25*np.sin(4*np.pi*f*tt))*np.exp(-caida*tt)
    return x
# Barajar: roce corto de carton
d=0.16; tt=t(d); save('sfx_carta_barajar',lp(rng.uniform(-1,1,len(tt)),0.22)*np.sin(np.pi*tt/d)**1.5,0.3)
# Voltear: roce y golpecito
d=0.24; tt=t(d); x=lp(rng.uniform(-1,1,len(tt)),0.3)*np.exp(-16*tt); s=int(SR*0.1); x[s:]+=0.6*np.sin(2*np.pi*300*tt[:len(tt)-s])*np.exp(-40*tt[:len(tt)-s]); save('sfx_carta_voltear',x,0.4)
# Tablero recogido y descubrimiento: arpegios calidos
save('sfx_mesa_abrir',lp(notas(0.8,[(392,0,1),(494,0.08,.9),(587,0.16,.9),(784,0.24,1)]),0.4),0.4)
save('sfx_descubrimiento',lp(notas(1.1,[(659,0,1),(988,0.12,.8),(1319,0.24,.7)],5),0.4),0.32)
print('ok')
