# Anillo de fuego para el boton de habilidad cargada (8 cuadros, 256x256, centro hueco). Uso: python3 generar_fuego_boton.py <carpeta_salida>
import sys, math, random
from PIL import Image
S=256; C=127.5; R0=66.0; N=8
out=sys.argv[1]
def smooth(a,b,t): t=max(0,min(1,(t-a)/(b-a))); return t*t*(3-2*t)
RAMP=[(0.0,(255,255,225)),(0.22,(255,226,90)),(0.5,(255,150,28)),(0.8,(232,64,14)),(1.0,(150,24,12))]
def ramp(v):
    v=max(0,min(1,v))
    for (a,ca),(b,cb) in zip(RAMP,RAMP[1:]):
        if v<=b:
            k=(v-a)/(b-a); return tuple(int(ca[i]+(cb[i]-ca[i])*k) for i in range(3))
    return RAMP[-1][1]
def tongue(phi,k,ph,sp):                 # lengua puntiaguda que gira; periodica en el cuadro (armonicos enteros)
    return (1-abs(math.sin(k*phi/2+sp*2*math.pi*ph)))**1.4
for f in range(N):
    ph=f/N; im=Image.new('RGBA',(S,S),(0,0,0,0)); px=im.load()
    for y in range(S):
        for x in range(S):
            dx=x-C; dy=y-C; r=math.hypot(dx,dy)
            if r<R0-6 or r>R0+58: continue
            phi=math.atan2(dy,dx)
            He=6+30*tongue(phi,14,ph,1)+22*tongue(phi,9,ph,-1)+12*tongue(phi,22,ph,2)
            u=(r-R0)/He
            if u>=1.0: continue
            if r<R0:                      # base: borde interior suave
                a=smooth(R0-6,R0,r); u=0
            else: a=1.0
            a*=1-smooth(0.55,1.0,max(u,0))
            heat=1-max(u,0)*0.95
            c=ramp(1-heat)
            a=round(a*5)/5
            if a<=0: continue
            px[x,y]=(c[0],c[1],c[2],int(255*a))
    im.save(f'{out}/Fuego_Boton_{f}.png')
print('ok',N)
