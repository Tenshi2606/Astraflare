# Generador de loops de musica (numpy + ffmpeg). Cada pista es circular: la cola de reverb y las notas se pliegan al inicio.
import numpy as np, wave, subprocess, sys
SR=32000; rng=np.random.default_rng(11)
def n2f(m): return 440*2**((m-69)/12)
class Track:
    def __init__(s,bpm,bars,beats=4):
        s.spb=60/bpm; s.N=int(SR*s.spb*beats*bars); s.buf=np.zeros(s.N); s.wet=np.zeros(s.N)
    def put(s,x,t,wet=0.0,g=1.0):
        i=int(t*SR)%s.N; idx=(i+np.arange(len(x)))%s.N
        np.add.at(s.buf,idx,x*g)
        if wet: np.add.at(s.wet,idx,x*g*wet)
    def reverb(s,sec=2.6,lpa=0.25):
        n=int(SR*sec); ir=rng.standard_normal(n)*np.exp(-5.0*np.arange(n)/n)
        y=np.zeros(n); 
        for i in range(1,n): y[i]=y[i-1]+lpa*(ir[i]-y[i-1])
        y/=np.abs(y).sum()**0.5*8
        L=s.N; ir_=np.zeros(L); m=min(n,L); ir_[:m]=y[:m]
        return np.real(np.fft.ifft(np.fft.fft(s.wet)*np.fft.fft(ir_)))
def env(n,a,r,shape=4):
    x=np.arange(n)/SR; e=np.exp(-shape*x/(n/SR)); k=max(1,int(a*SR)); e[:k]*=np.linspace(0,1,k)
    k=max(1,int(r*SR)); e[-k:]*=np.linspace(1,0,k); return e
def tt(d): return np.arange(int(SR*d))/SR
def bell(f,d=1.8):
    t=tt(d); x=sum(w*np.sin(2*np.pi*f*r*t)*np.exp(-dk*t) for r,w,dk in ((1,1,2.2),(2.76,0.35,4),(5.4,0.15,7),(0.5,0.3,1.5)))
    return x*env(len(t),0.002,0.05,1.2)*0.5
def epiano(f,d=2.0):
    t=tt(d); x=np.sin(2*np.pi*f*t)*np.exp(-1.6*t)+0.45*np.sin(2*np.pi*2*f*t)*np.exp(-3.2*t)+0.12*np.sin(2*np.pi*3*f*t)*np.exp(-5*t)
    x*=1+0.08*np.sin(2*np.pi*5*t); return x*env(len(t),0.004,0.15,0.8)*0.45
def pad(f,d,det=0.004):
    t=tt(d); x=0
    for dt in (-det,0,det):
        for h,w in ((1,1),(2,0.35),(3,0.18),(4,0.08)): x=x+w*np.sin(2*np.pi*f*(1+dt)*h*t+rng.uniform(0,6))
    a=min(d*0.4,2.5); e=np.minimum(1,t/a)*np.minimum(1,(d-t)/a); return x*e/6
def bass(f,d=0.9):
    t=tt(d); return (np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t))*env(len(t),0.01,0.08,2.5)*0.7
def hat(d=0.05,v=0.15):
    n=rng.standard_normal(int(SR*d)); y=np.diff(n,prepend=0); return y*env(len(y),0.0005,0.01,9)*v
def kick(d=0.25):
    t=tt(d); f=45+90*np.exp(-30*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(t),0.002,0.02,9)*0.8
def swell(d,lo=0.02,hi=0.3):
    n=rng.standard_normal(int(SR*d)); y=np.zeros(len(n)); t=np.arange(len(n))/len(n); a=lo+(hi-lo)*np.sin(np.pi*t)
    for i in range(1,len(n)): y[i]=y[i-1]+a[i]*(n[i]-y[i-1])
    return y*np.sin(np.pi*t)**2*0.35
def finish(T,name,peak=0.6):
    x=T.buf+T.reverb()
    x=x-np.mean(x); x=x/np.abs(x).max()*peak
    w=wave.open(name+'.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',name+'.wav','-c:a','libvorbis','-q:a','3',name+'.ogg'],check=True)
    print(name,round(T.N/SR,1),'s')

PC=dict(C=0,Db=1,D=2,Eb=3,E=4,F=5,Gb=6,G=7,Ab=8,A=9,Bb=10,B=11)
Q={'7':[0,4,7,10],'m':[0,3,7,10],'m7':[0,3,7,10]}
Q.update(dict(maj=[0,4,7,9],dom=[0,4,7,10],min=[0,3,7,10],m6=[0,3,7,9],dim=[0,3,6,9],sus=[0,5,7,10]))
def chord(s):
    for k in sorted(PC,key=len,reverse=True):
        if s.startswith(k): r=PC[k]; q=s[len(k):] or 'maj'; return r,Q[q]
def clar(f,d,vib=True):
    t=tt(d); v=1+(0.006*np.sin(2*np.pi*5.5*t)*np.minimum(1,t/0.2) if vib else 0)
    ph=2*np.pi*np.cumsum(f*v)/SR; x=sum(w*np.sin(h*ph) for h,w in ((1,1),(3,0.45),(5,0.25),(7,0.1),(2,0.08)))
    return x*env(len(t),0.02,0.06,0.6)*0.32
def brass(f,d,bright=1.0):
    t=tt(d); ph=2*np.pi*f*t; x=sum(np.sin(h*ph)/h**(1.1/bright) for h in range(1,9))
    a=0.012; e=np.ones(len(t)); k=int(a*SR); e[:k]=np.linspace(0,1,k); e*=np.exp(-1.2*t/d); k=int(0.04*SR); e[-k:]*=np.linspace(1,0,k); return x*e*0.28
def piano(f,d=0.6):
    t=tt(d); x=np.sin(2*np.pi*f*t)*np.exp(-5*t)+0.5*np.sin(4*np.pi*f*t)*np.exp(-8*t)+0.2*np.sin(6*np.pi*f*t)*np.exp(-12*t); x[:int(0.002*SR)]*=np.linspace(0,1,int(0.002*SR)); return x*0.4
def upright(f,d=0.4):
    t=tt(d); x=np.sin(2*np.pi*f*t)+0.5*np.sin(4*np.pi*f*t)*np.exp(-9*t)+0.15*np.sin(6*np.pi*f*t)*np.exp(-14*t); return x*env(len(t),0.004,0.04,4)*0.8
def snare(v=0.3,d=0.14):
    n=len(tt(d)); x=np.diff(rng.standard_normal(n+1))*0.5+np.sin(2*np.pi*190*tt(d))*0.6; return x*env(n,0.0008,0.01,13)*v
def brush(v=0.15,d=0.16):
    n=len(tt(d)); x=lp(rng.standard_normal(n),0.5); return x*env(n,0.01,0.02,10)*v
def tom(f,d=0.45,v=0.9):
    t=tt(d); fr=f*(1+1.2*np.exp(-30*t)); return np.sin(2*np.pi*np.cumsum(fr)/SR)*env(len(t),0.002,0.02,6)*v
def lp(x,a):
    y=np.zeros_like(x)
    for i in range(1,len(x)): y[i]=y[i-1]+a*(x[i]-y[i-1])
    return y
def sw(T,bar,e): return (bar*4+e//2+(2/3 if e%2 else 0))*T.spb     # corchea e (0..7) con swing ternario
SC_MAJ=[0,2,4,5,7,9,11]; SC_MIN=[0,2,3,5,7,8,10]
def bassnote(r): return 36+r if r<6 else 24+r
def melody(T,bar,r,iv,rr,scale,lo,hi,inst,vol=0.5,pats=None):
    pats=pats or [[0,2,3,4,6],[0,1,2,4,5,6],[0,3,4,6,7],[1,2,4,6],[0,2,4,5,6,7],[0,4,6]]
    ev=pats[rr.integers(len(pats))]
    pool=[m for m in range(lo,hi) if (m-r)%12 in scale]; tones=[m for m in pool if (m-r)%12 in iv]
    cur=getattr(T,'cur',pool[len(pool)//2])
    for k,e in enumerate(ev):
        cands=sorted(tones if (e in (0,4) and rr.random()<0.7) else pool,key=lambda m:abs(m-cur))[:4]
        cur=int(cands[rr.integers(len(cands))]); T.cur=cur
        nxt=ev[k+1] if k+1<len(ev) else 8
        T.put(inst(n2f(cur),max(0.12,(nxt-e)*0.5*T.spb*0.92)),sw(T,bar,e),wet=0.25,g=vol)
def rhythm(T,bar,prog,i,drums=1.0,stride=True,bassg=0.8,pianog=0.26,fast=False):
    names=prog[i].split(); r,iv=chord(names[0]); 
    for beat in range(4):
        nm=names[min(len(names)-1,beat//(4//len(names)))]; r,iv=chord(nm); b0=bassnote(r); tm=(bar*4+beat)*T.spb
        note=[b0,b0+iv[1],b0+iv[2],b0+iv[1]][beat]
        if beat==3 and i+1<len(prog):
            r2,_=chord(prog[i+1].split()[0]); note=bassnote(r2)+(1 if b0%2 else -1)
        T.put(upright(n2f(note),T.spb*0.9),tm,g=bassg)
        if stride:
            if beat%2==0: T.put(piano(n2f(b0+12),0.4),tm,g=pianog*1.6)
            else:
                for k in (1,2,3): T.put(piano(n2f(60+(r+iv[k])%12),0.35),tm,g=pianog)
        if drums:
            if beat%2==1: T.put(snare(0.22*drums),tm,g=1); 
            else: T.put(kick(0.2),tm,g=0.28*drums)
            T.put(hat(0.04,0.09*drums),tm,g=1); T.put(hat(0.04,0.05*drums),tm+2/3*T.spb,g=1)
def mk(bpm,bars,seed): 
    global rng
    rng=np.random.default_rng(seed); T=Track(bpm,bars); return T
# ================= NIVEL 1: bosque magico (swing a lo Cuphead, Do mayor, 150 BPM, 32 compases)
A=['C','A7','Dm7','G7','C','A7','Dm7 G7','C Gdim'.replace('Gdim','G7')]
Bsec=['E7','E7','A7','A7','D7','D7','G7','G7']
prog=A+A+Bsec+A
T=mk(150,32,3)
for bar in range(32):
    rhythm(T,bar,prog,bar,drums=1.0)
    r,iv=chord(prog[bar].split()[0]); sec=bar//8
    rr=np.random.default_rng(100+(bar%8) if sec in (0,3) else 200+bar)   # las secciones A repiten el motivo
    inst=(lambda f,d: clar(f,d)) if sec!=2 else (lambda f,d: brass(f,d,0.8))
    if sec==1 and bar%8>=4: inst=lambda f,d: clar(f*2,d)
    melody(T,bar,r,iv,rr,SC_MAJ if r!=4 else SC_MAJ,62 if sec!=2 else 64,80,inst,0.55)
    # destellos magicos: campanas y arpegio de celesta
    if bar%2==0:
        for k,m in enumerate((84,88,91,96)): T.put(bell(n2f(m),1.4),(bar*4+k*0.5)*T.spb,wet=1,g=0.2)
finish(T,'MusicaNivelBosque',0.6)
# ================= BOSS NAVE: nave protectora (swing marcial en Re menor, 172 BPM)
A=['Dm','Dm','Gm','A7','Dm','Bb','A7','Dm A7']
Bs=['F','C7','F','D7','Gm','Gm','A7','A7']
prog=A+A+Bs+A
T=mk(172,32,5)
for bar in range(32):
    rhythm(T,bar,prog,bar,drums=1.3,bassg=0.9)
    r,iv=chord(prog[bar].split()[0]); sec=bar//8
    rr=np.random.default_rng(300+(bar%8) if sec in (0,3) else 400+bar)
    melody(T,bar,r,iv,rr,SC_MIN if r in (2,7,9) else SC_MAJ,60,82,lambda f,d: brass(f,d,1.3),0.5,pats=[[0,2,3,4,6],[0,1,3,4,6,7],[0,3,4,5,6],[2,3,4,6]])
    for beat in (0,2): T.put(brass(n2f(50+(r%12)+12),0.18,1.4),(bar*4+beat+2/3)*T.spb,g=0.38)     # hits de metales a contratiempo
    T.put(np.sin(2*np.pi*1760*tt(0.3))*env(len(tt(0.3)),0.002,0.02,5),bar*4*T.spb,wet=1,g=0.12)                                      # ping de radar
finish(T,'MusicaBossTroncoAeronautico',0.62)
# ================= BOSS BROTE GUARDIAN: amenaza mayor (Mi menor, 120 BPM, pesado y epico)
prog=['Em']*2+['C','D']+['Em']*2+['C','B7']
prog=prog*4
T=mk(120,32,9)
for bar in range(32):
    r,iv=chord(prog[bar]); b0=bassnote(r); sec=bar//8; tm=bar*4*T.spb; lvl=[0.6,0.8,1.0,1.15][sec]
    # ostinato de bajo/violonchelo en corcheas (crece por seccion)
    for e in range(8):
        note=b0+[0,0,12,0,7,0,12,3][e] if sec>0 else b0
        if sec==0 and e%2: continue
        T.put(upright(n2f(note),T.spb*0.4),tm+e*T.spb*0.5,g=0.9*lvl)
    # percusion tribal: toms graves en 1, 2.5, 3, 4.5; golpe de madera
    for pos,f,v in ((0,70,1.0),(1.5,95,0.7),(2,70,0.9),(3.5,110,0.6)): T.put(tom(f,0.5,v),tm+pos*T.spb,wet=0.3,g=0.55*lvl)
    if sec>=1:
        for pos in (1,3): T.put(snare(0.4),tm+pos*T.spb,g=0.7*lvl)
        for e in range(8): T.put(hat(0.04,0.08),tm+e*T.spb*0.5,g=0.8)
    # coro / pad oscuro y trompas de amenaza
    if bar%2==0:
        for k in (0,1,2): T.put(pad(n2f(48+(r+iv[k])%12+12*(k>0)),8*T.spb,0.006),tm,wet=0.7,g=0.45*lvl)
    if sec>=1 and bar%2==0:
        T.put(brass(n2f(48+(r%12)),3.6*T.spb,0.5),tm,wet=0.4,g=0.7*lvl)
        T.put(brass(n2f(55+(r%12)),3.6*T.spb,0.5),tm,wet=0.4,g=0.5*lvl)
    if sec>=2 and bar%2==1:                                              # llamada ascendente de trompas
        for k,m in enumerate((0,3,7,12)): T.put(brass(n2f(60+(r%12)+m),0.4*T.spb,0.7),tm+k*0.5*T.spb,g=0.5)
    if bar%8==7: T.put(swell(4*T.spb,0.02,0.4),tm,wet=0.4,g=1.2)       # swell antes de cada seccion
    if bar%4==0: T.put(tom(45,1.2,1.0),tm,wet=0.5,g=0.8)               # golpe de raiz
finish(T,'MusicaBossBrote',0.62)
