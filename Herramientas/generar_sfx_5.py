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

# explosion de esfera de fuego: grande, con cuerpo y cola (~1.1 s), sin saturar
d=1.1; n=int(SR*d); tt_=t(d)
boom=sweep(95,26,d)*np.exp(-3.2*tt_)*np.minimum(1,tt_/0.004)
punch=sweep(240,60,0.18)*env(int(SR*0.18),0.001,9)
whoomp=lp(noise(d,0.9),0.1)*np.minimum(1,tt_/0.008)*np.exp(-4.5*tt_)
roar=lp(noise(d,0.9),0.3)*np.exp(-7*tt_)
crack=hp(noise(0.08,0.8),0.8)*env(int(SR*0.08),0.0005,9)
pops=np.zeros(n)
for k in range(14):
    s=int(SR*rng.uniform(0.04,0.8)); b=hp(noise(0.015,0.8),0.8)*env(int(SR*0.015),0.0003,6)*rng.uniform(0.1,0.3)*np.exp(-2*s/SR); pops[s:s+len(b)]+=b[:n-s]
x=mix(1.2*boom,0.9*pad(punch,n),1.1*whoomp,0.6*roar,0.55*pad(crack,n),pops)
save('sfx_explosion_esfera', sat(x,1.5), 0.72)
