// Imagenes por nivel (Sistema_Transiciones 0): recorre tramos y jefes de un nivel y falla si aparece un objeto con sus imagenes sin cargar.
// Uso: NIVEL=Bosque node Herramientas/probar/jugar.js <carpeta build> Herramientas/probar/probar_imagenes.js   (SEG = segundos reales, 45 por defecto)
const assert = require('assert'), nivel = process.env.NIVEL || 'Bosque', seg = +(process.env.SEG || 45);
module.exports = async ({ nuevo, entrar, hilo }) => {
  const p = await nuevo(), mb = () => p.evaluate(() => { let n = 0; for (const t of new Set(__g.getImageManager()._loadedTextures._nameToContent.values())) if (t && t.baseTexture) n += t.baseTexture.realWidth * t.baseTexture.realHeight * 4 / 1048576; return Math.round(n); });
  const cargados = () => p.evaluate(() => { const l = __g.getResourceLoader(); return __g.getSceneData('Game').objects.map((o) => o.name).filter((n) => l.areObjectAssetsReady('Game', n)).sort(); });
  await p.evaluate(() => { window.MAL = {}; window.VISTOS = {}; const c = gdjs.RuntimeScene.prototype.createObject; gdjs.RuntimeScene.prototype.createObject = function (n) {
    if (this.getName() === 'Game') { const d = __g.getObjectData('Game', n), im = __g.getImageManager(); VISTOS[n] = 1; for (const r of (d && d.usedResources) || []) if (im._resourceLoader.getResource(r.name)?.kind === 'image' && !im._loadedTextures.getFromName(r.name)) MAL[n] = r.name; } return c.call(this, n); }; });
  await hilo(p, 1); const menu0 = await mb(), t1 = Date.now(); await entrar(p, nivel); const entrada = Date.now() - t1;
  const sobra = await p.evaluate((n) => { const c = gdjs.projectFireCarga.necesarios(__g, n), l = __g.getResourceLoader(); return __g.getSceneData('Game').objects.map((o) => o.name).filter((x) => l.areObjectAssetsReady('Game', x) && !c.includes(x)); }, nivel);
  assert.deepStrictEqual(sobra, []); const juego = await mb(), lista = await cargados(), t0 = Date.now(); let d;
  await p.evaluate(() => { window.BOSS = __g.getSceneData('Game').objectsGroups.find((g) => g.name === 'Grp_Bosses').objects.map((o) => o.name); window.T0 = {}; });
  while (Date.now() - t0 < seg * 1000) { d = await p.evaluate(() => { const e = robot(10, (j) => { V('Salud.Salud', j).setNumber(500); V('Temporal.Generador.Tier.KillsActuales').setNumber(99);
      let jefe = null; for (const n of BOSS) for (const o of O(n)) { jefe = o; T0[n] = (T0[n] || 0) + 1; V('ArmaActual.Stats.Dano', j).setNumber(1); const m = N('Stats.Salud.VidaMax', o); // tres fases y fuera
        if (T0[n] <= 1300) V('Stats.Salud.VidaBase', o).setNumber(m * (T0[n] < 500 ? 1 : T0[n] < 900 ? 0.5 : T0[n] < 1300 ? 0.2 : 0)); }
      if (!jefe) { V('ArmaActual.Stats.Dano', j).setNumber(60); const D = V('Temporal.Partida.Progreso.Distancia'); D.setNumber(D.getAsNumber() + 0.5); } }); return [e, N('Temporal.Partida.Progreso.Distancia') | 0, N('Temporal.Generador.Estado.TierActual'), JSON.stringify(T0)]; });
    if (['Victoria', 'Derrota'].includes(d[0])) break; }
  const mal = await p.evaluate(() => MAL); console.log(nivel, 'menu', menu0, 'MB, partida', juego, 'MB, entrada', entrada, 'ms, cargados', lista.length, '| fin', d.join(' ')); console.log('creados', await p.evaluate((l) => l.filter((n) => VISTOS[n]).length + '/' + l.length + ' sin ver: ' + l.filter((n) => !VISTOS[n]), lista));
  assert.deepStrictEqual(mal, {});
  // reintentar no suelta nada; volver al menu lo suelta todo
  await entrar(p, nivel); assert.deepStrictEqual(await cargados(), lista);
  await p.evaluate(() => { window.__vieja = sc(); V('Escenario.Transiciones.Estado').setString('Reposo'); V('Escenario.Transiciones.Solicitud.Modo').setString('Escena'); V('Escenario.Transiciones.Solicitud.Destino').setString('Menu Principal'); });
  for (let i = 0; i < 100 && !(await p.evaluate(() => { paso(2); return sc() && sc() !== __vieja; })); i++) await new Promise((r) => setTimeout(r, 50));
  await hilo(p, 1); assert.deepStrictEqual(await cargados(), []); console.log('menu al volver', await mb(), 'MB'); assert.deepStrictEqual(await p.evaluate(() => MAL), {});
  const e = [...new Set(p.errores)].filter((x) => !/Bitmap|TUNNEL|decod/i.test(x)); console.log(e.slice(0, 4)); console.log('OK');
};
