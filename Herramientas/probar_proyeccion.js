// Guion de jugar.js: la Carta de amor en tiempo real (carga, rayo, pausa, final junto a la cancion, cola de dos, corte y sin sonido).
module.exports = async ({ nuevo, hilo, foto, entrar }) => {
  const p = await nuevo({ escala: 2, preview: process.env.PREV }); await entrar(p, process.env.NIVEL || 'Bosque', 6);
  await p.evaluate(() => { window.quita = true; window.real = (ms, cada) => new Promise((ok) => { const t0 = performance.now(); let t = t0; const f = () => { const n = performance.now(); if (n - t >= 16) { V('Salud.Salud', O('Jugador')[0]).setNumber(500); if (window.quita) for (const n of ['OrbeXP','TableroCartas']) for (const o of O(n).slice()) o.deleteFromScene(sc()); paso(1, Math.min(60, n - t)); t = n; if (cada) cada((n - t0) / 1000); } n - t0 < ms ? setTimeout(f, 4) : ok(); }; f(); });
    window.est = () => { const m = gdjs.projectFireMusic, h = O('Hab_Proyeccion'); return { e: T('Temporal.Partida.Flujo.MenuEstado'), T: +N('Temporal.Musica.Especial.T').toFixed(2), id: T('Temporal.Musica.Especial.Id'), n: h.map((o) => o.getAnimationName() + ':' + Math.round(o.getX()) + ',' + Math.round(o.getY()) + ' ' + Math.round(o.getWidth()) + 'x' + Math.round(o.getHeight()) + ' op' + o.getOpacity()), son: m.esp ? [m.esp.s.playing(), +(+m.esp.s.getSeek()).toFixed(2)] : 0, fondo: +m.vol.toFixed(1), pend: N('Temporal.Jugador.Proyeccion.Pendientes') }; }; });
  const e = () => p.evaluate(() => JSON.stringify(est()));
  await p.evaluate(() => real(1000));  console.log('antes', await e());
  // recogida real: carta sobre el jugador
  await p.evaluate(() => { const c = sc().createObject('CartaAmor'), j = O('Jugador')[0]; c.setPosition(j.getX(), j.getY() - 260); c.setZOrder(5); });
  await p.evaluate(() => real(100)); 
  const ini = Date.now(); await p.evaluate(() => { const c = O('CartaAmor')[0], j = O('Jugador')[0]; c.setPosition(j.getX(), j.getY()); });
  await p.evaluate(() => real(400)); console.log('carga', await e()); 
  await p.evaluate(() => real(1500, () => { const j = O('Jugador')[0]; j.setX(j.getX() + 1); })); console.log('rayo', await e()); 
  await p.evaluate(() => { V('Temporal.Partida.Flujo.MenuEstado').setString('Pausa'); return real(900); }); console.log('pausa', await e());
  await p.evaluate(() => { V('Temporal.Partida.Flujo.MenuEstado').setString('Jugando'); return real(500); }); console.log('sigue', await e());
  const r = await p.evaluate(async () => { let fin = null, ult = null, sil = null; await real(9000, (t) => { const m = gdjs.projectFireMusic, h = O('Hab_Proyeccion').length; if (m.esp) { window._s = m.esp.s; if (m.esp.s.playing()) ult = +m.esp.s.getSeek().toFixed(3); } if (!h && fin === null) fin = [t, ult]; if (window._s && !window._s.playing() && sil === null) sil = t; }); return { finRayo: fin, silencio: sil }; });
  console.log('final', r, await e());
  // cortes: caida de la partida a mitad
  await p.evaluate(() => { V('Temporal.Jugador.Proyeccion.Pendientes').setNumber(2); return real(1500); }); console.log('dos', await e());
  await p.evaluate(() => { V('Temporal.Combate.LimpiezaHabilidades.Solicitud').setNumber(1); return real(60); }); console.log('corte', await e());
  await p.evaluate(() => real(1500)); console.log('siguiente', await e());
  // sin sonido
  await p.evaluate(() => { V('Perfil.Audio.Musica').setNumber(0); V('Temporal.Combate.LimpiezaHabilidades.Solicitud').setNumber(1); return real(300); });
  await p.evaluate(() => { V('Temporal.Jugador.Proyeccion.Pendientes').setNumber(1); return real(2000); }); console.log('mudo', await e());
  await p.evaluate(() => real(7000)); console.log('mudo fin', await e());
  console.log([...new Set(p.errores)].filter((x) => !/texture|Bitmap|TUNNEL/.test(x)).slice(0, 8));
};
