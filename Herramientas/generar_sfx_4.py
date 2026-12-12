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

# impacto de fuego: mini explosion con cuerpo (sin saturar: tanh suave, techo 0.6)
d=0.28; n=int(SR*d); tt_=t(d)
thump=sweep(170,48,0.16)*env(int(SR*0.16),0.001,10)
whoomp=lp(noise(d,0.9),0.18)*np.minimum(1,tt_/0.006)*np.exp(-13*tt_)          # soplido grave de la llamarada
crack=hp(noise(0.05,0.8),0.8)*env(int(SR*0.05),0.0005,9)
body=mix(1.0*thump,1.15*whoomp,0.5*crack)
pops=np.zeros(n)
for k in range(4):
    s=int(SR*rng.uniform(0.02,0.2)); b=hp(noise(0.012,0.8),0.8)*env(int(SR*0.012),0.0003,6)*rng.uniform(0.15,0.3); pops[s:s+len(b)]+=b[:n-s]
save('sfx_impacto', sat(pad(body,n)+pops,1.4), 0.6)
# lanzallamas: soplido de gas con crepitar (0.34 s, bordes suaves para encadenar)
d=0.34; n=int(SR*d); tt_=t(d); sm=np.minimum(1,tt_/0.05)*np.minimum(1,(d-tt_)/0.08)
roar=lp(noise(d,0.5),0.12)*(0.8+0.2*np.sin(2*np.pi*23*tt_))
hiss=hp(noise(d,0.9),0.9)*0.25
cr=np.zeros(n)
for k in range(12):
    s=int(SR*rng.uniform(0,d-0.02)); b=hp(noise(0.01,0.8),0.8)*env(int(SR*0.01),0.0003,6)*rng.uniform(0.2,0.6); cr[s:s+len(b)]+=b[:n-s]
save('sfx_llama', (1.0*roar+hiss+0.5*cr)*sm, 0.5)
# encendido: whoosh ascendente + golpe de ignicion
d=0.4; n=int(SR*d); tt_=t(d)
x=noise(d,0.9); y=np.zeros(n); a=0.03+0.3*(tt_/d)**2
for i in range(1,n): y[i]=y[i-1]+a[i]*(x[i]-y[i-1])
ign=mix(y*np.minimum(1,tt_/0.03)*np.exp(-3*tt_),1.2*pad(sweep(120,60,0.12)*env(int(SR*0.12),0.001,8),n))
save('sfx_llama_inicio', sat(ign,1.6), 0.6)
# fragmento: arpegio cristalino ascendente con brillo
notes=(1046.5,1318.5,1568,2093,2637)
f=np.concatenate([tone(m,0.07,0.001,6,(1,0.3,0.15)) for m in notes[:-1]]+[tone(notes[-1],0.5,0.001,3.5,(1,0.3,0.15))])
sp=hp(noise(0.5,0.9),0.9)*env(int(SR*0.5),0.02,5)*0.12
save('sfx_fragmento', delay(mix(f,np.pad(sp,(int(SR*0.1),0))),90,0.3,2), 0.55)
