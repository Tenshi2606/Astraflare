import numpy as np, sys
sys.path.insert(0,'.')
exec(open('gen.py').read().split("d=0.09; n=int(SR*d)")[0])   # reutiliza helpers (t, env, sweep, noise, hp, save)
def lp(x,a):
    y=np.zeros_like(x)
    for i in range(1,len(x)): y[i]=y[i-1]+a*(x[i]-y[i-1])
    return y
def pad(x,n): return np.pad(x,(0,max(0,n-len(x))))[:n]
def mix(*xs):
    n=max(len(x) for x in xs); return sum(pad(x,n) for x in xs)
def sat(x,k=2.5): return np.tanh(k*x)/np.tanh(k)
def tone(f,d,a=0.003,shape=5,h=(1,0.3,0.12)):
    tt=t(d); s=sum(w*np.sin(2*np.pi*f*(i+1)*tt) for i,w in enumerate(h)); return s*env(len(tt),a,shape)
def delay(x,ms,g=0.35,rep=3):
    k=int(SR*ms/1000); y=np.pad(x,(0,k*rep))
    for r in range(1,rep+1): y[k*r:k*r+len(x)]+=x*(g**r)
    return y

# compra: monedas + cierre brillante
c=np.concatenate([tone(1568,0.05,0.001,7,(1,0.3)),tone(2093,0.22,0.001,4,(1,0.3,0.15))])
sh=hp(noise(0.05,0.7),0.8)*env(int(SR*0.05),0.001,6)*0.4
save('sfx_compra', delay(mix(c,sh),70,0.3,2), 0.55)
# desbloqueo: acorde mayor ascendente con brillo
ch=mix(*[np.pad(tone(f,0.7,0.004,3,(1,0.4,0.2)),(int(SR*0.07*i),0)) for i,f in enumerate((392,523.3,659.3,784,1046.5))])
save('sfx_desbloqueo', delay(ch,120,0.3,2), 0.6)
# cura: tintineo suave
save('sfx_cura', delay(np.concatenate([tone(988,0.05,0.002,6,(1,0.2)),tone(1480,0.14,0.002,5,(1,0.2))]),80,0.3,1), 0.3)
# habilidad lista: ding
save('sfx_listo', delay(tone(1760,0.22,0.001,4,(1,0.3,0.1)),100,0.35,2), 0.45)
# pausa / reanudar
save('sfx_pausa', np.concatenate([tone(880,0.05,0.001,7,(1,)),tone(587,0.1,0.001,6,(1,0.2))]), 0.45)
save('sfx_reanudar', np.concatenate([tone(587,0.05,0.001,7,(1,)),tone(880,0.1,0.001,6,(1,0.2))]), 0.45)
# golpe a jefe: grave metalico
d=0.16; n=int(SR*d); tt=t(d)
b=sweep(130,45,d)*env(n,0.001,9)+0.4*np.sin(2*np.pi*310*tt)*env(n,0.001,14)+0.5*pad(hp(noise(0.03,0.6),0.85)*env(int(SR*0.03),0.0005,6),n)
save('sfx_golpe_jefe', sat(b,2.4), 0.7)
# disparo enemigo: pew bajo y suave
d=0.1; n=int(SR*d)
save('sfx_disparo_enemigo', (sweep(520,180,d,'sq')*0.5+0.3*lp(noise(d,0.5),0.4))*env(n,0.003,7), 0.3)
# victoria: fanfarria corta
f=np.concatenate([tone(523.3,0.12,0.003,4,(1,0.5,0.25)),tone(659.3,0.12,0.003,4,(1,0.5,0.25)),tone(784,0.12,0.003,4,(1,0.5,0.25))])
fin=mix(tone(1046.5,0.8,0.003,2.5,(1,0.5,0.25)),tone(784,0.8,0.003,2.5,(1,0.5,0.2)),tone(523.3,0.8,0.003,2.5,(1,0.5,0.2)))
save('sfx_victoria', delay(np.concatenate([f,fin]),130,0.25,2), 0.6)
