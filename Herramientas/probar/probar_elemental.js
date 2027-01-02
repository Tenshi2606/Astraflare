// Mundo Elemental dentro del juego: cada sinergia cambia su bala desde su tramo y no antes, y las ayudas de fuego curan o protegen y se acaban.
// Uso: node Herramientas/probar/jugar.js <build> Herramientas/probar/probar_elemental.js
module.exports = async ({ nuevo, entrar }) => {
  const p = await nuevo(); await entrar(p, 'TestElemental', 0);
  const r = await p.evaluate(() => {
    const fallos = [], C = 'Temporal.Combate.Proyectiles', DB = V('ConfigGame.Combate.Proyectiles.DB'), R = V('ConfigGame.Combate.Sinergias.DB');
    const nivel = window.__g.getVariables().get('Datos').getChild('Escenarios').getChild('DB').getChild('TestElemental'), mapa = nivel.getChild('Sinergias');
    let d = 1; const fijo = (j) => { V('Temporal.Partida.Progreso.Distancia').setNumber(d); V('ArmaActual.Stats.Dano', j).setNumber(0); V('Temporal.Jugador.Mejoras.XPCorriente').setNumber(0); j.setX(60); j.setY(1230); for (const g of gdjs.evtTools.object ? ['Medusa_Abisal', 'Mantarraya_Tormentosa', 'Escarabajo_Glacial', 'Golem_Basalto', 'Ave_Vendaval', 'Tortuga_Mareas', 'Burbuja_Abisal'] : []) O(g).forEach((o) => o.deleteFromScene()); };
    const pide = (tipo, x, y) => { const n = V(C + '.ColaN'), c = V(C + '.Cola').getChild(String(n.getAsNumber())); c.getChild('Tipo').setString(tipo); c.getChild('X').setNumber(x); c.getChild('Y').setNumber(y); c.getChild('Angulo').setNumber(90); c.getChild('Cantidad').setNumber(1); c.getChild('Cono').setNumber(0); c.getChild('Velocidad').setNumber(0); c.getChild('Dano').setNumber(1); c.getChild('Fuente').setString('Golem_Basalto'); n.add(1); };
    const balas = () => [...O('ProyectilesEnemigos'), ...O('MarcasProyectil')];
    const socia = (e) => { for (const k of Object.keys(DB.getAllChildren())) { const b = DB.getChild(k); if (b.hasChild('Elemento') && b.getChild('Elemento').getAsString() === e && !b.hasChild('Potente') && !b.hasChild('Objeto') && b.getChild('Inofensivo').getAsNumber() !== 1 && !b.hasChild('Tramos')) return k; } };
    const choca = (a, b, sale) => { balas().forEach((o) => o.deleteFromScene()); robot(6, fijo); pide(a, 360, 500); pide(b, 360, 505); let si = false; robot(12, (j) => { fijo(j); si = si || balas().some((o) => T('Extra.Control.Tipo', o) === sale); }); return si; };
    for (const k of Object.keys(R.getAllChildren())) { const g = R.getChild(k); if (!g.hasChild('Cambia')) continue;
      const a = Object.keys(g.getChild('Cambia').getAllChildren())[0], sale = g.getChild('Cambia').getChild(a).getAsString(), b = socia(g.getChild('Con').getAsString()), t = mapa.getChild(k).getAsNumber();
      d = 150 * t + 5; robot(200, fijo); if (!choca(a, b, sale)) fallos.push(`${k}: ${a} con ${b} no da ${sale}`);
      d = 150 * t - 20; robot(200, fijo); if (choca(a, b, sale)) fallos.push(`${k}: reacciona antes de su tramo`); }
    // ayudas: cada variante por turno
    d = 1; const ay = {};
    for (const v of ['Salamandra', 'Medusa']) { const H = nivel.getChild('Espiritus'); for (const k of ['Salamandra', 'Medusa']) H.getChild(k).setNumber(k === v ? 1 : 0); O('Espiritu').forEach((o) => o.deleteFromScene()); const J = O('Jugador')[0], vida = () => N('Salud.Salud', J), tope = N('StatsFinales.Stats.VidaMax', J);
      const q = (j) => { fijo(j); V('Salud.Salud', j).setNumber(tope * .4); }; for (let i = 0; i < 400 && !O('Espiritu').length; i++) robot(10, q);
      const h = O('Espiritu')[0]; if (!h) { fallos.push(v + ': no sale'); continue; } if (T('Espiritu.Variante', h) !== v) fallos.push('sale ' + T('Espiritu.Variante', h));
      for (let i = 0; i < 200 && N('Espiritu.Estado', h) !== 1; i++) robot(1, (j) => { q(j); const c = O('Jugador_Hitbox')[0]; h.setX(h.getX() + c.getCenterXInScene() - h.getCenterXInScene()); V('Espiritu.BaseY', h).add(c.getCenterYInScene() - h.getCenterYInScene()); });
      const antes = vida(); let prot = 0, n = 0; robot(150, (j) => { V('Temporal.Partida.Progreso.Distancia').setNumber(1); prot = Math.max(prot, 1 - N('Temporal.Jugador.Defensa.Mods.Ayuda')); balas().forEach((o) => o.deleteFromScene()); }); ay[v] = { escala: +h.getScale().toFixed(2), cura: +((vida() - antes) / tope).toFixed(3), prot };
      for (n = 0; n < 60 && O('Espiritu').includes(h); n++) robot(10, (j) => { fijo(j); V('Salud.Salud', j).setNumber(tope); }); if (n >= 60) fallos.push(v + ': no se va'); robot(5, fijo);
      if (1 - N('Temporal.Jugador.Defensa.Mods.Ayuda') > .01) fallos.push(v + ': la proteccion no se acaba'); }
    if (!(ay.Salamandra && ay.Salamandra.prot > .4)) fallos.push('Salamandra no protege'); if (!(ay.Medusa && ay.Medusa.cura > .15)) fallos.push('Medusa no cura');
    return { fallos, ay };
  });
  console.log(r.fallos.length ? 'FALLO ' + r.fallos.join(' | ') : 'OK sinergias y ayudas', JSON.stringify(r.ay)); if (r.fallos.length) process.exitCode = 1;
};
