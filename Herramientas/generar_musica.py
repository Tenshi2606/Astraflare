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
# ---------- HABILIDADES: misterioso (La menor armonica, 70 BPM, 16 compases)
T=Track(70,16); B=T.spb
prog=[(45,[57,60,64]),(41,[53,57,60]),(43,[55,59,62]),(40,[52,56,59])]   # Am, F, G, E (E mayor = dominante misteriosa)
for bar in range(16):
    r,ch=prog[(bar//2)%4]; t0=bar*4*B
    if bar%2==0:
        for m in [r]+ch: T.put(pad(n2f(m if m!=r else r),8*B+1.5),t0,wet=0.5,g=0.5 if m!=r else 0.7)
    T.put(bass(n2f(r),3.5*B),t0,g=0.5)
    sc=[69,72,74,76,77,80,81,84]   # A, C, D, E, F, G#, A, C
    pat=[0,3,2,5,4,2,6,3] if bar%4<2 else [7,4,5,2,3,0,2,4]
    for k,i in enumerate(pat):
        if rng.random()<0.78: T.put(bell(n2f(sc[i]),2.0),t0+k*B*0.5,wet=0.9,g=0.34 if k%2 else 0.46)
    if bar%4==3: T.put(swell(3.5*B),t0,wet=0.3,g=0.8)
    if bar%2==1: T.put(bell(n2f(r+36),3),t0+3*B,wet=1,g=0.25)
finish(T,'MusicaHabilidades',0.62)
# ---------- TIENDA (Mejoras): relajante, lo-fi (Do mayor, 84 BPM, 16 compases)
T=Track(84,16); B=T.spb
chords=[(36,[60,64,67,71]),(33,[57,60,64,67]),(41,[60,64,65,69]),(43,[59,62,65,67])]   # Cmaj7, Am7, Fmaj7, G7sus-ish
mel=[[76,None,79,None,74,None,72,None],[72,None,74,None,76,None,None,None],[77,None,76,None,72,None,69,None],[74,None,71,None,67,None,None,None]]
for bar in range(16):
    r,ch=chords[bar%4]; t0=bar*4*B
    for k,m in enumerate(ch): T.put(epiano(n2f(m),2.6),t0+k*0.03,wet=0.45,g=0.5)       # acorde ligeramente arpegiado
    T.put(epiano(n2f(ch[2]),1.6),t0+2*B,wet=0.4,g=0.28)
    T.put(bass(n2f(r),B*1.4),t0,g=0.8); T.put(bass(n2f(r),B*1.0),t0+2.5*B,g=0.55)
    T.put(kick(),t0,g=0.45); T.put(kick(),t0+2.5*B,g=0.3)
    for k in range(8): T.put(hat(0.05,0.07 if k%2 else 0.035),t0+k*B*0.5+(0.02 if k%2 else 0))
    if bar>=4:
        for k,m in enumerate(mel[bar%4]):
            if m and (bar//4)%2==1 or (m and k%4==0): T.put(bell(n2f(m),1.6),t0+k*B*0.5,wet=0.8,g=0.3)
finish(T,'MusicaTienda',0.6)
