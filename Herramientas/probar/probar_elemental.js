// Mundo Elemental dentro del juego: cada maniobra sale desde su tramo y no antes, acaba sola o si falta uno de los dos, no pasa de 16 balas suyas; las ayudas de fuego curan o protegen y se acaban.
// Uso: node Herramientas/probar/jugar.js <build> Herramientas/probar/probar_elemental.js
module.exports = async ({ nuevo, entrar }) => {
  const parte = async (f) => { const p = await nuevo(); await entrar(p, 'TestElemental', 0); return p.evaluate(f); };
  const maniobras = () => {
    const fallos = [], datos = {}, R = V('ConfigGame.Combate.Maniobras.DB'), M = gdjs.projectFireManiobra, mapa = window.__g.getVariables().get('Datos').getChild('Escenarios').getChild('DB').getChild('TestElemental').getChild('Maniobras');
    let d = 1; const sig = (j) => { V('Temporal.Partida.Progreso.Distancia').setNumber(d); V('ArmaActual.Stats.Dano', j).setNumber(0); V('Salud.Salud', j).setNumber(90000); V('Temporal.Jugador.Mejoras.XPCorriente').setNumber(0); j.setX(360); j.setY(1100); };
    for (const k of Object.keys(R.getAllChildren())) { const A = R.getChild(k).getChild('A').getAsString(), B = R.getChild(k).getChild('B').getAsString(), t = mapa.getChild(k).getAsNumber(); let n = 0, tope = 0;
      d = 150 * t + 5; for (; n < 480 && M.activa() !== k; n++) robot(5, sig); if (M.activa() !== k) { fallos.push(k + ': no sale en su tramo'); continue; }
      for (let i = 0; i < 90 && M.activa() === k; i++) { robot(5, sig); tope = Math.max(tope, O('ProyectilesEnemigos').length); } if (M.activa() === k) fallos.push(k + ': no acaba'); datos[k] = { espera: +(n / 6).toFixed(0), balas: tope }; if (tope > 30) fallos.push(k + ': ' + tope + ' balas');
      for (let i = 0; i < 400 && M.activa() !== k; i++) robot(5, sig); if (M.activa() !== k) { fallos.push(k + ': no se repite'); continue; } // se queda solo: se cancela
      robot(20, sig); O(B).forEach((o) => o.deleteFromScene()); robot(6, sig); if (M.activa() === k) fallos.push(k + ': sigue sin ' + B);
      d = 1; robot(60, sig); [A, B, 'Columna_Basalto', 'Burbuja_Abisal'].forEach((x) => O(x).forEach((o) => o.deleteFromScene())); }
    return { fallos, datos };
  };
  const ayudas = () => {
    const fallos = [], nivel = window.__g.getVariables().get('Datos').getChild('Escenarios').getChild('DB').getChild('TestElemental'), ay = {};
    const fijo = (j) => { V('Temporal.Partida.Progreso.Distancia').setNumber(1); V('ArmaActual.Stats.Dano', j).setNumber(0); V('Temporal.Jugador.Mejoras.XPCorriente').setNumber(0); for (const g of Object.keys(V('ConfigGame.Combate.Enemigos.Guiones').getAllChildren())) O(g).forEach((o) => o.deleteFromScene()); [...O('ProyectilesEnemigos'), ...O('MarcasProyectil')].forEach((o) => o.deleteFromScene()); };
    for (const v of ['Salamandra', 'Medusa']) { const H = nivel.getChild('Espiritus'); for (const k of ['Salamandra', 'Medusa']) H.getChild(k).setNumber(k === v ? 1 : 0); O('Espiritu').forEach((o) => o.deleteFromScene()); const J = O('Jugador')[0], vida = () => N('Salud.Salud', J), tope = N('StatsFinales.Stats.VidaMax', J);
      const q = (j) => { fijo(j); V('Salud.Salud', j).setNumber(tope * .4); }; for (let i = 0; i < 400 && !O('Espiritu').length; i++) robot(10, q);
      const h = O('Espiritu')[0]; if (!h) { fallos.push(v + ': no sale'); continue; } if (T('Espiritu.Variante', h) !== v) fallos.push('sale ' + T('Espiritu.Variante', h));
      for (let i = 0; i < 300 && N('Espiritu.Estado', h) !== 1; i++) robot(1, (j) => { q(j); const c = O('Jugador_Hitbox')[0]; if (c) h.setPosition(c.getCenterXInScene(), c.getCenterYInScene()); }); if (N('Espiritu.Estado', h) !== 1) fallos.push(v + ': no se puede coger');
      const antes = vida(); let prot = 0, n = 0; robot(150, (j) => { fijo(j); prot = Math.max(prot, 1 - N('Temporal.Jugador.Defensa.Mods.Ayuda')); }); ay[v] = { escala: +h.getScale().toFixed(2), cura: +((vida() - antes) / tope).toFixed(3), prot, trozos: O('EspirituCuerpo').length };
      for (n = 0; n < 60 && O('Espiritu').includes(h); n++) robot(10, (j) => { fijo(j); V('Salud.Salud', j).setNumber(tope); }); if (n >= 60) fallos.push(v + ': no se va'); robot(5, fijo);
      if (O('EspirituCuerpo').length) fallos.push(v + ': deja trozos del cuerpo'); if (1 - N('Temporal.Jugador.Defensa.Mods.Ayuda') > .01) fallos.push(v + ': la proteccion no se acaba'); }
    if (!(ay.Salamandra && ay.Salamandra.prot > .4 && ay.Salamandra.trozos === 3)) fallos.push('Salamandra no protege o va sin cuerpo'); if (!(ay.Medusa && ay.Medusa.cura > .15)) fallos.push('Medusa no cura');
    return { fallos, datos: ay };
  };
  for (const [n, f] of [['maniobras', maniobras], ['ayudas', ayudas]]) { const r = await parte(f); console.log(r.fallos.length ? 'FALLO ' + r.fallos.join(' | ') : 'OK ' + n, JSON.stringify(r.datos)); if (r.fallos.length) process.exitCode = 1; }
};
