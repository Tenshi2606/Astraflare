// El creador de mods en un navegador: los ejemplos se abren sin faltas y dan el mismo archivo guardado, todas las plantillas de pasos son validas, los campos anadidos desde la lista se pueden editar y la vista previa se mueve.
// Uso, desde la raiz: NODE_PATH=$(npm root -g) node Herramientas/probar/probar_creador.js   (FOTO=<archivo.png> guarda la pagina)
const { chromium } = require('playwright'), assert = require('assert'), fs = require('fs'), path = require('path'), dir = path.join(__dirname, '..', 'mods');
(async () => {
  const b = await chromium.launch(), p = await (await b.newContext({ viewport: { width: 390, height: 844 } })).newPage(), fallos = []; p.on('pageerror', (e) => fallos.push(e.stack.slice(0, 400)));
  await p.goto('file://' + path.join(dir, 'creador_mods.html'));
  const r = await p.evaluate(async () => {
    const espera = (ms) => new Promise((f) => setTimeout(f, ms)), R = { faltas: [], textos: {}, previas: {}, ancho: 0 };
    for (const n of Object.keys(D.ejemplos)) {
      M = { ...nuevoMod(), ...clon(D.ejemplos[n]) }; pintar(); const q = montar(); R.faltas.push(...q.faltas); R.textos[n] = q.texto; R.ancho = Math.max(R.ancho, document.documentElement.scrollWidth);
      for (const c of document.querySelectorAll('.previa')) { c.querySelector('button').click(); await espera(250); const x = c.querySelector('canvas'); const t = c.querySelector('.info').textContent; R.previas[n] = (R.previas[n] || 0) + 1; if (!x || /No se puede/.test(t) || !/Paso|Entre/.test(t)) R.faltas.push(n + ': vista previa: ' + t); c.querySelector('button').click(); }
    }
    for (const [clase, L] of Object.entries(PLANTILLAS)) for (const [n, x] of Object.entries(L)) { const y = clon([].concat(x)); for (const s of y) if (s.Nodos) s.Nodos.Crear = 'Propio'; const f = E.revisar(clase, y, new Map(Object.keys(D.balas).map((k) => [k, 1])), new Set(['Propio']), n); R.faltas.push(...f); }
    // anade todos los campos de un paso y comprueba que cada uno tiene su control
    M = nuevoMod(); M.nombre = 'Campos'; M.coreos.push({ uid: '~x', nombre: 'Todo', jefe: '', pasos: [{ Dur: 1 }] }); pintar(); document.querySelector('.pasos details').open = true; await espera(50);
    for (const k of Object.keys(K.paso)) { if (k in M.coreos[0].pasos[0]) continue; const s = [...document.querySelectorAll('.pasos > details > .ficha > select.mas')][0]; s.value = k; if (s.value !== k) { R.faltas.push('no se ofrece ' + k); continue; } s.onchange(); } R.campos = Object.keys(M.coreos[0].pasos[0]).length; R.total = Object.keys(K.paso).length;
    return R;
  });
  if (process.env.FOTO) { await p.evaluate(() => { M = { ...nuevoMod(), ...clon(D.ejemplos[Object.keys(D.ejemplos)[1]]) }; pintar(); document.querySelectorAll('.pasos details')[1].open = true; document.querySelectorAll('.previa button')[0].click(); }); await p.waitForTimeout(4000); await p.screenshot({ path: process.env.FOTO, fullPage: true }); }
  await b.close(); assert.deepStrictEqual(r.faltas, []); assert.deepStrictEqual(fallos, []); assert.strictEqual(r.campos, r.total); assert(r.ancho <= 390, 'se sale de la pantalla del telefono: ' + r.ancho);
  for (const f of fs.readdirSync(path.join(dir, 'ejemplos'))) { const q = JSON.parse(fs.readFileSync(path.join(dir, 'ejemplos', f), 'utf8')); assert.deepStrictEqual(JSON.parse(r.textos[q.Nombre]), q, f + ' no coincide con el creador'); }
  console.log('OK creador', r.previas, r.total + ' campos de paso');
})().catch((e) => { console.log('FALLO', e.message.slice(0, 1200)); process.exit(1); });
