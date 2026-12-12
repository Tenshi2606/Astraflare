// Genera sfx_derrota_letras.wav (caida del titulo en derrota) y MusicaMenuRelax.ogg (loop del menu).
// Uso: node generar_derrota_menu.js <assets/sfx> <assets/musica>
// El .ogg (Opus) se codifica con Edge via Playwright; si Playwright no esta en la ruta por defecto, usar PLAYWRIGHT=<ruta>.
const fs=require('fs'),path=require('path'),url=require('url');
const [sfxDir='.',musDir='.']=process.argv.slice(2);const SR=48000;
let seed=4242;const rnd=()=>((seed=(seed*1664525+1013904223)>>>0)/4294967296);
const N=d=>Math.floor(SR*d),midi=m=>440*Math.pow(2,(m-69)/12),TAU=2*Math.PI;
const noise=n=>Float32Array.from({length:n},()=>rnd()*2-1);
const lp=(x,a)=>{let p=0;return x.map(v=>p+=a*(v-p))};
const hp=(x,a)=>{const l=lp(x,a);return x.map((v,i)=>v-l[i])};
const gen=(d,f)=>Float32Array.from({length:N(d)},(_,i)=>f(i/SR,i));
// suma circular: lo que sobra al final vuelve al principio (loop sin corte)
const add=(y,x,g,off,wrap=false)=>{const o=Math.round(off*SR);for(let i=0;i<x.length;i++){let k=o+i;if(k>=y.length){if(!wrap)break;k%=y.length}y[k]+=x[i]*g}};
const peak=(chs,p)=>{let m=0;for(const c of chs)for(const v of c)m=Math.max(m,Math.abs(v));return chs.map(c=>c.map(v=>v*p/(m||1)))};
function wav(file,x){const b=Buffer.alloc(44+x.length*2);b.write('RIFF',0);b.writeUInt32LE(36+x.length*2,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);b.writeUInt32LE(SR,24);b.writeUInt32LE(SR*2,28);b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);b.write('data',36);b.writeUInt32LE(x.length*2,40);
 const f=N(0.02);x.forEach((v,i)=>b.writeInt16LE(Math.round(Math.max(-1,Math.min(1,v*Math.min(1,(x.length-i)/f)))*32767),44+i*2));fs.writeFileSync(file,b);console.log(path.basename(file),(x.length/SR).toFixed(2)+'s')}

// ===== DERROTA: letras cayendo =====
// Tiempos de Datos.UI.FinPresentacion.Titulo: Caida 0.45, Rebote1 0.28, Rebote2 0.20
{const y=new Float32Array(N(2.9));
 // silbido que cae
 let ph=0;add(y,gen(0.46,t=>{const f=1500*Math.pow(260/1500,t/0.45);ph+=TAU*f*(1+0.012*Math.sin(TAU*11*t))/SR;return Math.sin(ph)*Math.min(1,t/0.05)*(t<0.43?1:Math.max(0,(0.46-t)/0.03))}),0.28,0);
 // golpe grande + dos rebotes
 const thud=(k,d)=>{let p=0;const body=gen(d,t=>{p+=TAU*(48+130*Math.exp(-28*t))*k/SR;return Math.sin(p)*Math.exp(-9*t)});const slap=lp(noise(N(0.09)),0.25).map((v,i)=>v*Math.exp(-55*i/SR));const wood=gen(0.18,t=>(Math.sin(TAU*196*k*t)+0.5*Math.sin(TAU*311*k*t))*Math.exp(-30*t));const o=body.slice();add(o,slap,1.3,0);add(o,wood,0.35,0);return o};
 add(y,thud(1,0.6),1.0,0.45);add(y,thud(1.25,0.3),0.5,0.73);add(y,thud(1.5,0.2),0.28,0.93);
 // trombon con sordina: "wah wah wah waaah" descendente (Sol, Fa#, Fa, Mi)
 const trombone=(m,d,last)=>{let p=0;const f0=midi(m);const raw=gen(d,t=>{const bend=1-0.03*Math.exp(-18*t);const vib=last?1+0.018*Math.sin(TAU*5.2*t)*Math.min(1,t/0.25):1;p+=TAU*f0*bend*vib*(last?1-0.02*Math.max(0,t-0.45):1)/SR;let s=0;for(let k=1;k<=10;k++)s+=Math.sin(k*p)/k;return s});
  // filtro que abre y cierra (efecto wah)
  let lo=0,bp=0;return raw.map((v,i)=>{const t=i/SR;const open=Math.sin(Math.PI*Math.min(1,t/(last?d*0.75:d)));const fc=260+1100*open*(last?1-0.4*t/d:1);const g=2*Math.sin(Math.PI*fc/SR);const hi=v-lo-bp*0.55;bp+=g*hi;lo+=g*bp;return lo*Math.min(1,t/0.025)*Math.min(1,(d-t)/(last?0.3:0.05))})};
 add(y,trombone(55,0.24,false),0.34,1.08);add(y,trombone(54,0.24,false),0.34,1.35);add(y,trombone(53,0.24,false),0.34,1.62);add(y,trombone(52,0.95,true),0.4,1.89);
 // eco corto de sala
 const o=y.slice();add(o,lp(y,0.3),0.16,0.083);add(o,lp(y,0.2),0.09,0.149);
 wav(path.join(sfxDir,'sfx_derrota_letras.wav'),peak([o.map(v=>Math.tanh(1.3*v))],0.9)[0])}

// ===== LOOP DE MENU: 16 compases, 76 BPM, lo-fi/jazz suave =====
const BEAT=60/76,BAR=4*BEAT,LEN=N(16*BAR);const L=new Float32Array(LEN),R=new Float32Array(LEN);
const put=(x,g,t,pan=0)=>{t=(t+16*BAR)%(16*BAR);add(L,x,g*(1-pan),t,true);add(R,x,g*(1+pan),t,true)};
// piano electrico (FM suave)
const ep=(m,d)=>{const f=midi(m);return gen(d,t=>{const e=Math.min(1,t/0.012)*Math.exp(-1.15*t)*Math.min(1,(d-t)/0.25);const mod=Math.sin(TAU*f*t)*(0.9*Math.exp(-3*t)+0.25);return (Math.sin(TAU*f*t+mod)+0.18*Math.sin(TAU*2*f*t)*Math.exp(-4*t))*e*(1+0.07*Math.sin(TAU*4.3*t))})};
const bass=(m,d)=>{const f=midi(m);return gen(d,t=>(Math.sin(TAU*f*t)+0.35*Math.sin(TAU*2*f*t)*Math.exp(-6*t)+0.12*Math.sin(TAU*3*f*t)*Math.exp(-10*t))*Math.min(1,t/0.012)*Math.exp(-1.7*t)*Math.min(1,(d-t)/0.1))};
const vib=(m,d)=>{const f=midi(m);return gen(d,t=>(Math.sin(TAU*f*t)+0.22*Math.sin(TAU*4*f*t)*Math.exp(-9*t))*Math.min(1,t/0.006)*Math.exp(-2.1*t)*(1+0.22*Math.sin(TAU*5*t))*Math.min(1,(d-t)/0.2))};
const brush=()=>{const x=hp(lp(noise(N(0.22)),0.45),0.2);return x.map((v,i)=>{const t=i/SR;return v*Math.min(1,t/0.03)*Math.exp(-16*t)})};
const hat=()=>hp(noise(N(0.05)),0.6).map((v,i)=>v*Math.exp(-90*i/SR));
const kick=()=>{let p=0;return gen(0.25,t=>{p+=TAU*(45+55*Math.exp(-35*t))/SR;return Math.sin(p)*Math.exp(-16*t)})};
// acordes (voces) y bajo por compas
const A=[[[57,60,64,67],41],[[55,59,62,66],40],[[53,57,60,64],38],[[52,55,59,62],36],[[57,60,64,67],41],[[56,59,62,65],40],[[55,60,64,71],45],[[55,59,64,67],43]];
const B=[[[57,60,64,67],41],[[55,59,62,66],40],[[53,57,60,64],38],[[52,55,59,62],36],[[53,57,60,64],46],[[55,59,62,66],40],[[53,57,60,64],38],[[53,59,64,69],43]];
[...A,...B].forEach(([ch,root],i)=>{const t=i*BAR;
 ch.forEach((m,k)=>put(ep(m,BAR*1.05),0.11,t+k*0.022+rnd()*0.006,(k-1.5)*0.22));
 if(i%2===1)ch.slice(1).forEach((m,k)=>put(ep(m,1.3),0.055,t+2.5*BEAT+k*0.012,(k-1)*0.2));
 put(bass(root,1.9),0.26,t);put(bass(root+7,1.2),0.17,t+2*BEAT);put(bass(root+(i%4===3?5:12),0.6),0.11,t+3.5*BEAT);
 put(kick(),0.2,t);put(kick(),0.13,t+2.5*BEAT);
 put(brush(),0.11,t+BEAT,0.15);put(brush(),0.12,t+3*BEAT,-0.1);
 for(let b=0;b<4;b++){put(hat(),0.022,t+b*BEAT,0.3);put(hat(),0.014,t+(b+0.64)*BEAT,0.3)}});
// melodia de vibrafono, con espacio para respirar: [compas, pulso, nota]
for(const [bar,beat,m] of [[0,1,76],[0,2.64,79],[0,3,81],[1,1,78],[2,0.64,77],[2,2,76],[2,3,72],[3,1,74],[4,1,76],[4,2.64,81],[5,0,80],[5,2,77],[6,1,76],[6,2,72],[6,3,74],[7,1,71],
 [8,0,81],[8,1.64,79],[8,3,76],[9,1,74],[10,0.64,72],[10,2,77],[11,1,76],[11,2.64,74],[12,1,74],[12,3,77],[13,1,78],[13,3,74],[14,0,72],[14,2,69],[15,1,71],[15,3,74]])
 put(vib(m,1.6),0.085,bar*BAR+beat*BEAT,beat<2?-0.3:0.3);
// vinilo muy tenue
{const h=lp(hp(noise(LEN),0.1),0.35);for(let i=0;i<LEN;i++){const c=rnd()<0.00012?(rnd()*2-1)*0.03:0;L[i]+=h[i]*0.0035+c;R[i]+=h[i]*0.0035+c}}
// reverb circular (dos vueltas, se conserva la segunda) y filtro calido
const reverb=(x,delays)=>{const out=new Float32Array(LEN);for(const s of delays){const d=N(s),fb=Math.pow(0.001,s/1.8),buf=new Float32Array(d);let z=0,k=0;for(let pass=0;pass<2;pass++)for(let i=0;i<LEN;i++){const v=buf[k];z+=0.45*(v-z);buf[k]=x[i]+z*fb;k=(k+1)%d;if(pass)out[i]+=v/delays.length}}return out};
const wetL=reverb(L,[0.0297,0.0371,0.0411,0.0437]),wetR=reverb(R,[0.0313,0.0389,0.0429,0.0453]);
const warm=x=>{let p=x[LEN-1];const o=new Float32Array(LEN);for(let pass=0;pass<2;pass++)for(let i=0;i<LEN;i++){p+=0.55*(x[i]-p);o[i]=Math.tanh(p*1.15)}return o};
const [mL,mR]=peak([warm(L.map((v,i)=>v+wetL[i]*0.22)),warm(R.map((v,i)=>v+wetR[i]*0.22))],0.7);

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
 const ogg=Buffer.concat(pages);const file=path.join(musDir,'MusicaMenuRelax.ogg');fs.writeFileSync(file,ogg);
 // comprobacion: decodificar y medir
 const chk=await pg.evaluate(async s=>{const b=Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer;const a=await new OfflineAudioContext(2,1,48000).decodeAudioData(b);const d=a.getChannelData(0);let pk=0,jump=0;for(let i=1;i<d.length;i++){pk=Math.max(pk,Math.abs(d[i]));jump=Math.max(jump,Math.abs(d[i]-d[i-1]))}return {dur:a.duration,peak:pk,jump,seam:Math.abs(d[0]-d[d.length-1])}},ogg.toString('base64'));
 console.log('MusicaMenuRelax.ogg',(ogg.length/1024|0)+' KB','esperado',(LEN/SR).toFixed(3),'decodificado',JSON.stringify(chk));
 await browser.close()})();
