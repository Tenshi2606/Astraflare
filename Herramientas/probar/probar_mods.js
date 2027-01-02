// Mods de jugadores (Sistema_Mods): rechaza archivos malos, instala el paquete de ejemplo como mod, lo juega, restaura los niveles normales y arranca sin mods tras un fallo.
// Uso: exportar (Arquitectura, "Exportar y jugar sin abrir GDevelop") y node Herramientas/probar/jugar.js <carpeta build> Herramientas/probar/probar_mods.js
const assert = require('assert'), fs = require('fs'), path = require('path'), dir = path.join(__dirname, '..', 'mods', 'paquete_ejemplo');
const ejemplo = () => {
  const q = JSON.parse(fs.readFileSync(path.join(dir, 'contenido.json'), 'utf8')); q.Imagenes = {};
  for (const f of fs.readdirSync(dir)) if (f.endsWith('.png')) q.Imagenes[f] = 'data:image/png;base64,' + fs.readFileSync(path.join(dir, f)).toString('base64');
  for (const o of Object.values(q.Objetos)) delete o.Grupos;
  q.Objetos.Jefe_Ejemplo = { Base: 'Hexaptero_Primigenio', Animaciones: { Idle: { Archivos: ['Hexaptero_Ejemplo_Idle_0.png'] } }, Variables: { 'Stats.Ataques.TormentaAlas': { Cantidad: 3 } } };
  q.Textos.es.Bestiario_Jefe_Ejemplo_Nombre = 'Jefe de ejemplo';
  return q;
};
module.exports = async ({ nuevo, hilo, entrar }) => {
  let p = await nuevo(); await hilo(p, 1);
  const instalar = (t) => p.evaluate((x) => gdjs.projectFireMods.instalar(x).then(() => 'ok', (e) => e.clase), t).catch(() => p.evaluate((x) => { try { gdjs.projectFireMods.instalar(x); } catch (e) { return e.clase; } }, t));
  const malo = async (clase, cambio) => { const q = ejemplo(), t = cambio(q); assert.strictEqual(await instalar(typeof t === 'string' ? t : JSON.stringify(q)), clase, String(cambio)); };
  const E = 'ConfigGame.Combate.Enemigos.DB', N = 'Datos.Escenarios.DB.Ejemplo';
  await malo('Archivo', () => 'hola'); await malo('Archivo', () => 'null'); await malo('Archivo', (q) => { q.Codigo = 'alert(1)'; });
  await malo('Ruta', (q) => { q.Datos['Datos.Anuncios'] = { X: 1 }; }); await malo('Ruta', (q) => { q.Datos['Perfil.Economia'] = { MonedasTotales: 9 }; });
  await malo('Tipo', (q) => { q.Datos[E].Hexaptero_Ejemplo.Stats.Salud.VidaBase = 'mucha'; }); await malo('Tipo', (q) => JSON.stringify(q).replace('"VidaBase":300', '"VidaBase":1e999'));
  await malo('Nombre', (q) => JSON.stringify(q).replace('"Peso":1', '"__proto__":1')); await malo('Nombre', (q) => { q.Nombre = '../x'; });
  await malo('Objeto', (q) => { q.Datos[N].Enemigos[0].NombreObjeto = 'Nada'; }); await malo('Objeto', (q) => { for (const i of 'abc') q.Objetos['E' + i] = { Base: 'Enemigo_Plantilla' }; });
  await malo('Imagen', (q) => { q.Imagenes['Hexaptero_Ejemplo_Idle_0.png'] = 'https://x.y/z.png'; }); await malo('Imagen', (q) => { q.Imagenes['Hexaptero_Ejemplo_Idle_0.png'] = 'data:image/png;base64,AAAA'; });
  await malo('Tamano', (q) => { q.Notas = 'x'.repeat(2e6); });
  assert.strictEqual(await instalar(JSON.stringify(ejemplo())), 'ok');

  p = await nuevo({ page: p }); await hilo(p, 3);
  assert(/^\|mods/.test(await p.evaluate(() => gdjs.projectFireMods.huella())), 'el cooperativo distingue los mods');
  await entrar(p, 'Ejemplo', 0);
  let e = null; for (let i = 0; i < 40 && !e; i++) e = await p.evaluate(() => { robot(20); const o = O('Enemigo_Plantilla')[0]; return o && [N('Stats.Salud.VidaBase', o), o._animator.getCurrentFrame().image]; });
  assert(e && e[0] > 100 && e[1].startsWith('mod:Ejemplo:'), 'sale el enemigo del mod: ' + e);
  const dato = (o, r) => p.evaluate(([n, k]) => { let v = { children: __g.getSceneData('Game').objects.find((x) => x.name === n).variables }; for (const q of k.split('.')) v = v.children.find((c) => c.name === q); return v.value; }, [o, r]);
  assert.strictEqual(await dato('Hexaptero_Primigenio', 'Stats.Ataques.TormentaAlas.Cantidad'), 3);
  await p.evaluate(() => { window.__e = O('Enemigo_Plantilla')[0]; V('Stats.Salud.VidaBase', __e).setNumber(0); });
  assert(await p.evaluate(() => { for (let i = 0; i < 60; i++) { robot(1); if (!O('Enemigo_Plantilla').includes(__e)) return true; } }), 'termina de morir');
  await p.evaluate(() => gdjs.projectFireMods.entrar(__g, 'Bosque'));
  assert.notStrictEqual(await dato('Hexaptero_Primigenio', 'Stats.Ataques.TormentaAlas.Cantidad'), 3, 'los demas niveles no cambian');
  assert(!(await p.evaluate(() => JSON.stringify(__g.getSceneData('Game').objects))).includes('mod:Ejemplo'), 'dibujos originales');

  await p.evaluate(() => localStorage.setItem('AstraflareModsArranque', '1')); p = await nuevo({ page: p }); await hilo(p, 1);
  assert.deepStrictEqual(await p.evaluate(() => [gdjs.projectFireMods.estado.seguro, gdjs.projectFireMods.estado.activos.length, gdjs.projectFireMods.estado.mods.map((m) => m.on)]), [true, 0, [false]]);
  console.log('OK mods');
};
