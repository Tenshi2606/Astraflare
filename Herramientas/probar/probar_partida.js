// Partida en curso (Sistema_Guardado 3): guardar al pausar, retomar, y casos en los que NO debe guardarse o continuarse.
// Uso: exportar (Arquitectura, "Exportar y jugar sin abrir GDevelop") y node Herramientas/probar/jugar.js <carpeta build> Herramientas/probar/probar_partida.js
const assert = require('assert');
module.exports = async ({ nuevo, entrar, hilo }) => {
  let p = await nuevo();
  const ver = () => p.evaluate(() => { const d = localStorage.getItem('GDJS_PartidaEnCurso'); return d && JSON.parse(d).Partida ? JSON.parse(JSON.parse(d).Partida.str) : null; });
  const pausar = () => p.evaluate(() => { V('Temporal.Partida.Flujo.Solicitud').setString('Pausa'); paso(4); V('Temporal.Partida.Flujo.Solicitud').setString('Continuar'); paso(4); });
  const vaciar = () => p.evaluate(() => gdjs.projectFirePartida.borrar());
  await entrar(p, 'Bosque', 1);
  // todas las rutas de la lista existen: si no, se guardaria un 0 sin avisar
  const faltan = await p.evaluate(() => { const c = V('Guardado.Config.Partida').toJSObject(), r = [], ok = (vs, ruta) => { let n = vs, pri = true; for (const k of ruta.split('.')) { if (pri ? !n.has(k) : !n.hasChild(k)) return false; n = pri ? n.get(k) : n.getChild(k); pri = false; } return true; };
    for (const x of c.Escena) if (!ok(sc().getVariables(), x)) r.push(x); for (const x of c.Jugador) if (!ok(O('Jugador')[0].getVariables(), x)) r.push(x); return r; });
  assert.deepStrictEqual(faltan, []);
  await p.evaluate(() => { V('Temporal.Partida.Economia.MonedasTotales').setNumber(77); V('Salud.Salud', O('Jugador')[0]).setNumber(500); });
  await pausar(); let d = await ver(); assert(d && d.Nivel === 'Bosque' && d.Escena['Temporal.Partida.Economia'].MonedasTotales === 77);
  // cooperativo, tutorial, nivel ganado y muerto: no escribe
  for (const [ruta, x] of [['Temporal.Red.Rol', 'Anfitrion'], ['Temporal.Partida.Escenario.Actual', 'Tutorial'], ['Temporal.Combate.Boss.Salida.Estado', 1], ['Temporal.Partida.Estado.Finalizada', 1]]) {
    await vaciar();
    await p.evaluate(([r, y]) => { const v = V(r), a = v.getValue(); v.setValue(y); gdjs.projectFirePartida.guardar(sc()); v.setValue(a); }, [ruta, x]);
    assert.strictEqual(await ver(), null, ruta);
  }
  await p.evaluate(() => { const v = V('Salud.Salud', O('Jugador')[0]); v.setNumber(0); gdjs.projectFirePartida.guardar(sc()); v.setNumber(500); }); assert.strictEqual(await ver(), null);
  // guardado roto, de otro formato, con nivel bloqueado o mejora que ya no existe: se ignora y el progreso sigue
  const leer = (s) => p.evaluate((t) => { gdjs.evtTools.storage.writeStringInJSONFile('PartidaEnCurso', 'Partida', t); return !!gdjs.projectFirePartida.leer(sc()); }, s);
  const con = (f) => { const c = JSON.parse(JSON.stringify(d)); f(c); return JSON.stringify(c); };
  assert(await leer(con(() => 0)));
  for (const t of ['', '{roto', 'null', '[]', '{}', con((c) => { c.Formato = 99; }), con((c) => { c.Nivel = 'NoExiste'; }), con((c) => { c.Nivel = 'Proximamente6'; }), con((c) => { c.Escena['Temporal.Jugador.Mejoras.NivelPorMejora'].Borrada = 2; }), con((c) => { delete c.Jugador; })]) assert(!await leer(t), t.slice(0, 40));
  // un campo que falta en el guardado conserva el valor inicial
  await leer(con((c) => { delete c.Escena['Temporal.Combate.Dorado.Generados']; }));
  p = await nuevo({ page: p }); assert.strictEqual(await p.evaluate(() => { paso(5); return N('Guardado.EnCurso.Hay'); }), 1);
  await p.evaluate(() => V('Guardado.EnCurso.Pedir').setNumber(1)); await entrar(p, 'Bosque', 1);
  assert.deepStrictEqual(await p.evaluate(() => [N('Temporal.Partida.Economia.MonedasTotales'), N('Salud.Salud', O('Jugador')[0]), N('Temporal.Combate.Dorado.Generados'), N('Guardado.EnCurso.Pedir')]), [77, 500, 0, 0]);
  // empezar otra partida desde cero no hereda nada
  await entrar(p, 'Bosque', 1); assert.strictEqual(await p.evaluate(() => N('Temporal.Partida.Economia.MonedasTotales')), 0);
  console.log('OK');
};
