# Impacto cristalino de Salva Prismatica (golpe suave como el basico + brillo de cristal). Uso: python3 generar_sfx_cristal.py <carpeta_salida>
import numpy as np, wave, sys
SR=44100; rng=np.random.default_rng(11); out=sys.argv[1]
def lp(x,a):
    y=np.zeros_like(x)
    for i in range(1,len(x)): y[i]=y[i-1]+a*(x[i]-y[i-1])
    return y
d=0.26; n=int(SR*d); tt=np.arange(n)/SR
golpe=lp(rng.uniform(-1,1,n),0.08)*np.exp(-38*tt)                      # cuerpo corto y redondo
cristal=sum(g*np.sin(2*np.pi*f*tt+ph)*np.exp(-k*tt) for f,g,k,ph in
            ((1568,1.0,16,0),(2349,0.55,22,1.1),(3136,0.35,30,2.3),(4699,0.15,40,0.4)))  # parciales de campana fina
x=0.9*golpe/np.abs(golpe).max()+0.55*cristal/np.abs(cristal).max()
k=int(SR*0.004); x[:k]*=np.linspace(0,1,k)**2
x=lp(x,0.55); x=x/np.abs(x).max()*0.32; x[-int(SR*0.01):]*=np.linspace(1,0,int(SR*0.01))
w=wave.open(f'{out}/sfx_impacto_cristal.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
print('ok')
