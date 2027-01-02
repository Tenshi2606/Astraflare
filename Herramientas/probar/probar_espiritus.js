// Espiritus: un nivel sin mapa saca solo las variantes con Peso (hoy las hadas); con {Salamandra: 1} en sus datos saca esa criatura, sin tocar eventos.
// Ninguno repite entrada dos veces seguidas si tiene varias, todos se acercan a entre 110 y 330 px del jugador, no lo tocan solos y se van sin dejar nada.
// Uso: node Herramientas/probar/jugar.js <build> Herramientas/probar/probar_espiritus.js
module.exports = async ({ nuevo, entrar }) => {
  const p = await nuevo(); await entrar(p, 'Bosque', 0);
  const r = await p.evaluate(() => {
    const nivel = window.__g.getVariables().get('Datos').getChild('Escenarios').getChild('DB').getChild('Bosque'), fallos = [], tabla = {};
    const q = (j) => { V('Temporal.Partida.Progreso.Distancia').setNumber(1); V('Temporal.Generador.Tier.KillsActuales').setNumber(99); V('Salud.Salud', j).setNumber(N('StatsFinales.Stats.VidaMax', j) * .6); V('Temporal.Jugador.Mejoras.XPCorriente').setNumber(0); j.setX(360); j.setY(1000); };
    const nace = () => { O('Espiritu').forEach((o) => o.deleteFromScene()); V('Temporal.Combate.Espiritus.Tiempo.Proxima').setNumber(.01); for (let i = 0; i < 60 && !O('Espiritu').length; i++) robot(1, q); return O('Espiritu')[0]; };
    const saca = (veces) => { const s = []; for (let n = 0; n < veces; n++) { const h = nace(); s.push(h ? T('Espiritu.Variante', h) + ':' + h.getAnimationName() : 'nada'); } return s; };
    const sin = saca(12); if (!(new Set(sin).size > 1 && sin.every((v) => v.startsWith('Hada')))) fallos.push('sin mapa: ' + sin.join(' '));
    for (const v of ['Salamandra', 'Medusa', 'HadaCadencia', 'HadaRegeneracion']) { const H = nivel.getChild('Espiritus'); for (const k of Object.keys(H.getAllChildren())) H.getChild(k).setNumber(0); H.getChild(v).setNumber(1);
      const E = []; let cerca = 9999, dura = 0; for (let n = 0; n < 8; n++) { const h = nace(); if (!h || T('Espiritu.Variante', h) !== v) { fallos.push(v + ': no sale'); break; } E.push(T('Espiritu.Entrada', h)); if (n > 1) continue;
        let m = 9999, k = 0; for (; k < 240 && O('Espiritu').includes(h); k++) { robot(3, q); const c = O('Jugador_Hitbox')[0]; if (c) m = Math.min(m, Math.hypot(h.getX() - c.getCenterXInScene(), h.getY() - c.getCenterYInScene())); if (N('Espiritu.Estado', h)) { fallos.push(v + ': toca solo'); break; } }
        if (k >= 240) fallos.push(v + ': no se va'); cerca = Math.min(cerca, m); dura = k / 10; if (m < 110 || m > 330) fallos.push(v + ': pasa a ' + Math.round(m) + ' px'); }
      if (E.some((x, i) => i && x === E[i - 1])) fallos.push(v + ': repite entrada ' + E.join(' ')); tabla[v] = { entradas: [...new Set(E)], cerca: Math.round(cerca), dura }; }
    O('Espiritu').forEach((o) => o.deleteFromScene()); robot(2, q); if (O('EspirituCuerpo').length) fallos.push('deja trozos del cuerpo'); return { fallos, tabla };
  });
  console.log(r.fallos.length ? 'FALLO ' + r.fallos.join(' | ') : 'OK espiritus', JSON.stringify(r.tabla)); if (r.fallos.length) process.exitCode = 1;
};
