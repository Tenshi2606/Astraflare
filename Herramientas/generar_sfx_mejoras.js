// Genera los SFX de la ronda 2026-12-12 (intro Solarin, critico, mina, fusion, hojas, plaga, UI). WAV 44.1 kHz 16 bit.
// Uso: node generar_sfx_mejoras.js <carpeta_salida>   (Python no es necesario)
const fs=require('fs'),path=require('path');const SR=44100;const out=process.argv[2]||'.';
let seed=777;const rnd=()=>((seed=(seed*1664525+1013904223)>>>0)/4294967296);
const N=d=>Math.floor(SR*d);
const noise=d=>Float32Array.from({length:N(d)},()=>rnd()*2-1);
const lp=(x,a)=>{const y=new Float32Array(x.length);let p=0;for(let i=0;i<x.length;i++){p+=a*(x[i]-p);y[i]=p}return y};
const hp=(x,a)=>{const l=lp(x,a);return x.map((v,i)=>v-l[i])};
// pasabanda de estado variable con frecuencia dependiente del tiempo (fn(t) en Hz)
const bp=(x,fn,q=4)=>{const y=new Float32Array(x.length);let lo=0,b=0;for(let i=0;i<x.length;i++){const f=Math.min(SR/6,Math.max(20,fn(i/SR)));const g=2*Math.sin(Math.PI*f/SR);const hi=x[i]-lo-b/q;b+=g*hi;lo+=g*b;y[i]=b}return y};
const sweep=(f0,f1,d,curve=3)=>{const n=N(d),y=new Float32Array(n);let ph=0;for(let i=0;i<n;i++){const t=i/n;const f=f1+(f0-f1)*Math.exp(-curve*t);ph+=2*Math.PI*f/SR;y[i]=Math.sin(ph)}return y};
const rise=(f0,f1,d,curve=2)=>sweep(f1,f0,d,-curve*0+curve).reverse(); // sube de f0 a f1
const env=(n,att,dec)=>Float32Array.from({length:n},(_,i)=>{const t=i/SR;return Math.min(1,t/att)*Math.exp(-dec*t)});
const swell=(n,peakT,rel)=>Float32Array.from({length:n},(_,i)=>{const t=i/SR;return t<peakT?Math.pow(t/peakT,2):Math.exp(-rel*(t-peakT))});
const mul=(a,b)=>a.map((v,i)=>v*(b[i]??0));
const mix=(len,...parts)=>{const y=new Float32Array(N(len));for(const [x,g,off=0] of parts){const o=N(off);for(let i=0;i<x.length&&i+o<y.length;i++)y[i+o]+=x[i]*g}return y};
const sat=(x,k)=>x.map(v=>Math.tanh(k*v)/Math.tanh(k));
const sine=(f,d)=>Float32Array.from({length:N(d)},(_,i)=>Math.sin(2*Math.PI*f*i/SR));
// campana FM-aditiva: parciales inarmonicos con caida mas rapida los agudos
const bell=(f,d,dec,ratios=[1,2.76,5.4,8.93],amps=[1,0.5,0.28,0.12])=>{const n=N(d),y=new Float32Array(n);ratios.forEach((r,k)=>{const fr=f*r;if(fr>SR/2.2)return;const dk=dec*(1+0.55*k);for(let i=0;i<n;i++){const t=i/SR;y[i]+=amps[k]*Math.sin(2*Math.PI*fr*t)*Math.exp(-dk*t)}});const a=env(n,0.002,0);return mul(y,a)};
// metal calido (sierra aditiva filtrada, 3 voces desafinadas, vibrato suave) para el "stab" de big band
const brass=(f,d,att,dec,bright=0.5)=>{const n=N(d),y=new Float32Array(n);for(const det of [-0.003,0,0.003]){let ph=0;for(let i=0;i<n;i++){const t=i/SR;const vib=1+0.004*Math.sin(2*Math.PI*5.5*t)*Math.min(1,t/0.25);ph+=2*Math.PI*f*(1+det)*vib/SR;const br=bright*Math.min(1,0.4+t/0.12);let s=0;for(let k=1;k<=9;k++)s+=Math.sin(k*ph)/k*Math.pow(br,k-1);y[i]+=s/3}}
 return mul(y,Float32Array.from({length:n},(_,i)=>{const t=i/SR;return Math.min(1,t/att)*Math.exp(-dec*t)}))};
const midi=m=>440*Math.pow(2,(m-69)/12);
// reverb estereo tipo Schroeder (peines + pasatodo), devuelve [L,R]
function reverb(x,wet,rt=2.2){const mk=(delays)=>{const y=new Float32Array(x.length);for(const dl of delays){const d=Math.floor(dl*SR);const fb=Math.pow(0.001,dl/rt);const buf=new Float32Array(x.length);for(let i=0;i<x.length;i++){buf[i]=x[i]+(i>=d?buf[i-d]*fb:0);y[i]+=buf[i]/delays.length}}
  const o=y;
  return lp(o,0.35)};
 const L=mk([0.0297,0.0371,0.0411,0.0437]);const R=mk([0.0311,0.0383,0.0427,0.0451]);
 return [x.map((v,i)=>v*(1-wet)+L[i]*wet*2.2),x.map((v,i)=>v*(1-wet)+R[i]*wet*2.2)]}
function wav(name,chs,peak,fadeT=0.02){let m=0;for(const c of chs)for(const v of c)m=Math.max(m,Math.abs(v));const g=peak/(m||1);const n=chs[0].length,nc=chs.length;
 const fade=N(fadeT);const b=Buffer.alloc(44+n*2*nc);b.write('RIFF',0);b.writeUInt32LE(36+n*2*nc,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(nc,22);b.writeUInt32LE(SR,24);b.writeUInt32LE(SR*2*nc,28);b.writeUInt16LE(2*nc,32);b.writeUInt16LE(16,34);b.write('data',36);b.writeUInt32LE(n*2*nc,40);
 for(let i=0;i<n;i++){const f=i>n-fade?(n-i)/fade:1;for(let c=0;c<nc;c++)b.writeInt16LE(Math.round(Math.max(-1,Math.min(1,chs[c][i]*g*f))*32767),44+(i*nc+c)*2)}
 fs.writeFileSync(path.join(out,name+'.wav'),b);console.log(name,(n/SR).toFixed(2)+'s',nc+'ch')}
const mono=(name,x,peak)=>wav(name,[x],peak,0.01);

// ===== 1) INTRO SOLARIN (sincronizada con LogoEstudio: 16 cuadros x 0.08 s = 1.28 s) =====
// 0.00 brillo | 0.08 destello | 0.16-0.32 emblema | 0.32-0.48 llamarada | 0.56-0.80 glitch cian | 0.80 texto SOLARIN | 0.88 rayos | 1.00-1.28 STUDIOS
{const d=3.9,n=N(d);
 // nacimiento del sol: gravedad (sub) + viento cosmico que sube
 const sub=mul(rise(30,58,1.1,2),swell(N(1.1),0.75,9));
 const subOct=mul(sine(116,1.1),swell(N(1.1),0.78,8));
 const wind=mul(bp(noise(1.0),t=>180+2600*Math.pow(t/0.8,2),2.5),swell(N(1.0),0.8,12));
 // tension: barrido ascendente hasta el texto (0 -> 0.8 s)
 const zip=mul(rise(220,2400,0.8,0.5),swell(N(0.8),0.79,30));
 const zipHi=mul(rise(880,5200,0.8,0.4),swell(N(0.8),0.79,30));
 // ignicion (destello 0.08) y llamarada (0.32)
 const spark=mix(0.3,[mul(hp(noise(0.05),0.5),env(N(0.05),0.0003,70)),0.5],[mul(sine(3520,0.25),env(N(0.25),0.001,16)),0.35],[mul(sweep(900,120,0.18,7),env(N(0.18),0.001,14)),0.8]);
 const flare=mix(0.7,[mul(bp(noise(0.7),t=>400+5200*Math.min(1,t/0.35),3),swell(N(0.7),0.28,6)),0.9],[mul(rise(500,3000,0.5,1.5),swell(N(0.5),0.3,8)),0.25],[mul(sweep(240,60,0.5,5),env(N(0.5),0.002,5)),0.9]);
 // glitch cian: ocho granos con banda que sube (0.56-0.80)
 const glitch=new Float32Array(N(0.4));for(let k=0;k<9;k++){const s=N(k*0.026);const g=mul(bp(noise(0.03),t=>900+k*700+rnd()*500,6),env(N(0.03),0.0004,70));for(let i=0;i<g.length;i++)glitch[s+i]+=g[i]*(0.6+0.4*rnd())}
 // revelado del nombre (0.80): impacto + acorde de campanas y metales en Re mayor 9
 const impact=mix(1.2,[mul(sweep(95,36,1.2,5),env(N(1.2),0.001,3.2)),1.4],[mul(hp(noise(0.08),0.45),env(N(0.08),0.0004,45)),0.55],[mul(bp(noise(0.5),t=>900,1.2),env(N(0.5),0.001,10)),0.18]);
 const chord=[62,69,74,78,81,88].map((m,k)=>[bell(midi(m),3.0,0.95+0.1*k,[1,2.01,3.97,5.9],[1,0.4,0.22,0.1]),0.28/(1+0.12*k)]);
 const stab=[50,57,62,66].map(m=>[brass(midi(m),1.9,0.035,1.7,0.55),0.2]);
 // rayos (0.88) y lineas STUDIOS (1.0-1.28): pings agudos escalonados
 const rays=mul(bp(noise(0.5),t=>6000-3800*Math.min(1,t/0.4),2),swell(N(0.5),0.12,9));
 const pings=[[0.98,midi(90)],[1.07,midi(93)],[1.16,midi(97)],[1.25,midi(102)]].map(([t,f])=>[mul(bell(f,0.9,5.5,[1,2.4],[1,0.3]),env(N(0.9),0.001,0)),0.17,t]);
 // brillo residual del sol: cola con pad de quintas suaves
 const pad=[50,57,62,69].map(m=>mul(sine(midi(m),3.0),swell(N(3.0),0.9,1.1)));
 const dry=mix(d,[sub,1.3],[subOct,0.5],[wind,0.55],[zip,0.22],[zipHi,0.1],[spark,0.9,0.08],[flare,0.65,0.30],[glitch,0.75,0.56],[impact,1.0,0.80],
   ...chord.map(([x,g])=>[x,g,0.80]),...stab.map(([x,g])=>[x,g,0.80]),[rays,0.28,0.88],...pings,...pad.map(p=>[p,0.07,0.80]));
 const [L,R]=reverb(sat(dry,1.25),0.33,2.4);
 wav('sfx_intro_solarin',[L,R],0.9,0.5)}

// ===== 2) CRITICO: ping brillante + golpe seco =====
{const d=0.3;const n=N(d);
 mono('sfx_critico',sat(mix(d,[bell(2093,d,13,[1,1.5,2.76],[1,0.6,0.25]),0.6],[bell(3136,d,16,[1,2.4],[1,0.3]),0.35,0.012],[mul(rise(800,4200,0.09,1.2),env(N(0.09),0.001,18)),0.35],[mul(sweep(320,70,0.12,8),env(N(0.12),0.0006,26)),0.9],[mul(hp(noise(0.02),0.5),env(N(0.02),0.0002,150)),0.6]),1.5),0.85)}

// ===== 3) MINA ABISAL =====
{const d=0.38;const n=N(d); // lanzamiento: soplo + silbido descendente (arco) + golpecito
 mono('sfx_mina_lanzar',sat(mix(d,[mul(bp(noise(d),t=>1800-1400*t/d,2.2),swell(n,0.07,11)),0.8],[mul(sweep(760,210,d,3.2),env(n,0.004,6.5)),0.4],[mul(sweep(180,70,0.09,8),env(N(0.09),0.001,30)),0.7]),1.3),0.7)}
{const d=0.2; // armado: doble bip metalico
 mono('sfx_mina_armar',sat(mix(d,[mul(sine(988,0.07),env(N(0.07),0.001,38)),0.6],[bell(1480,0.12,26,[1,2.76],[1,0.4]),0.4,0.085],[mul(hp(noise(0.01),0.5),env(N(0.01),0.0002,200)),0.3],[mul(hp(noise(0.01),0.5),env(N(0.01),0.0002,200)),0.3,0.085]),1.2),0.6)}
{const d=1.1;const n=N(d); // detonacion abisal: boom grave + gong oscuro + chasquido
 const gong=bell(110,d,2.2,[1,1.47,2.09,2.76,4.12],[1,0.6,0.5,0.35,0.2]);
 mono('sfx_mina_detona',sat(mix(d,[mul(sweep(130,26,d,4.4),env(n,0.002,3.2)),1.4],[mul(sweep(520,90,0.16,9),env(N(0.16),0.0008,22)),0.9],[mul(lp(noise(d),0.09),env(n,0.003,6)),0.9],[mul(hp(noise(0.05),0.5),env(N(0.05),0.0003,70)),0.5],[gong,0.32,0.01],[mul(bp(noise(0.6),t=>300+1800*t,1.6),swell(N(0.6),0.05,6)),0.25]),1.9),0.95)}

// ===== 4) FUSION =====
{const d=1.0; // oferta: arpegio brillante ascendente (Re mayor 9)
 const parts=[74,78,81,86,90,93].map((m,k)=>[bell(midi(m),0.8,4.2,[1,2.01,4.1],[1,0.3,0.12]),0.34,k*0.07]);
 mono('sfx_fusion_oferta',sat(mix(d,...parts,[mul(bp(noise(0.5),t=>2500+4000*t,2),swell(N(0.5),0.35,8)),0.12]),1.2),0.7)}
{const d=2.0;const n=N(d); // confirmar fusion: barrido + acorde de metales y campanas + sub
 const [L,R]=reverb(sat(mix(d,[mul(rise(180,2600,0.42,0.6),swell(N(0.42),0.41,40)),0.3],[mul(bp(noise(0.5),t=>300+5200*Math.min(1,t/0.4),3),swell(N(0.5),0.4,14)),0.5],
   [mul(sweep(100,36,1.0,5),env(N(1.0),0.001,3.4)),1.2,0.4],[mul(hp(noise(0.06),0.5),env(N(0.06),0.0003,60)),0.45,0.4],
   ...[50,57,62,66,69].map(m=>[brass(midi(m),1.4,0.03,2.2,0.55),0.2,0.4]),
   ...[74,78,81,86,90].map((m,k)=>[bell(midi(m),1.5,1.7+0.15*k,[1,2.01,3.97],[1,0.35,0.15]),0.24,0.4+k*0.03])),1.2),0.28,1.6);
 wav('sfx_fusion',[L,R],0.9,0.2)}

// ===== 5) HOJAS DE HADES: desprendimiento (shing metalico) =====
{const d=0.34;const n=N(d);
 mono('sfx_hoja_desprende',sat(mix(d,[mul(bp(noise(d),t=>1500+6500*Math.min(1,t/0.12),4),swell(n,0.05,14)),0.9],[mul(rise(1400,4200,0.16,1.2),env(N(0.16),0.001,16)),0.3],[mul(sweep(520,160,0.1,6),env(N(0.1),0.001,30)),0.35],[bell(3520,0.3,15,[1,2.9],[1,0.3]),0.2,0.03]),1.3),0.7)}

// ===== 6) PLAGA INFERNAL: nube toxica (burbujeo viscoso) =====
{const d=0.8;const n=N(d);const bub=new Float32Array(n);
 for(let k=0;k<12;k++){const s=N(rnd()*0.55);const f0=180+rnd()*260;const b=mul(rise(f0,f0*2.3,0.07,1.6),env(N(0.07),0.002,40));for(let i=0;i<b.length&&s+i<n;i++)bub[s+i]+=b[i]*(0.4+0.6*rnd())}
 const gur=mul(sweep(150,66,d,3),Float32Array.from({length:n},(_,i)=>(0.6+0.4*Math.sin(2*Math.PI*17*i/SR))*Math.exp(-3.6*i/SR)*Math.min(1,i/SR/0.01)));
 mono('sfx_plaga_nube',sat(mix(d,[bub,0.9],[gur,0.8],[mul(bp(noise(d),t=>700+300*Math.sin(t*30),2.5),env(n,0.02,5)),0.3],[mul(hp(noise(0.03),0.4),env(N(0.03),0.0003,90)),0.3]),1.4),0.75)}

// ===== 7) UI: reemplazo de los clics de 2017 por tics calidos en el estilo del juego =====
{const d=0.12; // toque general: madera/latón suave
 mono('sfx_ui_toque',sat(mix(d,[bell(698,d,34,[1,2.01],[1,0.35]),0.7],[mul(lp(noise(0.012),0.5),env(N(0.012),0.0002,160)),0.5],[mul(sweep(240,110,0.05,8),env(N(0.05),0.0006,50)),0.4]),1.3),0.6)}
{const d=0.22; // mapa: "pa-ping" ascendente
 mono('sfx_ui_mapa',sat(mix(d,[bell(587,0.12,28,[1,2.01],[1,0.3]),0.6],[bell(880,0.2,22,[1,2.76],[1,0.3]),0.65,0.07],[mul(lp(noise(0.012),0.5),env(N(0.012),0.0002,160)),0.4]),1.2),0.65)}
{const d=0.1; // alternar: tic corto y seco
 mono('sfx_ui_alterna',sat(mix(d,[bell(523,d,40,[1,2.4],[1,0.3]),0.7],[mul(lp(noise(0.01),0.5),env(N(0.01),0.0002,180)),0.45]),1.2),0.55)}
