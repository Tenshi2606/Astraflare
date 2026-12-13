# Llamarada solar (Hab_OndaFuego, Fuego Voraz Nv1) y llama de quemadura (Hab_QuemaFuego). 6 cuadros 127x127 cada una.
# Uso: python3 generar_fuego_ondas.py <carpeta_salida>
import sys, math, random
from PIL import Image
S=127; N=6; out=sys.argv[1]
def smooth(a,b,t): t=max(0,min(1,(t-a)/(b-a))); return t*t*(3-2*t)
RAMP=[(0.0,(255,255,225)),(0.25,(255,226,90)),(0.5,(255,150,28)),(0.78,(236,66,14)),(1.0,(160,26,12))]
def ramp(v):
    v=max(0,min(1,v))
    for (a,ca),(b,cb) in zip(RAMP,RAMP[1:]):
        if v<=b: k=(v-a)/(b-a); return tuple(int(ca[i]+(cb[i]-ca[i])*k) for i in range(3))
    return RAMP[-1][1]
def rnd(x,y,s): random.seed(x*73856093^y*19349663^s*83492791); return random.random()
def put(px,x,y,heat,a,f):
    a=round(a*5)/5
    if a<=0: return
    c=ramp(1-min(0.93,heat)); px[x,y]=(c[0],c[1],c[2],int(255*a))
tau=2*math.pi
# 1) Llamarada solar: media luna que avanza hacia ARRIBA (-Y), con lenguas en el borde exterior.
for f in range(N):
    ph=f/N; im=Image.new('RGBA',(S,S),(0,0,0,0)); px=im.load(); cx,cy=63.5,100.0
    for y in range(S):
        for x in range(S):
            dx=x-cx; dy=cy-y; r=math.hypot(dx,dy)
            if dy<-10 or r<1: continue
            th=math.atan2(dx,dy)
            if abs(th)>1.25: continue
            tong=0.5+0.5*math.sin(th*17+ph*tau)*math.cos(th*5-ph*tau)
            outer=70+16*tong*(1-abs(th)/1.25)**0.8
            inner=outer-26*(1-0.55*abs(th)/1.25)-6*math.sin(ph*tau+th*4)
            if r>outer or r<inner: continue
            u=(r-inner)/(outer-inner)                    # 0 interior (caliente) .. 1 borde exterior
            a=smooth(0,0.12,u)*(1-smooth(0.78,1.0,u))*(1-smooth(0.8,1.25,abs(th)))
            n=rnd(x//2,y//2,f); a-=0.25*max(0,n-0.65)*u
            heat=0.95-0.55*u-0.30*(abs(th)/1.25)+0.12*(n-0.5)
            put(px,x,y,heat,a,f)
    im.save(f'{out}/Onda_Solar_{f}.png')
# 2) Llama de quemadura: lengua de fuego vertical con base en (64,125.5).
for f in range(N):
    ph=f/N; im=Image.new('RGBA',(S,S),(0,0,0,0)); px=im.load()
    for y in range(S):
        for x in range(S):
            dy=125-y; dx=x-63.5
            if dy<0 or dy>112: continue
            t=dy/112.0
            sway=7*t*math.sin(ph*tau+t*5)+3*t*math.sin(ph*2*tau+t*11)
            w=26*(1-t)**0.8*(0.7+0.3*math.sin(ph*tau*2+t*9))*smooth(0,0.08,t)+2
            e=abs(dx-sway)/max(w,1e-3)
            if e>1: continue
            n=rnd(x//2,y//2,f)
            a=(1-smooth(0.7,1.0,e))*(1-smooth(0.82,1.0,t))-0.25*max(0,n-0.6)*(t+e)
            heat=1.0-0.55*t-0.35*e+0.10*(n-0.5)
            put(px,x,y,heat,a,f)
    im.save(f'{out}/Quema_Llama_{f}.png')
print('ok')
