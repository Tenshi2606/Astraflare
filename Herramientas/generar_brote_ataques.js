// Placeholders pixel art (64x64) de los ataques del Brote Guardian. El dibujo ocupa la zona de golpe (x16..48, y13..49).
// Uso: node generar_brote_ataques.js <assets/brote>
const fs = require('fs'), path = require('path'), zlib = require('zlib');
const dir = process.argv[2] || '.'; fs.mkdirSync(dir, { recursive: true });
const S = 64;
const C = {
  borde: [34, 18, 10], tierra: [92, 58, 32], grieta: [52, 28, 14], raiz: [150, 98, 48], raizLuz: [205, 150, 76], raizSombra: [98, 60, 30],
  hoja: [126, 190, 60], aviso: [255, 138, 36], aviso2: [255, 222, 80], polen: [255, 216, 74], polenLuz: [255, 248, 190], polenBorde: [150, 92, 8],
  flor: [255, 92, 170], lima: [178, 232, 72], blanco: [255, 255, 255],
};
let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const lienzo = () => new Uint8Array(S * S * 4);
const px = (im, x, y, c, a = 255) => { x |= 0; y |= 0; if (x < 0 || y < 0 || x >= S || y >= S) return; const i = (y * S + x) * 4; im[i] = c[0]; im[i + 1] = c[1]; im[i + 2] = c[2]; im[i + 3] = a; };
const rect = (im, x, y, w, h, c, a) => { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) px(im, x + i, y + j, c, a); };
const disco = (im, cx, cy, r, c, a) => { for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++) if (x * x + y * y <= r * r + r * 0.6) px(im, cx + x, cy + y, c, a); };
// contorno oscuro de 1px alrededor de lo opaco
const contorno = (im, c) => { const o = im.slice(); const op = (x, y) => x >= 0 && y >= 0 && x < S && y < S && o[(y * S + x) * 4 + 3] === 255;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) if (!o[(y * S + x) * 4 + 3] && (op(x + 1, y) || op(x - 1, y) || op(x, y + 1) || op(x, y - 1))) px(im, x, y, c); return im; };
// marco de aviso discontinuo en el borde de la zona de golpe
const marco = (im, fase, c) => { for (let x = 16; x < 48; x++) if (((x + fase) >> 2) & 1) { rect(im, x, 13, 1, 2, c); rect(im, x, 47, 1, 2, c); }
  for (let y = 13; y < 49; y++) if (((y + fase) >> 2) & 1) { rect(im, 16, y, 2, 1, c); rect(im, 46, y, 2, 1, c); } };
// ===== CARRIL: aviso = tierra que se agrieta y asoman puntas =====
const PUAS = [[22, 46, 26], [31, 47, 34], [40, 46, 29], [26, 34, 18], [37, 33, 20]]; // x, base, altura final
const carrilMarca = k => { const im = lienzo(); rect(im, 17, 15, 30, 32, C.tierra, 90 + k * 22);
  seed = 11; for (let g = 0; g < 6; g++) { let x = 20 + rnd() * 24, y = 18 + rnd() * 26; for (let s = 0; s < 3 + k * 3; s++) { px(im, x, y, C.grieta); px(im, x + 1, y, C.grieta); x += rnd() * 3 - 1.5; y += rnd() * 2 - 0.6; } }
  for (const [x, base] of PUAS) { const h = [0, 2, 4, 7, 11][k]; for (let i = 0; i < h; i++) rect(im, x - (i < h / 2 ? 1 : 0), base - 2 - i, i < h / 2 ? 3 : 1, 1, i > h - 3 ? C.hoja : C.raiz); }
  marco(im, k * 2, k % 2 ? C.aviso2 : C.aviso); return im; };
// ===== CARRIL: golpe = raices gruesas que brotan =====
const pua = (im, x, base, h, ancho, vaiven) => { for (let i = 0; i < h; i++) { const t = i / h; const w = Math.max(1, Math.round(ancho * (1 - t * t))); const dx = Math.round(Math.sin(t * 3.4 + vaiven) * 1.6 * t);
  rect(im, x - (w >> 1) + dx, base - i, w, 1, C.raiz); px(im, x - (w >> 1) + dx, base - i, C.raizLuz); if (w > 2) px(im, x - (w >> 1) + dx + w - 1, base - i, C.raizSombra);
  if (i % 9 === 6 && w > 2) { rect(im, x + (w >> 1) + dx, base - i - 1, 3, 2, C.hoja); px(im, x + (w >> 1) + dx + 3, base - i - 2, C.lima); } } };
const carrilGolpe = (alto, vaiven) => { const im = lienzo(); [[26, 34, 18], [37, 33, 20], [22, 47, 27], [40, 47, 29], [31, 48, 35]].forEach(([x, base, h], i) => pua(im, x, base, Math.max(2, Math.round(h * alto)), 7, vaiven + i * 1.7));
  contorno(im, C.borde); for (let x = 18; x < 47; x += 3) rect(im, x, 47 - (x % 2), 3, 2, C.tierra); return im; };
// ===== RAIZ: aviso = polen que se junta en una vaina que late =====
const raizMarca = k => { const im = lienzo(), cx = 32, cy = 31;
  seed = 5; for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2 + rnd() * 0.3, d = (15 - k * 1.8) * (0.8 + rnd() * 0.3); const x = cx + Math.cos(a + k * 0.25) * d, y = cy + Math.sin(a + k * 0.25) * d * 1.1; rect(im, x, y, 2, 2, i % 4 ? C.polen : C.lima); }
  const r = 2 + k; disco(im, cx, cy, r + 2, C.polenBorde); disco(im, cx, cy, r, k === 5 ? C.blanco : C.polen); disco(im, cx - 1, cy - 1, Math.max(1, r - 3), C.polenLuz);
  for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2 - Math.PI / 2; disco(im, cx + Math.round(Math.cos(a) * r * 0.6), cy + Math.round(Math.sin(a) * r * 0.6), 1, C.flor); }
  marco(im, k * 3, k % 2 ? C.aviso2 : C.aviso); return im; };
// ===== RAIZ: golpe = estallido de polen =====
const raizGolpe = k => { const im = lienzo(), cx = 32, cy = 31, R = [7, 12, 15, 17, 18][k];
  if (k < 3) { disco(im, cx, cy, R, C.polenBorde); disco(im, cx, cy, R - 1, C.aviso); disco(im, cx, cy, R - 3, C.polen); disco(im, cx, cy, Math.max(2, R - 7), C.polenLuz); if (k === 0) disco(im, cx, cy, 4, C.blanco); }
  seed = 23; for (let i = 0; i < 28; i++) { const a = i / 28 * Math.PI * 2 + rnd() * 0.4, d = R * (0.75 + rnd() * 0.45), s = k < 3 ? 3 : 2; const x = cx + Math.cos(a) * d - 1, y = cy + Math.sin(a) * d - 1;
    rect(im, x, y, s, s, [C.polen, C.polenLuz, C.flor, C.lima][i % 4]); }
  return contorno(im, C.polenBorde); };
// ===== PNG =====
const crcT = Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; });
const chunk = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]); let c = ~0; for (const v of b) c = crcT[(c ^ v) & 255] ^ (c >>> 8); const o = Buffer.alloc(b.length + 8); o.writeUInt32BE(d.length, 0); b.copy(o, 4); o.writeUInt32BE((~c) >>> 0, b.length + 4); return o; };
const png = (file, im) => { const h = Buffer.alloc(13); h.writeUInt32BE(S, 0); h.writeUInt32BE(S, 4); h[8] = 8; h[9] = 6; const raw = Buffer.alloc((S * 4 + 1) * S); for (let y = 0; y < S; y++) Buffer.from(im.buffer, y * S * 4, S * 4).copy(raw, y * (S * 4 + 1) + 1);
  fs.writeFileSync(path.join(dir, file), Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', h), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0))])); };
for (let k = 0; k < 5; k++) png(`carril_marca_${k + 1}.png`, carrilMarca(k));
[[0.3, 0], [0.65, 0], [1, 0], [1, 1.2], [0.6, 0.6]].forEach(([a, v], i) => png(`carril_golpe_${i + 1}.png`, carrilGolpe(a, v)));
for (let k = 0; k < 6; k++) png(`raiz_marca_${k + 1}.png`, raizMarca(k));
for (let k = 0; k < 5; k++) png(`raiz_golpe_${k + 1}.png`, raizGolpe(k));
console.log('21 frames en', dir);
