# SFX suaves: disparos por patron, ticks de quemadura/veneno y giro de Hojas de Hades. Uso: python3 generar_sfx_disparos.py <carpeta_salida>
import numpy as np, wave, sys
SR=44100; rng=np.random.default_rng(7); out=sys.argv[1]
t=lambda d:np.arange(int(SR*d))/SR
def env(n,a=0.004,sh=5): e=np.exp(-sh*np.arange(n)/n); k=int(SR*a); e[:k]*=np.linspace(0,1,k) if k else 1; return e
def lp(x,a):
    y=np.zeros_like(x)
    for i in range(1,len(x)): y[i]=y[i-1]+a*(x[i]-y[i-1])
    return y
def noise(d): return rng.uniform(-1,1,int(SR*d))
def sweep(f0,f1,d): tt=t(d); f=f0*(f1/f0)**(tt/d); return np.sin(2*np.pi*np.cumsum(f)/SR)
def save(name,x,peak=0.5):
    x=x/max(1e-9,np.abs(x).max())*peak; x[-int(SR*0.005):]*=np.linspace(1,0,int(SR*0.005))
    w=wave.open(f'{out}/{name}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def pad(x,n): return np.pad(x,(0,max(0,n-len(x))))[:n]
# Todo suave: senos con ataque redondeado y filtro paso bajo, sin ruido agudo.
def soft(x,a=0.012):
    k=int(SR*a); x=x.copy(); x[:k]*=np.linspace(0,1,k)**2; return x
# Salva prismatica: dos notas redondas
d=0.2; n=int(SR*d); x=np.zeros(n)
for f,o,g in ((784,0,1),(1175,0.05,0.6)):
    s0=int(SR*o); tt=np.arange(n-s0)/SR; x[s0:]+=np.sin(2*np.pi*f*tt)*np.exp(-20*tt)*g
save('sfx_disparo_salva',lp(soft(x),0.35),0.3)
# Dispersion nuclear: golpe grave y redondo, sin ruido
d=0.22; tt=t(d); x=np.sin(2*np.pi*np.cumsum(150*(0.6**(tt/d)))/SR)*np.exp(-12*tt)
save('sfx_disparo_dispersion',lp(soft(x,0.01),0.3),0.3)
# Perseguidor: nota suave ascendente
d=0.18; tt=t(d); x=np.sin(2*np.pi*np.cumsum(420*(1.5**(tt/d)))/SR)*np.sin(np.pi*tt/d)**1.2
save('sfx_disparo_perseguidor',lp(x,0.35),0.28)
# Quemadura: brasa muy tenue
d=0.14; k=int(SR*d); tt=t(d); x=lp(noise(d),0.12)*np.exp(-22*tt)
save('sfx_quemadura_tick',soft(x,0.008),0.2)
# Veneno: burbuja redonda
d=0.12; tt=t(d); x=np.sin(2*np.pi*np.cumsum(380+300*(tt/d)**2)/SR)*np.sin(np.pi*tt/d)**1.5
save('sfx_veneno_tick',x,0.22)
# Giro de hojas: soplo grave y lento
d=0.9; tt=t(d); x=lp(lp(noise(d),0.05),0.05)*np.sin(np.pi*tt/d)**2
save('sfx_hojas_giro',x,0.25)
# Golpe de esfera ignea: "tink" calido corto
d=0.16; tt=t(d); x=(np.sin(2*np.pi*620*tt)+0.4*np.sin(2*np.pi*930*tt))*np.exp(-24*tt)
save('sfx_esfera_golpe',lp(soft(x,0.006),0.4),0.3)
print('ok')
