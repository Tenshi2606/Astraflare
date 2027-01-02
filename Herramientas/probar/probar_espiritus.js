// Espiritus: un nivel sin mapa saca solo las variantes con Peso (hoy las hadas); con {Salamandra: 1} en sus datos saca esa criatura, sin tocar eventos.
// Uso: node Herramientas/probar/jugar.js <build> Herramientas/probar/probar_espiritus.js
module.exports = async ({ nuevo, entrar }) => {
  const p = await nuevo(); await entrar(p, 'Bosque', 0);
  const r = await p.evaluate(() => {
    const nivel = window.__g.getVariables().get('Datos').getChild('Escenarios').getChild('DB').getChild('Bosque');
    const q = (j) => { V('Temporal.Partida.Progreso.Distancia').setNumber(1); V('Salud.Salud', j).setNumber(N('StatsFinales.Stats.VidaMax', j)); V('Temporal.Jugador.Mejoras.XPCorriente').setNumber(0); V('Temporal.Combate.Espiritus.Tiempo.Proxima').setNumber(.01); };
    const saca = (veces) => { const s = []; for (let n = 0; n < veces; n++) { O('Espiritu').forEach((o) => o.deleteFromScene()); for (let i = 0; i < 60 && !O('Espiritu').length; i++) robot(5, q); const h = O('Espiritu')[0]; s.push(h ? T('Espiritu.Variante', h) + ':' + h.getAnimationName() : 'nada'); } return s; };
    const sin = saca(12); nivel.getChild('Espiritus').getChild('Salamandra').setNumber(1); return { sin, con: saca(4) };
  });
  const ok = new Set(r.sin).size > 1 && r.sin.every((v) => v.startsWith('Hada')) && r.con.every((v) => v.startsWith('Salamandra:'));
  console.log(ok ? 'OK espiritus' : 'FALLO', JSON.stringify(r)); if (!ok) process.exitCode = 1;
};
