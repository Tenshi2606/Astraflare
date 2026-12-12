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
# impacto: chasquido + golpe grave + crujido medio (corto y seco)
d=0.11; n=int(SR*d)
click=pad(hp(noise(0.006,0.9),0.6)*env(int(SR*0.006),0.0005,4),n)
thump=sweep(190,55,d)*env(n,0.001,11)
crack=pad(hp(noise(0.04,0.55),0.85)*env(int(SR*0.04),0.001,9),n)
save('sfx_impacto', sat(0.9*click+1.0*thump+0.55*crack,2.2), 0.72)
# muerte enemigo: pop agudo + crujido + golpe sub
d=0.32; n=int(SR*d)
pop=sweep(1100,160,0.12)*env(int(SR*0.12),0.001,7)
crunch=lp(noise(d,0.9),0.35)*env(n,0.001,7); crunch=np.round(crunch*10)/10
sub=sweep(110,38,0.22)*env(int(SR*0.22),0.002,5)
save('sfx_muerte_enemigo', sat(mix(0.8*pop,0.7*crunch,1.0*sub),2.0), 0.7)
# xp: blip brillante
save('sfx_xp', mix(sweep(1250,1750,0.06)*env(int(SR*0.06),0.001,5), 0.4*tone(2600,0.08,0.001,8,(1,)) ), 0.38)
# pieza de jefe rota: crujido metalico pesado
d=0.5; n=int(SR*d); tt=t(d)
metal=sweep(140,45,d,'sq')*(0.6+0.4*np.sin(2*np.pi*370*tt))*env(n,0.001,6)
debris=lp(noise(d,0.6),0.25)*env(n,0.002,5)
save('sfx_pieza', sat(mix(metal,0.8*debris, 0.9*click),3.0), 0.85)
# jefe muere: gran explosion con cola
d=1.7; n=int(SR*d); tt=t(d)
boom=sweep(90,26,d)*np.exp(-2.6*tt)
rumble=lp(noise(d,0.08),0.5)*np.exp(-2.0*tt)
crack2=hp(noise(d,0.7),0.8)*np.exp(-9*tt)
cr=np.zeros(n)
for k in range(9):
    s=int(SR*rng.uniform(0.05,0.9)); b=hp(noise(0.05,0.8),0.7)*env(int(SR*0.05),0.001,8)*rng.uniform(0.3,0.7); cr[s:s+len(b)]+=b[:n-s]
save('sfx_jefe_muerte', sat(1.3*boom+1.1*rumble+0.6*crack2+cr,2.0), 0.9)
# transicion: whoosh (ruido con filtro que se abre y cierra)
d=0.42; n=int(SR*d); tt=t(d); bell=np.sin(np.pi*tt/d)**2
x=noise(d,0.9); y=np.zeros(n); a=0.02+0.25*bell
for i in range(1,n): y[i]=y[i-1]+a[i]*(x[i]-y[i-1])
save('sfx_transicion', y*bell, 0.45)
# derrota: arpegio menor descendente
parts=[tone(f,dd,0.004,s,(1,0.5,0.25,0.12)) for f,dd,s in ((392,0.18,4),(311.1,0.18,4),(261.6,0.2,4),(196,0.9,2.4))]
save('sfx_derrota', delay(np.concatenate(parts),140,0.3,2), 0.6)
# revivir: subida brillante + arpegio mayor
up=sweep(300,1400,0.45)*np.sin(np.pi*t(0.45)/0.45)*0.6
arp=np.concatenate([tone(f,0.09,0.002,5) for f in (523.3,659.3,784,1046.5,1318.5)]+[tone(1568,0.35,0.002,3)])
save('sfx_revivir', delay(mix(up,np.pad(arp,(int(SR*0.2),0))),110,0.3,2), 0.65)
# habilidad: carga ascendente + golpe de salida
d=0.28; n=int(SR*d); tt=t(d)
rise=(sweep(180,900,d,'sq')*0.5+0.5*lp(noise(d,0.9),0.3))*(tt/d)**1.5
hit=mix(sweep(160,50,0.18)*env(int(SR*0.18),0.001,6),0.6*hp(noise(0.08,0.8),0.8)*env(int(SR*0.08),0.001,7))
save('sfx_habilidad', sat(np.concatenate([rise,hit]),2.2), 0.7)
# elegir carta: campanita de confirmacion
save('sfx_elegir', delay(np.concatenate([tone(1318.5,0.08,0.001,6,(1,0.2,0.4)),tone(1975.5,0.3,0.001,4,(1,0.2,0.4))]),90,0.25,2), 0.5)
# toque de interfaz (opciones)
save('sfx_toque', mix(tone(1800,0.04,0.0005,9,(1,)),0.5*tone(2700,0.03,0.0005,10,(1,))), 0.4)
