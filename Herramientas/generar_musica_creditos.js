// Genera MusicaCreditos.ogg: marcha comica original (ragtime con swing, "trompeta kazoo"), loop de 16 compases.
// Uso: node generar_musica_creditos.js <assets/musica>   (PLAYWRIGHT=<ruta> si Playwright no esta por defecto)
const fs=require('fs'),path=require('path'),url=require('url');
const [musDir='.']=process.argv.slice(2);
const SR=48000;
let seed=4242;const rnd=()=>((seed=(seed*1664525+1013904223)>>>0)/4294967296);
const N=d=>Math.floor(SR*d),midi=m=>440*Math.pow(2,(m-69)/12),TAU=2*Math.PI;
const noise=n=>Float32Array.from({length:n},()=>rnd()*2-1);
const lp=(x,a)=>{let p=0;return x.map(v=>p+=a*(v-p))};
const hp=(x,a)=>{const l=lp(x,a);return x.map((v,i)=>v-l[i])};
const gen=(d,f)=>Float32Array.from({length:N(d)},(_,i)=>f(i/SR,i));
// suma circular: lo que sobra al final vuelve al principio (loop sin corte)
const add=(y,x,g,off,wrap=false)=>{const o=Math.round(off*SR);for(let i=0;i<x.length;i++){let k=o+i;if(k>=y.length){if(!wrap)break;k%=y.length}y[k]+=x[i]*g}};
const peak=(chs,p)=>{let m=0;for(const c of chs)for(const v of c)m=Math.max(m,Math.abs(v));return chs.map(c=>c.map(v=>v*p/(m||1)))};
const BEAT=60/132,BAR=4*BEAT,LEN=N(16*BAR);const L=new Float32Array(LEN),R=new Float32Array(LEN);
const put=(x,g,t,pan=0)=>{t=(t+16*BAR)%(16*BAR);add(L,x,g*(1-pan),t,true);add(R,x,g*(1+pan),t,true)};
const sw=b=>{const i=Math.floor(b),f=b-i;return (i+(Math.abs(f-0.5)<0.01?0.64:f))*BEAT}; // corchea con swing
const env=(t,d,a,r)=>Math.min(1,t/a)*Math.max(0,Math.min(1,(d-t)/r));
// trompeta-kazoo: sierra con vibrato, zumbido y un formante nasal
const kazoo=(m,d)=>{const f=midi(m);let p=0,lo=0,bp=0;return gen(d,t=>{p+=TAU*f*(1+0.012*Math.sin(TAU*6*t)*Math.min(1,t/0.2))*(1-0.04*Math.exp(-30*t))/SR;let s=0;for(let k=1;k<=12;k++)s+=Math.sin(k*p)/k;s*=1+0.35*Math.sin(TAU*31*t)*Math.sin(p);const fc=1500+500*Math.sin(Math.PI*Math.min(1,t/d));const g=2*Math.sin(Math.PI*fc/SR);const hi=s-lo-bp*0.5;bp+=g*hi;lo+=g*bp;return (bp*0.8+lo*0.35)*env(t,d,0.018,0.04)})};
const clari=(m,d)=>{const f=midi(m);return gen(d,t=>{const p=TAU*f*t+0.02*Math.sin(TAU*5*t);return (Math.sin(p)+0.33*Math.sin(3*p)+0.18*Math.sin(5*p)+0.07*Math.sin(7*p))*env(t,d,0.02,0.05)})};
const tuba=(m,d)=>{const f=midi(m);return gen(d,t=>(Math.sin(TAU*f*t)+0.5*Math.sin(TAU*2*f*t)+0.2*Math.sin(TAU*3*f*t))*env(t,d,0.015,0.08)*Math.exp(-2.5*t))};
const piano=(m,d)=>{const f=midi(m)*1.003;return gen(d,t=>(Math.sin(TAU*f*t)+0.5*Math.sin(TAU*2.001*f*t)+0.25*Math.sin(TAU*3.003*f*t)+0.12*Math.sin(TAU*4.01*f*t))*Math.min(1,t/0.004)*Math.exp(-9*t))};
const snare=()=>{const x=hp(lp(noise(N(0.16)),0.6),0.15);return x.map((v,i)=>v*Math.exp(-26*i/SR))};
const kick=()=>{let p=0;return gen(0.22,t=>{p+=TAU*(50+70*Math.exp(-35*t))/SR;return Math.sin(p)*Math.exp(-15*t)})};
const crash=()=>hp(noise(N(1.4)),0.5).map((v,i)=>v*Math.exp(-3.2*i/SR));
const timp=m=>{const f=midi(m);let p=0;return gen(0.6,t=>{p+=TAU*f*(1+0.06*Math.exp(-20*t))/SR;return (Math.sin(p)+0.3*Math.sin(1.5*p))*Math.exp(-6*t)})};
// acordes por compas: [voces, bajo, quinta]
const F=[[57,60,65],41,48],Dm=[[57,62,65],38,45],C7=[[55,58,64],36,43],A7=[[55,57,61],45,40],Bb=[[58,62,65],46,41],G7=[[55,59,65],43,38],Bd=[[56,59,62],47,41],Bbm=[[58,61,65],46,41],D7=[[54,60,62],38,45];
[[F],[F],[Dm],[C7],[F],[A7],[Bb,G7],[C7],[Bb],[Bd],[F,D7],[G7,C7],[Bb],[Bbm],[F,C7],[F,C7]].forEach((bar,i)=>{const t=i*BAR;
 for(let b=0;b<4;b++){const [v,root,quinta]=bar[bar.length>1&&b>1?1:0];
  if(b%2===0){put(tuba(bar.length>1||b===0?root:quinta,BEAT*0.9),0.3,t+b*BEAT);put(kick(),0.22,t+b*BEAT)}
  else{v.forEach((m,k)=>put(piano(m,0.3),0.075,t+b*BEAT+k*0.006,(k-1)*0.25));put(snare(),0.13,t+b*BEAT,0.1)}
  put(snare(),0.035,t+sw(b+0.5),-0.15)}
 if(i%8===7)[0,0.25,0.5,0.75].forEach((q,k)=>put(snare(),0.07+0.02*k,t+(3+q)*BEAT))});
put(crash(),0.09,0);put(crash(),0.08,8*BAR);put(timp(41),0.28,0);put(timp(36),0.2,7*BAR+2*BEAT);put(timp(36),0.2,15*BAR+2*BEAT);
// melodia A (kazoo): [compas, pulso, nota, duracion en pulsos]
const A=[[0,0,81,.5],[0,.5,77,.5],[0,1,72,1],[0,2,77,.5],[0,2.5,79,.5],[0,3,81,1],
 [1,0,84,1.5],[1,1.5,81,.5],[1,2,77,1.5],
 [2,0,81,.5],[2,.5,82,.5],[2,1,81,.5],[2,1.5,77,.5],[2,2,74,1],[2,3,77,1],
 [3,0,79,2],[3,2.5,72,.5],[3,3,76,.5],[3,3.5,79,.5],
 [4,0,81,.5],[4,.5,77,.5],[4,1,72,1],[4,2,77,.5],[4,2.5,81,.5],[4,3,84,1],
 [5,0,85,1.5],[5,1.5,81,.5],[5,2,79,1],[5,3,76,1],
 [6,0,82,1],[6,1,86,1],[6,2,83,.5],[6,2.5,79,.5],[6,3,74,1],
 [7,0,76,.5],[7,.5,79,.5],[7,1,82,.5],[7,1.5,79,.5],[7,2,84,1.5]];
A.forEach(([b,q,m,d])=>put(kazoo(m-12,d*BEAT*0.92),0.17,b*BAR+sw(q),-0.12));
// melodia B (clarinete) y respuesta de kazoo al final
[[8,0,74,1],[8,1,77,.5],[8,1.5,82,1.5],[8,3,81,1],[9,0,80,1.5],[9,1.5,77,.5],[9,2,74,2],[10,0,72,.5],[10,.5,77,.5],[10,1,81,1],[10,2,78,1],[10,3,74,1],
 [11,0,77,1],[11,1,83,1],[11,2,82,.5],[11,2.5,79,.5],[11,3,76,1],[12,0,74,.5],[12,.5,77,.5],[12,1,82,1],[12,2,86,2],[13,0,85,1.5],[13,1.5,82,.5],[13,2,77,2]]
 .forEach(([b,q,m,d])=>put(clari(m,d*BEAT*0.95),0.14,b*BAR+sw(q),0.15));
[[14,0,81,.5],[14,.5,81,.5],[14,1,77,.5],[14,2,79,.5],[14,2.5,79,.5],[14,3,76,.5],[15,0,77,.5],[15,1,72,.5],[15,2,65,1.6]]
 .forEach(([b,q,m,d])=>put(kazoo(m-(m<70?0:12),d*BEAT*0.9),0.19,b*BAR+sw(q)));
const [mL,mR]=peak([L.map(v=>Math.tanh(1.2*v)),R.map(v=>Math.tanh(1.2*v))],0.75);
// ===== Codificacion Ogg/Opus =====
const crcT=Array.from({length:256},(_,i)=>{let r=i<<24;for(let k=0;k<8;k++)r=r&0x80000000?((r<<1)^0x04c11db7):r<<1;return r>>>0});
function page(packets,granule,flags,seq){const lace=[];for(const p of packets){let n=p.length;while(n>=255){lace.push(255);n-=255}lace.push(n)}
 const h=Buffer.alloc(27+lace.length);h.write('OggS',0);h[5]=flags;h.writeBigUInt64LE(BigInt(granule),6);h.writeUInt32LE(0x41535452,14);h.writeUInt32LE(seq,18);h[26]=lace.length;Buffer.from(lace).copy(h,27);
 const b=Buffer.concat([h,...packets]);let c=0;for(const v of b)c=((c<<8)^crcT[((c>>>24)^v)&255])>>>0;b.writeUInt32LE(c,22);return b}
(async()=>{const {chromium}=require(process.env.PLAYWRIGHT||'playwright');
 const browser=await chromium.launch({channel:'msedge'});const pg=await browser.newPage();
 const blank=path.join(require('os').tmpdir(),'astraflare_enc.html');fs.writeFileSync(blank,'<html></html>');await pg.goto(url.pathToFileURL(blank).href);
 const b64=a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength).toString('base64');
 const enc=await pg.evaluate(async([l,r,sr])=>{const dec=s=>new Float32Array(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer);const L=dec(l),R=dec(r);const out=[];let desc=null;
  const e=new AudioEncoder({output:(c,m)=>{if(m?.decoderConfig?.description)desc=Array.from(new Uint8Array(m.decoderConfig.description));const u=new Uint8Array(c.byteLength);c.copyTo(u);out.push(btoa(String.fromCharCode(...u)))},error:x=>{throw x}});
  e.configure({codec:'opus',sampleRate:sr,numberOfChannels:2,bitrate:96000});
  // 960 muestras extra al final para vaciar el retardo del codificador; luego se recortan con el granule
  const total=L.length+960;for(let o=0;o<total;o+=960){const n=Math.min(960,total-o);const d=new Float32Array(n*2);for(let i=0;i<n;i++){const k=(o+i)%L.length;d[i]=L[k];d[n+i]=R[k]}
   e.encode(new AudioData({format:'f32-planar',sampleRate:sr,numberOfFrames:n,numberOfChannels:2,timestamp:Math.round(o/sr*1e6),data:d}))}
  await e.flush();return {out,desc}},[b64(mL),b64(mR),SR]);
 const preskip=enc.desc?Buffer.from(enc.desc).readUInt16LE(10):312;
 const head=Buffer.alloc(19);head.write('OpusHead',0);head[8]=1;head[9]=2;head.writeUInt16LE(preskip,10);head.writeUInt32LE(SR,12);
 const tags=Buffer.concat([Buffer.from('OpusTags'),Buffer.from([10,0,0,0]),Buffer.from('Astraflare'),Buffer.from([0,0,0,0])]);
 const pages=[page([head],0,2,0),page([tags],0,0,1)];const pk=enc.out.map(s=>Buffer.from(s,'base64'));let seq=2;
 for(let i=0;i<pk.length;i+=50){const last=i+50>=pk.length;pages.push(page(pk.slice(i,i+50),last?preskip+LEN:Math.min(pk.length,i+50)*960,last?4:0,seq++))}
 const ogg=Buffer.concat(pages);const file=path.join(musDir,'MusicaCreditos.ogg');fs.writeFileSync(file,ogg);
 // comprobacion: decodificar y medir
 const chk=await pg.evaluate(async s=>{const b=Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer;const a=await new OfflineAudioContext(2,1,48000).decodeAudioData(b);const d=a.getChannelData(0);let pk=0,jump=0;for(let i=1;i<d.length;i++){pk=Math.max(pk,Math.abs(d[i]));jump=Math.max(jump,Math.abs(d[i]-d[i-1]))}return {dur:a.duration,peak:pk,jump,seam:Math.abs(d[0]-d[d.length-1])}},ogg.toString('base64'));
 console.log('MusicaCreditos.ogg',(ogg.length/1024|0)+' KB','esperado',(LEN/SR).toFixed(3),'decodificado',JSON.stringify(chk));
 await browser.close()})();
