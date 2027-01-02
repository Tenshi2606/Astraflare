// Genera los SFX de disparo de jefes (WAV mono 44.1 kHz 16 bit). Uso: node generar_sfx_jefes.js <carpeta_salida>
const fs=require('fs'),path=require('path');const SR=44100;const out=process.argv[2]||'.';
let seed=12345;const rnd=()=>((seed=(seed*1664525+1013904223)>>>0)/4294967296);
const N=d=>Math.floor(SR*d);
const noise=d=>Float32Array.from({length:N(d)},()=>rnd()*2-1);
const lp=(x,a)=>{const y=new Float32Array(x.length);let p=0;for(let i=0;i<x.length;i++){p+=a*(x[i]-p);y[i]=p}return y};
const hp=(x,a)=>{const l=lp(x,a);return x.map((v,i)=>v-l[i])};
const sweep=(f0,f1,d,curve=3)=>{const n=N(d),y=new Float32Array(n);let ph=0;for(let i=0;i<n;i++){const t=i/n;const f=f1+(f0-f1)*Math.exp(-curve*t);ph+=2*Math.PI*f/SR;y[i]=Math.sin(ph)}return y};
const env=(n,att,dec)=>Float32Array.from({length:n},(_,i)=>{const t=i/SR;return Math.min(1,t/att)*Math.exp(-dec*t)});
const mul=(a,b)=>a.map((v,i)=>v*(b[i]??0));
const mix=(len,...parts)=>{const y=new Float32Array(N(len));for(const [x,g,off=0] of parts){const o=N(off);for(let i=0;i<x.length&&i+o<y.length;i++)y[i+o]+=x[i]*g}return y};
const sat=(x,k)=>x.map(v=>Math.tanh(k*v)/Math.tanh(k));
function save(name,x,peak){let m=0;for(const v of x)m=Math.max(m,Math.abs(v));const g=peak/(m||1);
 const fade=N(0.01);for(let i=0;i<fade;i++)x[x.length-1-i]*=i/fade;
 const b=Buffer.alloc(44+x.length*2);b.write('RIFF',0);b.writeUInt32LE(36+x.length*2,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);b.writeUInt32LE(SR,24);b.writeUInt32LE(SR*2,28);b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);b.write('data',36);b.writeUInt32LE(x.length*2,40);
 x.forEach((v,i)=>b.writeInt16LE(Math.round(Math.max(-1,Math.min(1,v*g))*32767),44+i*2));fs.writeFileSync(path.join(out,name+'.wav'),b);console.log(name,(x.length/SR).toFixed(2)+'s')}

// 1) Cañón grande del Tronco Aeronáutico: estampido grave con chasquido y cola de energía
{const d=0.85;const n=N(d);
 const boom=mul(sweep(150,32,d,5),env(n,0.002,4.2));
 const punch=mul(sweep(420,90,0.14,8),env(N(0.14),0.0008,22));
 const blast=mul(lp(noise(d),0.12),env(n,0.003,6));
 const crack=mul(hp(noise(0.06),0.5),env(N(0.06),0.0003,60));
 const zap=mul(sweep(1800,300,0.25,6),env(N(0.25),0.001,14));
 save('sfx_canon_grande',sat(mix(d,[boom,1.3],[punch,0.9],[blast,1.0],[crack,0.6],[zap,0.18]),1.8),0.9)}
// 2) Cañón pequeño del Tronco Aeronáutico: disparo de energía corto
{const d=0.22;const n=N(d);
 const zap=mul(sweep(1400,260,d,7),env(n,0.001,18));
 const body=mul(sweep(300,110,d,6),env(n,0.001,20));
 const hiss=mul(hp(noise(d),0.4),env(n,0.0005,35));
 save('sfx_canon_pequeno',sat(mix(d,[zap,0.6],[body,0.8],[hiss,0.25]),1.4),0.8)}
// 3) Brote: ráfaga de espinas (varios silbidos secos con clic de madera)
{const d=0.38;const parts=[];
 for(let k=0;k<3;k++){const o=k*0.045;const w=mul(hp(lp(noise(0.16),0.55),0.15),env(N(0.16),0.002,26));
  const pitch=mul(sweep(2600-k*250,900,0.12,5),env(N(0.12),0.0008,34));
  const click=mul(lp(noise(0.012),0.6),env(N(0.012),0.0002,200));
  parts.push([w,0.8,o],[pitch,0.22,o],[click,0.7,o])}
 const thud=mul(sweep(220,90,0.1,6),env(N(0.1),0.001,40));
 save('sfx_brote_espinas',sat(mix(d,...parts,[thud,0.5]),1.3),0.8)}
// 4) Cañón roca: golpe grave fuerte + crujido de grava
{const d=0.8;const n=N(d);
 const thump=mul(sweep(110,38,d,6),env(n,0.002,6.5));
 const knock=mul(lp(noise(0.09),0.35),env(N(0.09),0.0008,45));
 const grit=new Float32Array(n);for(let k=0;k<45;k++){const s=N(rnd()*0.45);const g=mul(lp(noise(0.02),0.3+rnd()*0.4),env(N(0.02),0.0003,180));const a=(0.3+rnd()*0.7)*Math.exp(-4*s/SR);for(let i=0;i<g.length&&s+i<n;i++)grit[s+i]+=g[i]*a}
 const rumble=mul(lp(noise(d),0.03),env(n,0.004,5));
 save('sfx_canon_roca',sat(mix(d,[thump,1.4],[knock,0.9],[grit,0.55],[rumble,1.2]),2.0),0.92)}
