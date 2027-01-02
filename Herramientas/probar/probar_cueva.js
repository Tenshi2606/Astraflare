// Juega un nivel entero con un piloto simple (sigue al enemigo mas bajo y se aparta a los lados) y resume su balance. La vida se repone: mide golpes, no muertes.
// Uso: NIVEL=Cueva FUERZA=media node Herramientas/probar/jugar.js <build> Herramientas/probar/probar_cueva.js   (FUERZA = poca | media | mucha)
module.exports = async ({ nuevo, entrar }) => {
  const NIVEL = process.env.NIVEL || 'Cueva', F = process.env.FUERZA || 'media', p = await nuevo(); await entrar(p, NIVEL, 0);
  const r = await p.evaluate((F) => {
    const J = O('Jugador')[0], M = V('Datos.Mejoras.DB').getAllChildren();
    if (F === 'mucha') for (const k in M) { const m = M[k], c = m.getChild('Categoria').getAsString(); if (c !== 'Habilidad' && c !== 'Pasiva') continue;
      V('Temporal.Jugador.Mejoras.NivelPorMejora').getChild(k).setNumber(3); const n = m.getChild('Niveles').getAllChildrenArray(), s = m.getChild('Stat').getAsString();
      if (s) V('MejorasRun.Bonos', J).getChild(s).setNumber(n.length ? n[Math.min(2, n.length - 1)].getChild('Valor').getAsNumber() || 3 : m.getChild('Valor').getAsNumber() * 3); }
    const grupo = (e) => sc().getObjects(e) || [], ids = Object.keys(V('ConfigGame.Combate.Enemigos.DB').getAllChildren()), jefes = ['TroncoAeronautico', 'BroteGuardian', 'Hexaptero_Primigenio', 'Corazon_Bosque', 'Matriarca_Naturaleza', 'Cangrejo_Colosal', 'Coloso_Geodico'];
    const tramos = {}, fin = { golpes: 0, dano: 0, jefes: [] }; let n = 0, vivos = new Set();
    for (; n < 30 * 520 && !N('Temporal.Partida.Estado.Finalizada'); n++) {
      let enemigo = null, cuantos = 0, comb = [];
      for (const t of ids) for (const o of grupo(t)) { cuantos++; comb.push(t); const y = o.getY(); if (y > 0 && y < 800 && T('Comportamientos.Estado', o) !== 'Retirando' && (!enemigo || y > enemigo.getY())) enemigo = o; }
      const boss = jefes.map((b) => grupo(b)[0]).find(Boolean); if (boss) { enemigo = boss; if (!fin.jefes.some((x) => x[0] === boss.getName())) fin.jefes.push([boss.getName(), Math.round(N('Temporal.Partida.Progreso.Distancia')), Math.round(n / 30)]); }
      let golpe = 0;
      robot(1, (j) => { golpe = 500 - N('Salud.Salud', j); V('Salud.Salud', j).setNumber(500); if (F === 'poca') V('Temporal.Jugador.Mejoras.XPCorriente').setNumber(0);
        if (enemigo) j.setX(Math.max(90, Math.min(630, enemigo.getCenterXInScene() + 15 * Math.sin(n / 19)))); else j.setX(360 + 220 * Math.sin(n / 45)); j.setY(1040); });
      const i = N('Temporal.Generador.Estado.TierActual'), t = tramos[i] || (tramos[i] = { s: 0, g: 0, balas: 0, maxBalas: 0, vivos: 0, m: 0, elite: 0, combos: 0 });
      t.s += 1 / 30; if (n > 1 && golpe > 1) { t.g++; fin.golpes++; fin.dano += golpe; }
      const b = grupo('ProyectilesEnemigos').length; t.maxBalas = Math.max(t.maxBalas, b); t.balas += b;
      if (n % 3 === 0) { t.vivos += cuantos; t.m++; const s = new Set(comb); if ([['Ciempies_Celeste', 'Polilla_Geoda', 'Sifon_Luminico'], ['Cangrejo_Cuarzo', 'Mantis_Prismatica', 'Polilla_Geoda'], ['Ciempies_Celeste', 'Cangrejo_Cuarzo', 'Sifon_Luminico']].some((x) => x.every((e) => s.has(e)))) t.combos++; }
    }
    fin.seg = Math.round(n / 30); fin.gano = N('Temporal.Partida.Estado.Finalizada'); fin.dist = Math.round(N('Temporal.Partida.Progreso.Distancia')); fin.nivelXP = Object.values(V('Temporal.Jugador.Mejoras.NivelPorMejora').getAllChildren()).reduce((a, v) => a + v.getAsNumber(), 0);
    fin.tramos = Object.entries(tramos).map(([i, t]) => [+i, Math.round(t.s), t.g, Math.round(t.balas / t.s / 30), t.maxBalas, +(t.vivos / Math.max(1, t.m)).toFixed(1), t.combos]);
    return fin;
  }, F);
  console.log(NIVEL, F, JSON.stringify(r));
  console.log([...new Set(p.errores)].filter((x) => !/Bitmap|TUNNEL|audio|resource ""|named ""|format/i.test(x)).slice(0, 3));
};
