// Iconos provisionales (96x96) de las mejoras de run, para el objeto IconoMejora.
// Uso: PLAYWRIGHT=<ruta> node generar_iconos_mejoras.js <assets/iconos_mejoras>
const fs=require('fs'),path=require('path');const out=process.argv[2]||'.';fs.mkdirSync(out,{recursive:true});
// nombre = valor de Mejoras.DB[Id].Icono ; [fondo, simbolo]
const P='#2f6fd6',H='#d9601a';
const ICONOS={Generico:['#6b6b75','estrella'],
 AdaptacionBiologica:[P,'escudo'],AtraccionGravitatoria:[P,'iman'],Cadencia:[P,'doble'],CosechaGuerra:[P,'moneda'],NucleoReforzado:[P,'mira'],InstintoSupervivencia:[P,'corazon'],PerforacionInfernal:[P,'flecha'],ReaccionCadena:[P,'cadena'],Resonancia:[P,'ondas'],VenganzaIgnea:[P,'explosion'],
 CazadorAdaptativo:[H,'ojo'],EsferaNucleoInestable:[H,'mina'],DispersionNuclear:[H,'tres'],EsferasIgneas:[H,'orbita'],ExplosionNuclear:[H,'explosion'],FuegoVoraz:[H,'llama'],HojasHades:[H,'hojas'],PlagaInfernal:[H,'gota'],SalvaPrismatica:[H,'abanico']};
(async()=>{const {chromium}=require(process.env.PLAYWRIGHT||'playwright');const b=await chromium.launch({channel:'msedge'});const pg=await b.newPage();
 for(const [name,[bg,sym]] of Object.entries(ICONOS)){const data=await pg.evaluate(([bg,sym])=>{const c=document.createElement('canvas');c.width=c.height=96;const x=c.getContext('2d');
  const circ=(cx,cy,r,fill=true)=>{x.beginPath();x.arc(cx,cy,r,0,7);fill?x.fill():x.stroke()};const poly=(pts)=>{x.beginPath();pts.forEach((p,i)=>i?x.lineTo(...p):x.moveTo(...p));x.closePath();x.fill()};
  const star=(n,R,r,cx=48,cy=48)=>poly(Array.from({length:n*2},(_,i)=>{const a=i*Math.PI/n-Math.PI/2,q=i%2?r:R;return [cx+q*Math.cos(a),cy+q*Math.sin(a)]}));
  x.fillStyle=bg;x.beginPath();x.roundRect(4,4,88,88,20);x.fill();x.lineWidth=5;x.strokeStyle='#1b1020';x.stroke();x.lineWidth=3;x.strokeStyle='#ffd76a';x.beginPath();x.roundRect(9,9,78,78,15);x.stroke();
  x.fillStyle=x.strokeStyle='#fff4d6';x.lineWidth=7;x.lineCap='round';x.lineJoin='round';
  const S={estrella:()=>star(5,28,12),escudo:()=>poly([[48,20],[72,29],[68,58],[48,76],[28,58],[24,29]]),
   iman:()=>{x.lineWidth=13;x.beginPath();x.moveTo(31,27);x.lineTo(31,50);x.arc(48,50,17,Math.PI,0,true);x.lineTo(65,27);x.stroke()},
   doble:()=>{poly([[24,28],[48,48],[24,68]]);poly([[48,28],[72,48],[48,68]])},moneda:()=>{circ(48,48,24);x.fillStyle=bg;x.fillRect(43,34,10,28)},
   mira:()=>{circ(48,48,21,false);circ(48,48,6);for(const [a,b,c,d] of [[48,19,48,31],[48,65,48,77],[19,48,31,48],[65,48,77,48]]){x.beginPath();x.moveTo(a,b);x.lineTo(c,d);x.stroke()}},
   corazon:()=>{x.beginPath();x.moveTo(48,72);x.bezierCurveTo(14,50,26,20,48,36);x.bezierCurveTo(70,20,82,50,48,72);x.fill()},
   flecha:()=>{x.beginPath();x.moveTo(27,69);x.lineTo(60,36);x.stroke();poly([[72,24],[68,52],[44,28]])},
   cadena:()=>{circ(36,58,13,false);circ(60,38,13,false)},ondas:()=>{circ(48,48,7);circ(48,48,18,false);circ(48,48,29,false)},
   explosion:()=>star(9,30,15),ojo:()=>{x.beginPath();x.ellipse(48,48,28,17,0,0,7);x.stroke();circ(48,48,9)},
   mina:()=>{circ(48,52,17);for(let i=0;i<8;i++){const a=i*Math.PI/4;x.beginPath();x.moveTo(48+17*Math.cos(a),52+17*Math.sin(a));x.lineTo(48+27*Math.cos(a),52+27*Math.sin(a));x.stroke()}},
   tres:()=>{circ(48,30,10);circ(30,62,10);circ(66,62,10)},orbita:()=>{circ(48,48,10);circ(48,48,25,false);circ(73,48,8)},
   llama:()=>{x.beginPath();x.moveTo(50,18);x.bezierCurveTo(78,44,74,76,48,76);x.bezierCurveTo(22,76,18,52,36,34);x.bezierCurveTo(36,50,46,50,46,44);x.bezierCurveTo(46,34,44,28,50,18);x.fill()},
   hojas:()=>{for(let i=0;i<3;i++){x.save();x.translate(48,48);x.rotate(i*2.094);poly([[0,-4],[16,-30],[-2,-22],[-8,-6]]);x.restore()}},
   gota:()=>{x.beginPath();x.moveTo(48,20);x.bezierCurveTo(72,50,70,74,48,74);x.bezierCurveTo(26,74,24,50,48,20);x.fill()},
   abanico:()=>{for(const [a,b] of [[24,30],[48,22],[72,30]]){x.beginPath();x.moveTo(48,72);x.lineTo(a,b);x.stroke();circ(a,b,6)}}};
  S[sym]();return c.toDataURL('image/png').split(',')[1]},[bg,sym]);
  fs.writeFileSync(path.join(out,'icono_'+name+'.png'),Buffer.from(data,'base64'))}
 console.log(Object.keys(ICONOS).length,'iconos');await b.close()})();
