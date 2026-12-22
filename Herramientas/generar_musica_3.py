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
# ======== v3: big band de aventura (menos "infantil": sin campanas, metales y saxo con brillo dinamico, bateria completa)
def harm(f,d,amps,bright_env,vib=0.0,detune=0.0):
    t=tt(d); v=1+vib*np.sin(2*np.pi*5.6*t)*np.minimum(1,t/0.25)
    ph=2*np.pi*np.cumsum(f*v*(1+detune))/SR; x=0
    for h,a in enumerate(amps,1):
        if f*h>SR/2.2: break
        x=x+a*np.sin(h*ph)*np.exp(-h/np.maximum(0.6,bright_env(t)))
    return x
def brassv(f,d,stab=False,gain=0.3):
    t=tt(d); amps=[1/h**0.7 for h in range(1,14)]
    b=lambda t:(2+7*np.minimum(1,t/0.04)*np.exp(-t*(6 if stab else 1.2)))       # "blat": se abre y se cierra
    x=harm(f,d,amps,b,0.004 if not stab else 0,0)+harm(f,d,amps,b,0,0.003)*0.6
    e=np.minimum(1,t/0.012)*(np.exp(-t*7) if stab else np.exp(-t*0.6)); k=int(0.03*SR); e[-k:]*=np.linspace(1,0,k)
    if stab: e*=1  
    return x*e*gain
def sax(f,d,gain=0.3):
    t=tt(d); amps=[1,0.7,0.55,0.4,0.3,0.22,0.15,0.1,0.07]
    x=harm(f,d,amps,lambda t:3.5+1.5*np.minimum(1,t/0.05),0.007)
    br=rng.standard_normal(len(t))*0.04*np.exp(-t*8)
    e=np.minimum(1,t/0.02); k=int(0.04*SR); e[-k:]*=np.linspace(1,0,k)
    return (x+br)*e*gain
def ride(v=0.12,d=0.35):
    t=tt(d); x=sum(np.sign(np.sin(2*np.pi*f*t)) for f in (3200,4150,5280,6930))*0.15+rng.standard_normal(len(t))*0.3
    x=np.diff(x,prepend=0); return x*np.exp(-t*9)*v
def crash(v=0.25,d=1.6):
    t=tt(d); x=np.diff(rng.standard_normal(len(t)),prepend=0); return x*np.exp(-t*2.5)*np.minimum(1,t/0.003)*v
def snr(v=0.35,d=0.16):
    t=tt(d); body=np.sin(2*np.pi*(180+60*np.exp(-40*t))*t)*np.exp(-t*25); nz=np.diff(rng.standard_normal(len(t)),prepend=0)*np.exp(-t*18)*0.7
    return (body+nz)*v
def kik(v=0.8,d=0.3):
    t=tt(d); f=50+110*np.exp(-35*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*10)*v
def finish2(T,name,peak=0.45,drive=1.6,rev=0.9):
    x=T.buf+rev*T.reverb(); x=x-np.mean(x); x=x/np.abs(x).max()
    x=np.tanh(drive*x)/np.tanh(drive); x=x/np.abs(x).max()*peak
    n=int(0.03*SR); x[-n:]+=(x[0]-x[-1])*np.linspace(0,1,n)**2   # empalme del bucle sin clic                  # compresion suave: menos picos, menos fatiga
    w=wave.open(name+'.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',name+'.wav','-c:a','libvorbis','-q:a','3',name+'.ogg'],check=True); print(name,round(T.N/SR,1),'s')
def deg(r,iv,scale,d,base):
    # grado d (0 = raiz) de la escala sobre la raiz r, cerca de 'base'
    o,k=divmod(d,len(scale)); m=base-((base-r)%12)+scale[k]+12*o
    return m
def band(T,prog,motifs,scale,lead,lo,swing=True,brassStab=True,fills=True,heavy=False,leadg=0.5,sectStart=(0,8,16,24)):
    B=T.spb; bars=len(prog)
    for bar in range(bars):
        names=prog[bar].split(); t0=bar*4*B
        for beat in range(4):
            nm=names[min(len(names)-1,beat*len(names)//4)]; r,iv=chord(nm); b0=bassnote(r); tm=t0+beat*B
            # bajo caminante con cromatismo hacia el siguiente acorde
            note=[b0,b0+iv[1],b0+iv[2],b0+iv[1]][beat]
            if beat==3:
                r2,_=chord(prog[(bar+1)%bars].split()[0]); note=bassnote(r2)+(1 if bar%2 else -1)
            T.put(upright(n2f(note),B*0.85),tm,g=0.9)
            # bateria: kick 1/3 (o todos en heavy), caja 2/4, ride en patron swing
            T.put(kik(0.75 if heavy else 0.55),tm,g=1) if (beat%2==0 or heavy) else None
            if beat%2==1: T.put(snr(0.42 if heavy else 0.32),tm,g=1)
            T.put(ride(0.13),tm,g=1)
            if beat%2==1 and swing: T.put(ride(0.08),tm+2/3*B,g=1)
            if not swing: T.put(ride(0.07),tm+0.5*B,g=1)
            # piano: Charleston (1 y el "y" de 2)
            if beat in (0,1):
                tp=tm if beat==0 else tm+(2/3 if swing else 0.5)*B
                for k in (1,2,3): T.put(piano(n2f(55+(r+iv[k]-55)%12),0.3),tp,g=0.2)
        r,iv=chord(names[0])
        # seccion de metales: golpes armonizados (3 voces) en contratiempo
        if brassStab and bar%2==1:
            for pos in ((1+2/3) if swing else 1.5, 3):
                for k in (1,2,3): T.put(brassv(n2f(60+(r+iv[k]-60)%12),0.22,True,0.2),t0+pos*B,wet=0.3,g=1)
        # melodia por motivos (grado, corchea, duracion en corcheas); None = silencio
        mot=motifs[bar%len(motifs)]
        for (d,e,l) in mot:
            m=deg(r,iv,scale,d,lo); tpos=(bar*4+e//2+((2/3 if swing else 0.5) if e%2 else 0))*B
            T.put(lead(n2f(m),max(0.1,l*0.5*B*0.95)),tpos,wet=0.3,g=leadg)
        # fills y platos
        if bar in sectStart: T.put(crash(0.3),t0,wet=0.2,g=1)
        if fills and bar%8==7:
            for k in range(6): T.put(snr(0.18+0.04*k),t0+(2+k/3)*B,g=1)
# --- BOSQUE: aventura en La menor (Botanic-Panic-ish), 176 BPM
prog=['Am','Am','Dm','E7','Am','F','B7','E7', 'Am','Am','Dm','E7','F','E7','Am','Am',
      'F','F','C','C','Dm','Dm','E7','E7', 'Am','Am','Dm','E7','F','E7','Am','E7']
MIN=[0,2,3,5,7,8,11]   # menor armonica (aventura)
mA=[[(4,0,2),(3,2,1),(2,3,1),(0,4,3)],[(1,1,1),(2,2,1),(4,3,1),(7,4,4)],
    [(5,0,1),(4,1,1),(3,2,1),(2,3,1),(1,4,2),(0,6,2)],[(4,0,3),(6,3,1),(7,4,4)]]
mB=[[(7,0,2),(9,2,2),(7,4,1),(6,5,1),(4,6,2)],[(4,0,6)],[(5,0,2),(4,2,1),(5,3,1),(7,4,4)],[(2,0,2),(1,2,2),(0,4,4)]]
T=mk(176,32,21)
T2=None
# segunda mitad con trompeta (mas brillo) y motivo B en el puente
B_=T.spb
def put_section(T,start,prog,motifs,lead,lo):
    sub=Track(176,len(prog)); sub.spb=T.spb; global rng
    band(sub,prog,motifs,MIN,lead,lo,sectStart=(0,8))
    i=int(start*4*T.spb*SR); idx=(i+np.arange(sub.N))%T.N
    np.add.at(T.buf,idx,sub.buf); np.add.at(T.wet,idx,sub.wet)
T.buf[:]=0; T.wet[:]=0
put_section(T,0,prog[:8],mA,lambda f,d:sax(f,d,0.32),69)
put_section(T,8,prog[8:16],mA,lambda f,d:brassv(f,d,False,0.3),69)
put_section(T,16,prog[16:24],mB,lambda f,d:brassv(f,d,False,0.3),72)
put_section(T,24,prog[24:32],mA,lambda f,d:sax(f*2,d,0.26),69)
finish2(T,'MusicaNivelBosque',0.45)
# --- NAVE: persecucion big band en Re menor, 200 BPM, metales agresivos
rng=np.random.default_rng(33)
prog=['Dm','Dm','Gm','A7','Dm','Bb','E7','A7']*2+['Gm','Gm','Dm','Dm','Bb','Bb','A7','A7']+['Dm','Dm','Gm','A7','Bb','A7','Dm','A7']
mN=[[(0,0,1),(0,1,1),(2,2,1),(4,3,1),(7,4,2),(6,6,2)],[(4,0,2),(3,2,1),(2,3,1),(1,4,2),(0,6,2)],
    [(7,0,1),(7,1,1),(7,2,1),(8,3,1),(9,4,4)],[(9,0,2),(8,2,1),(7,3,1),(6,4,1),(4,5,1),(6,6,2)]]
T=mk(200,32,33)
for s,(pr,lead) in enumerate(((prog[:8],lambda f,d:brassv(f,d,False,0.34)),(prog[8:16],lambda f,d:sax(f,d,0.34)),(prog[16:24],lambda f,d:brassv(f*2,d,False,0.26)),(prog[24:],lambda f,d:brassv(f,d,False,0.34)))):
    sub=Track(200,8); band(sub,pr,mN,MIN,lead,62,heavy=(s>=2),sectStart=(0,)); i=int(s*8*4*T.spb*SR); idx=(i+np.arange(sub.N))%T.N
    np.add.at(T.buf,idx,sub.buf); np.add.at(T.wet,idx,sub.wet)
# alarma de la nave: dos tonos de metal grave cada 4 compases
for bar in range(0,32,4):
    T.put(brassv(n2f(38),T.spb*1.5,False,0.35),bar*4*T.spb,wet=0.3); T.put(brassv(n2f(39),T.spb*1.5,False,0.35),(bar*4+2)*T.spb,wet=0.3)
finish2(T,'MusicaBossTroncoAeronautico',0.47,1.8)
# --- BROTE GUARDIAN: amenaza mayor, Mi menor, 144 BPM sin swing, metales graves + toms + coro
rng=np.random.default_rng(55)
prog=(['Em','Em','C','B7']*2+['Am','Em','C','B7','Am','C','B7','B7'])*2
mG=[[(0,0,2),(1,2,2),(2,4,3),(1,7,1)],[(0,0,6)],[(4,0,2),(5,2,2),(4,4,2),(2,6,2)],[(1,0,3),(0,3,1),(-1,4,4)]]
T=mk(144,32,55)
for s in range(4):
    pr=prog[s*8:(s+1)*8]
    lead=(lambda f,d:brassv(f,d,False,0.38)) if s%2==0 else (lambda f,d:brassv(f*2,d,False,0.28))
    sub=Track(144,8); band(sub,pr,mG,MIN,lead,52,swing=False,heavy=True,sectStart=(0,)); i=int(s*8*4*T.spb*SR); idx=(i+np.arange(sub.N))%T.N
    np.add.at(T.buf,idx,sub.buf); np.add.at(T.wet,idx,sub.wet)
for bar in range(32):
    r,iv=chord(prog[bar]); t0=bar*4*T.spb
    for pos,f in ((0,62),(0.75,62),(1.5,82),(2,62),(2.75,62),(3.5,98)): T.put(tom(f,0.45,0.9),t0+pos*T.spb,wet=0.2,g=0.5)   # tambores de guerra
    if bar%2==0:
        for k in (0,1,2): T.put(pad(n2f(52+(r+iv[k]-52)%12),8*T.spb,0.006),t0,wet=0.8,g=0.35)                       # coro oscuro
    if bar%4==0: T.put(kik(1.0,0.6),t0,g=0.8); T.put(tom(40,1.4,1.0),t0,wet=0.5,g=0.7)
finish2(T,'MusicaBossBrote',0.47,1.8)
