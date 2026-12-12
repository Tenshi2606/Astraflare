// Avisos de jefe, elite, vida baja y compra denegada. WAV mono 44.1 kHz.
// Uso: node generar_sfx_avisos.js <assets/sfx>
const fs=require('fs'),path=require('path');const out=process.argv[2]||'.';const SR=44100,TAU=2*Math.PI;
let seed=9001;const rnd=()=>((seed=(seed*1664525+1013904223)>>>0)/4294967296);
const N=d=>Math.floor(SR*d),midi=m=>440*Math.pow(2,(m-69)/12);
const gen=(d,f)=>Float32Array.from({length:N(d)},(_,i)=>f(i/SR,i));
const noise=d=>gen(d,()=>rnd()*2-1);
const lp=(x,a)=>{let p=0;return x.map(v=>p+=a*(v-p))};
const hp=(x,a)=>{const l=lp(x,a);return x.map((v,i)=>v-l[i])};
const bp=(x,fn,q=4)=>{let lo=0,b=0;return x.map((v,i)=>{const g=2*Math.sin(Math.PI*Math.min(SR/6,Math.max(20,fn(i/SR)))/SR);const hi=v-lo-b/q;b+=g*hi;lo+=g*b;return b})};
const mix=(d,...parts)=>{const y=new Float32Array(N(d));for(const [x,g,off=0] of parts){const o=N(off);for(let i=0;i<x.length&&i+o<y.length;i++)y[i+o]+=x[i]*g}return y};
const tone=(d,fn,shape=Math.sin)=>{let p=0;return gen(d,t=>{p+=TAU*fn(t)/SR;return shape(p)})};
const saw=p=>{let s=0;for(let k=1;k<=8;k++)s+=Math.sin(k*p)/k;return s*0.6};
const env=(x,att,dec)=>x.map((v,i)=>{const t=i/SR;return v*Math.min(1,t/att)*Math.exp(-dec*t)});
const gate=(x,att,rel)=>x.map((v,i)=>v*Math.min(1,i/SR/att)*Math.min(1,(x.length-i)/SR/rel));
const bell=(f,d,dec)=>env(gen(d,t=>Math.sin(TAU*f*t)+0.45*Math.sin(TAU*f*2.76*t)*Math.exp(-4*t)+0.2*Math.sin(TAU*f*5.4*t)*Math.exp(-9*t)),0.002,dec);
const thud=(f,d)=>env(tone(d,t=>f*(1+1.6*Math.exp(-30*t))),0.001,14);
function save(name,x,pk){const s=x.map(v=>Math.tanh(1.35*v));let m=0;for(const v of s)m=Math.max(m,Math.abs(v));const n=s.length,f=N(0.015);
 const b=Buffer.alloc(44+n*2);b.write('RIFF',0);b.writeUInt32LE(36+n*2,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);b.writeUInt32LE(SR,24);b.writeUInt32LE(SR*2,28);b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);b.write('data',36);b.writeUInt32LE(n*2,40);
 s.forEach((v,i)=>b.writeInt16LE(Math.round(v*pk/(m||1)*Math.min(1,(n-i)/f)*32767),44+i*2));fs.writeFileSync(path.join(out,name+'.wav'),b);console.log(name,(n/SR).toFixed(2)+'s')}

// Circulos: tres pulsos que suben, como ondas cargandose
save('sfx_aviso_circulos',mix(0.62,...[0,1,2].map(k=>[gate(tone(0.17,t=>330*(1+0.26*k)*(1+1.4*t),saw),0.02,0.07),0.35,k*0.17]),...[0,1,2].map(k=>[bell(660*(1+0.26*k),0.3,11),0.3,k*0.17])),0.75);
// Abanico: carga tensa que termina en "clac" de bloqueo
save('sfx_aviso_abanico',mix(0.55,[gate(tone(0.4,t=>240+1500*t*t/0.16*0.6,saw),0.05,0.04),0.28],[gate(bp(noise(0.4),t=>600+6000*t,3),0.2,0.03),0.5],[thud(150,0.14),0.8,0.4],[bell(1760,0.14,30),0.45,0.4],[env(hp(noise(0.03),0.5),0.0003,120),0.7,0.4]),0.8);
// Embestida: motor que acelera y bocina grave doble
{const horn=(m,d)=>gate(mix(d,[tone(d,()=>midi(m),saw),0.5],[tone(d,()=>midi(m+6),saw),0.35]),0.015,0.05);
 save('sfx_aviso_embestida',mix(0.75,[gate(tone(0.7,t=>55+190*t*t,saw),0.08,0.12),0.45],[gate(lp(noise(0.7),0.12),0.5,0.1),0.55],[horn(52,0.16),0.55,0.05],[horn(52,0.34),0.6,0.27]),0.85)}
// Barrido de brazos: crujido de madera y silbido amplio
{const creak=gen(0.42,t=>0);for(let k=0;k<16;k++){const o=N(0.022*k+rnd()*0.008);const g=env(bp(noise(0.03),()=>300+rnd()*500,9),0.0005,90);for(let i=0;i<g.length&&o+i<creak.length;i++)creak[o+i]+=g[i]*(0.4+0.6*k/16)}
 save('sfx_aviso_barrido',mix(0.72,[creak,0.9],[gate(bp(noise(0.4),t=>200+2600*Math.sin(Math.PI*t/0.4),2.5),0.15,0.15),0.6,0.3],[thud(90,0.2),0.6,0.02]),0.8)}
// Elite: golpe grave + stab de metales disonante + campana
{const br=m=>gate(mix(0.6,[tone(0.6,()=>midi(m)*1.003,saw),0.5],[tone(0.6,()=>midi(m)*0.997,saw),0.5]),0.02,0.3);
 save('sfx_elite',mix(0.85,[thud(65,0.45),1.1],[br(46),0.28,0.04],[br(52),0.24,0.04],[br(59),0.18,0.04],[bell(1244,0.7,5),0.25,0.08],[bell(880,0.7,5),0.2,0.08]),0.85)}
// Vida baja: latido "bum-bum"
save('sfx_latido',mix(0.45,[thud(52,0.2),1],[lp(env(noise(0.06),0.001,50),0.08),1.2],[thud(46,0.22),0.75,0.2],[lp(env(noise(0.05),0.001,60),0.07),0.8,0.2]),0.85);
// Compra denegada: dos notas graves que caen
{const no=(m,d)=>gate(mix(d,[tone(d,()=>midi(m),saw),0.5],[tone(d,()=>midi(m-12)),0.5]),0.008,0.05);
 save('sfx_denegado',mix(0.34,[no(55,0.12),0.8],[no(49,0.2),0.85,0.13],[env(hp(noise(0.012),0.5),0.0003,150),0.3]),0.6)}
