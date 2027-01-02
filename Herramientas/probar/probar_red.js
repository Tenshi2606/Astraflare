// Prueba del modulo de red (externo Red_Conexion) sin abrir el juego: dos telefonos simulados con las variables y datos reales
// de Astraflare.json y una red en memoria. Uso: node Herramientas/probar/probar_red.js
// Tambien sirve de banco para el navegador: Banco(gdjs, proyecto) solo necesita gdjs.evtTools.p2p.
"use strict";
const reloj = { t: 1e6 };

function Banco(gdjs, proyecto) {
  class Var {
    constructor(d) {
      this.t = (d && d.type) || "number"; this.x = d && d.value !== undefined ? d.value : 0; this.h = new Map();
      if (d && d.children) d.children.forEach((c, i) => this.h.set(this.t === "array" ? String(i) : c.name, new Var(c)));
    }
    getType() { return this.t; }
    getChild(k) { k = String(k); if (!this.h.has(k)) { if (this.t !== "array") this.t = "structure"; this.h.set(k, new Var()); } return this.h.get(k); }
    hasChild(k) { return this.h.has(k); }
    getChildrenCount() { return this.h.size; }
    getChildAt(i) { return [...this.h.values()][i]; }
    getAsNumber() { const n = typeof this.x === "string" ? parseFloat(this.x) : Number(this.x); return isNaN(n) ? 0 : n; }
    getAsString() { return String(this.x); }
    getAsBoolean() { return !!this.x; }
    setNumber(n) { this.t = "number"; this.x = n; } setString(s) { this.t = "string"; this.x = s; } setBoolean(b) { this.t = "boolean"; this.x = b; }
    add(n) { this.setNumber(this.getAsNumber() + n); } sub(n) { this.add(-n); }
    fromJSObject(o) { this.h = new Map(); this.x = 0; if (o !== null && typeof o === "object") { this.t = Array.isArray(o) ? "array" : "structure"; for (const k of Object.keys(o)) { const c = new Var(); c.fromJSObject(o[k]); this.h.set(k, c); } } else { this.t = typeof o; this.x = o; } return this; }
    toJSObject() { return this.t === "structure" ? Object.fromEntries([...this.h].map(([k, c]) => [k, c.toJSObject()])) : this.t === "array" ? [...this.h.values()].map((c) => c.toJSObject()) : this.x; }
  }
  class Vars {
    constructor(l) { this.m = new Map(l.map((d) => [d.name, new Var(d)])); }
    get(k) { if (!this.m.has(k)) this.m.set(k, new Var()); return this.m.get(k); }
    has(k) { return this.m.has(k); }
  }
  let ids = 1;
  class Obj {
    constructor(d, sc) { this.d = d; this.sc = sc; this.id = ids++; this.vars = new Vars(d.variables || []); Object.assign(this, { x: 0, y: 0, a: 0, sx: 1, sy: 1, o: 255, z: 0, c: "255;255;255", an: "Idle", capa: "", oculto: false }); this.cb = [];
      // Un emisor de particulas no tiene escala, opacidad, color ni animacion
      if (d.type === "ParticleSystem::ParticleEmitter") { for (const k of ["getScaleX", "getScaleY", "setScaleX", "setScaleY", "getOpacity", "setOpacity", "getColor", "setColor", "getAnimationName", "setAnimationName"]) this[k] = undefined; this.flujo = 45; this.getFlow = () => this.flujo; this.setFlow = (v) => { this.flujo = v; }; } }
    getLayer() { return this.capa; } setLayer(c) { this.capa = c; } isHidden() { return this.oculto; }
    getName() { return this.d.name; } getVariables() { return this.vars; }
    getX() { return this.x; } getY() { return this.y; } setX(v) { this.x = v; } setY(v) { this.y = v; } setPosition(x, y) { this.x = x; this.y = y; }
    getCenterXInScene() { return this.x; } getCenterYInScene() { return this.y; } getWidth() { return 80; } getHeight() { return 80; } getAABBBottom() { return this.y + 40; }
    getAngle() { return this.a; } setAngle(v) { this.a = v; } getScaleX() { return this.sx; } getScaleY() { return this.sy; } setScaleX(v) { this.sx = v; } setScaleY(v) { this.sy = v; } setScale(v) { this.sx = this.sy = v; }
    getOpacity() { return this.o; } setOpacity(v) { this.o = v; } getZOrder() { return this.z; } setZOrder(v) { this.z = v; } getColor() { return this.c; } setColor(v) { this.c = v; }
    getAnimationName() { return this.an; } setAnimationName(v) { this.an = v; } registerDestroyCallback(f) { this.cb.push(f); }
    resetTimer() { this.t0 = 0; } getTimerElapsedTimeInSeconds() { return 1; }
    getString() { return this.texto || ""; } isEffectEnabled(n) { return !!(this.fx && this.fx[n]); } enableEffect(n, b) { (this.fx = this.fx || {})[n] = b; }
    deleteFromScene() { this.sc.objs = this.sc.objs.filter((o) => o !== this); this.cb.forEach((f) => f()); }
  }
  const game = { vars: new Vars(proyecto.variables), getVariables() { return this.vars; }, getGameData: () => proyecto };
  function Escena(nombre) {
    const L = proyecto.layouts.find((l) => l.name === nombre), defs = new Map([...proyecto.objects, ...L.objects].map((o) => [o.name, o]));
    const sc = {
      objs: [], vars: new Vars(L.variables), primero: true, getName: () => nombre, getGame: () => game, getVariables: () => sc.vars,
      getObjects: (n) => sc.objs.filter((o) => o.d.name === n), createObject: (n) => { if (!defs.has(n)) return null; const o = new Obj(defs.get(n), sc); sc.objs.push(o); return o; },
      isObjectRegistered: (n) => defs.has(n), registerObject: (d) => defs.set(d.name, d), hasLayer: (n) => L.layers.some((l) => l.name === n),
      getElapsedTime: () => 50, getTimeManager: () => ({ isFirstFrame: () => sc.primero })
    };
    return sc;
  }
  gdjs.LinksManager = { getManager: () => ({ linkObjects: (a, b) => { (a.lk = a.lk || []).push(b); }, removeLinkBetween: (a, b) => { a.lk = (a.lk || []).filter((x) => x !== b); } }) };
  gdjs.evtTools.sound = { playSound: (sc, archivo) => b.sonidos.push(archivo) };
  gdjs.evtTools.camera = { setCameraZoom() {}, setCameraX() {}, setCameraY() {} };
  const codigo = (function busca(es) { for (const e of es) { if (e.type.endsWith("JsCode")) return e.inlineCode; const r = busca(e.events || []); if (r) return r; } })(proyecto.externalEvents.find((e) => e.name === "Red_Conexion").events);
  const caja = {}, almacen = { getItem: (k) => (k in caja ? caja[k] : null), setItem: (k, x) => { caja[k] = String(x); }, removeItem: (k) => { delete caja[k]; } }; // un almacen por telefono
  // Los modulos comunes del juego (dano, objetivos), en el orden en que los enlaza Sistema_ReferenciasJs: los usa la red para saber a que apuntan las esferas.
  (function modulos(es) { for (const e of es) { if (e.type.endsWith("Link")) { const h = proyecto.externalEvents.find((x) => x.name === e.target); if (h) modulos(h.events); continue; } if (e.type.endsWith("JsCode")) new Function("gdjs", "runtimeScene", [].concat(e.inlineCode).join("\n"))(gdjs, null); modulos(e.events || []); } })(proyecto.externalEvents.find((e) => e.name === "Sistema_ReferenciasJs").events);
  gdjs.projectFireMods = { huella: () => "" }; // sin mods: Sistema_Mods se prueba en probar_mods.js
  const paso = new Function("gdjs", "runtimeScene", "localStorage", (Array.isArray(codigo) ? codigo.join("\n") : codigo));
  const G = (n) => proyecto.layouts.find((l) => l.name === "Game").objectsGroups.find((g) => g.name === n).objects.map((o) => o.name);
  const CLASES = [["Enemigo", G("Grp_Enemigos")], ["Jefe", G("Grp_Bosses")], ["Pieza", ["PiezaBoss"]], ["Proyectil", G("Grp_ProyectilesEnemigos")], ["Colectable", G("Grp_Colectables")], ["Decorado", G("Grp_RedDecorado")]], ECOS = [...G("Grp_RedEco"), ...G("Grp_HabilidadesEntidades")];
  const b = {
    sc: null, gdjs, sonidos: [], desfase: 0,
    v(r, dentro) { const p = r.split("."); let x = (dentro ? dentro.vars : p[0] === "Temporal" || p[0] === "ConfigGame" ? b.sc.vars : game.vars).get(p[0]); for (const k of p.slice(1)) x = x.getChild(k); return x; },
    n: (r, d) => b.v(r, d).getAsNumber(), s: (r, d) => b.v(r, d).getAsString(),
    abrir(nombre) { b.v("Escenario.Transiciones.Solicitud.Destino").setString(""); b.sc = Escena(nombre); if (nombre === "Game") { const j = b.sc.createObject("Jugador"); j.setPosition(360, 1000); b.sc.createObject("Jugador_Hitbox"); b.v("Salud.Salud", j).setNumber(1000); b.v("StatsFinales.Stats.VidaMax", j).setNumber(1000); b.v("Temporal.Partida.Flujo.MenuEstado").setString("Jugando"); b.v("Temporal.Jugador.Mejoras.NivelActual").setNumber(1); b.v("Temporal.Partida.Escenario.Actual").setString(b.s("Escenario.EscenarioSeleccionado")); } },
    // Lo minimo de los eventos del juego que la red necesita: Combate_Dano y Recompensas_Colectables.
    juego() {
      const M = "Temporal.Jugador.Mejoras."; // Jugador_HabilidadesMejoras 2: subir sin abrir cartas
      if (b.n("Temporal.Red.Adelantar") === 1 && b.n(M + "XPCorriente") >= b.n(M + "XPRequerido")) { b.v(M + "NivelActual").add(1); b.v(M + "CartasPendientes").add(1); }
      if (b.s("Temporal.Partida.Flujo.MenuEstado") !== "Jugando") return;
      for (const o of b.sc.objs.filter((o) => CLASES[0][1].includes(o.d.name) || CLASES[1][1].includes(o.d.name))) {
        const p = b.v("Stats.Salud.Dano.Pendiente", o);
        if (p.getAsNumber() > 0) { b.v("Stats.Salud.VidaBase", o).sub(p.getAsNumber()); b.v("Temporal.Partida.Resultados.Combate.DanoCausado").add(p.getAsNumber()); p.setNumber(0); }
      }
      for (const o of b.sc.getObjects("Espiritu")) if (b.n("Espiritu.Estado", o) === 0 && o.tocada) { b.v("Espiritu.Estado", o).setNumber(1); b.hadas = (b.hadas || 0) + 1; }
      for (const o of b.sc.objs.filter((o) => CLASES[4][1].includes(o.d.name))) {
        const ya = b.v("Colectable.YaRecogida", o);
        if (o.fin) { if (--o.fin === 0) o.deleteFromScene(); } else if (b.n("Colectable.Red", o) === 1 && !ya.getAsBoolean()) { ya.setBoolean(true); o.fin = 8; b.botin = (b.botin || 0) + 1; }
      }
    },
    fotograma(logica) { const real = Date.now; Date.now = () => real() + b.desfase; try { b.correr(logica); } finally { Date.now = real; } },
    correr(logica) {
      paso(gdjs, b.sc, almacen);
      if (b.n("Temporal.Red.Sala.PedirServidor") === 1) gdjs.evtTools.p2p.useDefaultBrokerServer();
      if (logica) logica(b);
      if (b.sc.getName() === "Game") { b.juego(); gdjs.astraRed.emisiones(b.sc); b.v("Temporal.Combate.Proyectiles.ColaN").setNumber(0); for (const [c, l] of CLASES) gdjs.astraRed.capturar(b.sc, c, b.sc.objs.filter((o) => l.includes(o.d.name)));
        const hada = (e) => b.sc.getObjects("Espiritu").filter((o) => b.n("Espiritu.Estado", o) === e);
        gdjs.astraRed.capturar(b.sc, "Espiritu", hada(0)); gdjs.astraRed.ecos(b.sc, b.sc.objs.filter((o) => ECOS.includes(o.d.name))); gdjs.astraRed.ecos(b.sc, hada(1)); }
      gdjs.astraRed.envio(b.sc); b.sc.primero = false;
    }
  };
  return b;
}

// Guion comun a la red en memoria y a la real: avanzar(segundos) hace correr los dos telefonos.
async function guion(A, B, avanzar, cortar) {
  const ok = (c, t) => { if (!c) throw new Error("FALLO: " + t); console.log("ok  " + t); };
  const golpe = (f) => { B.logica = () => { B.logica = null; f(); }; }; // como en el juego: el dano ocurre a mitad del fotograma
  B.desfase = 5e6; // los relojes de dos telefonos nunca coinciden
  A.abrir("Menu Principal"); B.abrir("Menu Principal");
  A.v("Temporal.Red.Sala.Pedido").setString("Crear"); await avanzar(4);
  const cod = A.s("Temporal.Red.Sala.Codigo");
  ok(A.s("Temporal.Red.Sala.Estado") === "Esperando" && cod.length === 6, "crear sala da un codigo de 6");
  const ent = B.sc.createObject("RedEntrada");
  ent.texto = "abc"; B.v("Temporal.Red.Sala.Pedido").setString("Unirse"); await avanzar(0.3);
  ok(B.s("Temporal.Red.Aviso") === "Red_CodigoMal", "codigo mal escrito se rechaza");
  ent.texto = cod.toLowerCase(); B.v("Temporal.Red.Sala.Pedido").setString("Unirse"); await avanzar(8);
  ok(A.s("Temporal.Red.Sala.Estado") === "Conectado" && B.s("Temporal.Red.Sala.Estado") === "Conectado" && B.s("Temporal.Red.Rol") === "Invitado", "se conectan");
  A.v("Escenario.EscenarioSeleccionado").setString("Bosque"); A.abrir("Game"); await avanzar(2);
  ok(A.n("Temporal.Red.Esperar") === 1, "el anfitrion espera a que entre el invitado");
  const dinero = (X) => X.n("Perfil.Economia.MonedasTotales"), frag = (X) => X.n("Perfil.Economia.FragmentosTotales");
  B.v("Perfil.Economia.MonedasTotales").setNumber(100); B.v("Perfil.Economia.FragmentosTotales").setNumber(5);
  ok(B.s("Escenario.Transiciones.Solicitud.Destino") === "Game" && B.s("Escenario.EscenarioSeleccionado") === "Bosque", "el invitado sigue al mismo nivel");
  B.abrir("Game"); await avanzar(1.5);
  ok(A.n("Temporal.Red.Esperar") === 0 && B.n("Temporal.Red.Esperar") === 0 && B.n("Temporal.Red.Mult.Dano") === 0.5 && A.n("Temporal.Red.Companero.Activo") === 1, "partida en marcha, dano a la mitad");
  // Dialogo comun: el anfitrion lo abre, el invitado recibe el mismo y nadie sigue hasta que lo leen los dos
  const D = "Temporal.UI.Dialogo.", dialogo = (X, a) => X.v(D + "Abierto").setNumber(a);
  A.v(D + "Actual").setString("Bosque_Inicio_Coop"); dialogo(A, 1); await avanzar(0.5);
  ok(B.s(D + "Solicitud") === "Bosque_Inicio_Coop" && B.n(D + "Forzar") === 1 && A.n(D + "Red.Espera") === 1, "el dialogo del anfitrion llega al invitado");
  B.v(D + "Actual").setString("Bosque_Inicio_Coop"); B.v(D + "Solicitud").setString(""); dialogo(B, 1); await avanzar(0.3);
  dialogo(A, 3); await avanzar(1); ok(A.n(D + "Red.Espera") === 1 && A.s("Temporal.Red.Aviso") === "Red_Espera_Dialogo", "quien termina antes espera y sabe por que");
  dialogo(B, 3); await avanzar(0.5); ok(A.n(D + "Red.Espera") === 0 && B.n(D + "Red.Espera") === 0, "con los dos leidos, siguen"); dialogo(A, 0); dialogo(B, 0);
  await avanzar(0.5); ok(B.s(D + "Solicitud") === "", "y no se repite");
  // Marca de Caceria y Esferas Igneas: si las tienen los dos, objetivos distintos; el mismo solo si no hay otro
  {
    const MARCA = "Temporal.Jugador.Mejoras.NivelPorMejora.MarcaCaceria", ESF = "MejorasRun.Bonos.EsferasIgneasNivel", E = (X) => X.sc.getObjects("Hexaptero_Esmeralda");
    const nuevo = (x, y) => { const o = A.sc.createObject("Hexaptero_Esmeralda"); o.setPosition(x, y); A.v("Comportamientos.DBAplicada", o).setNumber(1); A.v("Stats.Salud.VidaBase", o).setNumber(100); return o; };
    const marcas = (X) => E(X).filter((o) => X.n("Stats.Estados.Marcado", o) > 0).length, dibujos = (X) => X.sc.getObjects("VFX_MarcaCaceria").length;
    const l0 = [A.logica, B.logica]; for (const X of [A, B]) { X.v(MARCA).setNumber(1); X.logica = () => { X.v("Temporal.Partida.Tiempo.Delta").setNumber(0.05); X.v("Temporal.Partida.Tiempo.Reloj").add(0.05); X.gdjs.projectFireObjetivos.marcas(X.sc); }; }
    const uno = nuevo(300, 300); await avanzar(1.5); ok(marcas(A) === 1 && marcas(B) === 1 && dibujos(A) === 1 && dibujos(B) === 1, "con un solo enemigo, las dos marcas van al mismo y no se suman"); ok(A.n("Stats.Estados.Marcado", uno) === 0.25, "la marca compartida vale lo mismo que una");
    const dos = nuevo(420, 300); await avanzar(1.5); ok(marcas(A) === 2 && marcas(B) === 2 && dibujos(A) === 2 && dibujos(B) === 2, "al llegar otro, cada una al suyo");
    B.v(MARCA).setNumber(0); await avanzar(1); ok(marcas(A) === 1, "si solo la tiene uno, una marca"); A.v(MARCA).setNumber(0); await avanzar(1); ok(marcas(A) === 0 && dibujos(B) === 0, "sin la mejora, ninguna");
    // Esferas: misma posicion de los dos jugadores, el caso en que elegirian lo mismo
    const pos = [A, B].map((X) => { const j = X.sc.getObjects("Jugador")[0], p = [j.x, j.y]; j.setPosition(360, 1000); X.v(ESF, j).setNumber(1); return p; }), esf = [A, B].map((X) => X.sc.createObject("EsferaIgnea"));
    const lanza = (i) => { const X = [A, B][i]; X.gdjs.projectFireObjetivos.esferas(X.sc, [esf[i]]); X.v("Golpe.Activo", esf[i]).setNumber(1); }, blanco = (i) => (esf[i].lk || [])[0], cede = () => B.gdjs.projectFireObjetivos.esferasCeden(B.sc, [esf[1]]);
    await avanzar(1); lanza(0); await avanzar(1); lanza(1); ok(blanco(0) && blanco(1) && Math.abs(blanco(0).x - blanco(1).x) > 60, "las esferas de los dos van a enemigos distintos");
    esf[1].lk = []; B.v("Golpe.Activo", esf[1]).setNumber(0); A.v("Golpe.Activo", esf[0]).setNumber(0); await avanzar(1); lanza(0); lanza(1); await avanzar(1); cede(); ok(Math.abs(blanco(0).x - blanco(1).x) > 60, "si eligen a la vez el mismo, cede el invitado");
    dos.deleteFromScene(); await avanzar(1); B.v("Golpe.Activo", esf[1]).setNumber(0); await avanzar(0.5); lanza(1); ok(Math.abs(blanco(1).x - 300) < 5, "con un solo enemigo, los dos al mismo");
    esf.forEach((o) => o.deleteFromScene()); uno.deleteFromScene(); [A, B].forEach((X, i) => { const j = X.sc.getObjects("Jugador")[0]; j.setPosition(...pos[i]); X.v(ESF, j).setNumber(0); X.logica = l0[i]; }); await avanzar(1.5);
  }
  // Enemigo, dano y muerte
  const e = A.sc.createObject("Hexaptero_Esmeralda"); e.setPosition(300, 200); A.v("Comportamientos.DBAplicada", e).setNumber(1); A.v("Stats.Salud.VidaBase", e).setNumber(100); A.v("Stats.Salud.VidaMax", e).setNumber(100);
  await avanzar(1);
  const c = B.sc.getObjects("Hexaptero_Esmeralda")[0]; ok(c && Math.abs(c.x - 300) < 2, "el enemigo aparece en el invitado");
  B.v("Comportamientos.DBAplicada", c).setNumber(1); await avanzar(0.6);
  ok(B.n("Stats.Salud.VidaBase", c) === 100, "con la vida del anfitrion");
  e.enableEffect("Elites", true); e.enableEffect("ElitesBrillo", true); c.enableEffect("DañoFeel", true); await avanzar(0.3);
  ok(c.isEffectEnabled("Elites") && c.isEffectEnabled("ElitesBrillo") && c.isEffectEnabled("DañoFeel"), "el invitado ve a los elites, sin perder el destello de sus golpes");
  e.enableEffect("Elites", false); e.oculto = true; await avanzar(0.3); ok(!c.isEffectEnabled("Elites") && c.o === 0, "se apagan con el anfitrion, y lo escondido no se ve");
  e.oculto = false; await avanzar(0.3); ok(c.o === 255, "y reaparece");
  ok(B.n("Temporal.Red.SinGuardar") === 1 && A.n("Temporal.Red.SinGuardar") === 0, "el invitado no escribe su partida mientras juega");
  // Estados y sonidos de uno en el otro; objetos no previstos
  A.v("Stats.Estados.DoT.Quemadura.T", e).setNumber(9); B.v("Stats.Estados.DoT.Veneno.T", c).setNumber(9); B.sonidos.length = 0;
  A.logica = () => { A.logica = null; const son = A.gdjs.evtTools.sound; A.gdjs.astraRed.oir(A.sc, true); son.playSound(A.sc, "sfx_ficha.wav", false, 0.4, 1); A.v("Temporal.Combate.Feedback.Shake.Pendientes.JefeMuere"); A.gdjs.astraRed.oir(A.sc, false); son.playSound(A.sc, "sfx_xp.ogg", false, 0.4, 1); };
  await avanzar(1);
  ok(B.n("Stats.Estados.Red.Quemadura", c) === 1 && A.n("Stats.Estados.Red.Veneno", e) === 1 && B.n("Stats.Estados.Red.Veneno", c) === 0, "cada uno ve los estados que puso el otro");
  ok(B.sonidos.join() === "sfx_ficha.wav", "el invitado oye lo que solo suena en el anfitrion, y nada mas");
  A.v("Stats.Estados.DoT.Quemadura.T", e).setNumber(0); B.v("Stats.Estados.DoT.Veneno.T", c).setNumber(0); await avanzar(0.6);
  ok(B.n("Stats.Estados.Red.Quemadura", c) === 0 && A.n("Stats.Estados.Red.Veneno", e) === 0, "y se apagan con ellos");
  const intruso = A.sc.createObject("BotonPausa"); A.v("Comportamientos.DBAplicada", intruso).setNumber(1);
  A.logica = () => A.gdjs.astraRed.capturar(A.sc, "Enemigo", [intruso]); await avanzar(0.5); A.logica = null; intruso.deleteFromScene();
  ok(B.sc.getObjects("BotonPausa").length === 0 && B.sc.getObjects("Hexaptero_Esmeralda").length === 1, "no se crea un objeto que no esta en la lista de su clase");
  golpe(() => B.v("Stats.Salud.VidaBase", c).sub(30)); await avanzar(1);
  ok(A.n("Stats.Salud.VidaBase", e) === 70 && B.n("Stats.Salud.VidaBase", c) === 70, "el golpe del invitado baja la vida una sola vez");
  B.v("Temporal.Partida.Resultados.Combate.DanoCausado").setNumber(0); A.logica = () => { A.logica = null; A.v("Stats.Salud.Dano.Pendiente", e).add(10); }; golpe(() => B.v("Stats.Salud.Dano.Pendiente", c).add(5)); await avanzar(1);
  ok(A.n("Stats.Salud.VidaBase", e) === 55 && B.n("Stats.Salud.VidaBase", c) === 55, "golpes de los dos a la vez: se ven en ambos y cuentan una vez");
  ok(B.n("Temporal.Partida.Resultados.Combate.DanoCausado") === 5, "cada uno suma solo su dano");
  A.v("Stats.Salud.VidaBase", e).setNumber(70); B.v("Stats.Salud.VidaBase", c); await avanzar(1);
  // Lo que se ve del companero: nave con luz, rastro, habilidades y disparos
  const J = (X) => X.sc.getObjects("Jugador")[0], eco = (X, n) => X.sc.getObjects("Red_" + n);
  A.v("Luz.Radio", J(A)).setNumber(170); A.v("Luz.Color", J(A)).setString("255;157;50"); A.sc.createObject("VFX_RastroFuego"); await avanzar(1);
  const nave = eco(B, "Jugador")[0]; ok(eco(B, "Jugador").length === 1 && eco(A, "Jugador").length === 1 && nave.lk && nave.lk.length === 1 && nave.lk[0].capa === "Luces" && B.n("Luz.Radio", nave) === 170, "la nave del companero tiene su luz");
  ok(eco(B, "VFX_RastroFuego").length === 1, "y su rastro de fuego");
  nave.lk[0].deleteFromScene(); await avanzar(0.3); ok(nave.lk.length === 2, "la luz se repone al cambiar la opcion de graficos");
  let peor = 0, antes = nave.x, atras = 0; A.logica = () => { J(A).x += 8; }; B.logica = () => { const d = nave.x - antes; antes = nave.x; peor = Math.max(peor, d); if (d < -0.01) atras++; };
  await avanzar(1); peor = 0; atras = 0; J(A).x = 360; await avanzar(1); peor = 0; atras = 0; await avanzar(1.5); A.logica = B.logica = null;
  ok(atras === 0 && peor < 40, "movimiento sin tirones ni retrocesos (mayor salto " + Math.round(peor) + " px)"); J(A).x = 360;
  const fuego = A.sc.createObject("Hab_Lanzallamas"); fuego.oculto = true; await avanzar(0.6); ok(eco(B, "Hab_Lanzallamas").length === 0, "una habilidad que aun no se ve no se envia");
  fuego.oculto = false; fuego.setAnimationName("Prueba"); fuego.setPosition(200, 700); await avanzar(0.6); const fb = eco(B, "Hab_Lanzallamas")[0];
  ok(fb && fb.an === "Prueba" && Math.abs(fb.x - 200) < 2 && fb.o < 255 && B.sonidos.includes("sfx_habilidad.ogg"), "la habilidad del companero se ve y se oye");
  fuego.deleteFromScene(); await avanzar(0.6); ok(eco(B, "Hab_Lanzallamas").length === 0, "y desaparece con la suya");
  const tiro = (X) => { const t = X.sc.createObject("ProyectilesJugador"); t.setPosition(300, 600); X.v("Combate.Listo", t).setNumber(1); X.v("Combate.VidaUtil", t).setNumber(3); X.v("Extra.Angulo", t).setNumber(270); X.v("Extra.Velocidad", t).setNumber(600); X.v("Luz.Radio", t).setNumber(60); return t; };
  let balas = 0, chispas = 0; const mira = (X) => () => { balas = Math.max(balas, eco(X, "ProyectilesJugador").length); chispas = Math.max(chispas, X.n("Temporal.Combate.Feedback.Impacto.ColaN")); };
  for (const [X, Y, n] of [[A, B, "anfitrion"], [B, A, "invitado"]]) { balas = chispas = 0; Y.v("Temporal.Combate.Feedback.Impacto.ColaN").setNumber(0); Y.logica = mira(Y); const t = tiro(X); await avanzar(2); t.deleteFromScene(); Y.logica = null; ok(balas === 1 && chispas === 1 && eco(Y, "ProyectilesJugador").length === 0, "disparo del " + n + ": se ve una vez, vuela y choca con el enemigo"); }
  // Espiritus: la misma en los dos; el efecto es solo de quien la toca
  for (const [X, Y, n] of [[A, B, "anfitrion"], [B, A, "invitado"]]) {
    A.hadas = B.hadas = 0; const [h, h2] = ["Regen", "Ira"].map((va, k) => { const o = A.sc.createObject("Espiritu"); o.setPosition(360, 950 - 500 * k); A.v("Espiritu.Variante", o).setString(va); A.v("Espiritu.Pareja", o).setNumber(7); return o; }); await avanzar(1);
    const hb = B.sc.getObjects("Espiritu"); ok(hb.length === 2 && hb.some((o) => B.s("Espiritu.Variante", o) === "Regen") && hb.every((o) => B.n("Espiritu.Pareja", o) === 7), "las mismas dos hadas en los dos telefonos, con su pareja");
    X.sc.getObjects("Espiritu").find((o) => X.s("Espiritu.Variante", o) === "Regen").tocada = true; await avanzar(1.5);
    ok(X.hadas === 1 && Y.hadas === 0 && X.sc.getObjects("Espiritu").length === 2 && Y.sc.getObjects("Espiritu").length === 1 && eco(Y, "Espiritu").length === 1 && eco(X, "Espiritu").length === 0, "la toca el " + n + ": el efecto es solo suyo, el otro la ve girar y la segunda sigue libre");
    for (const Z of [A, B]) Z.sc.getObjects("Espiritu").forEach((o) => o.deleteFromScene()); await avanzar(1); ok(eco(A, "Espiritu").length === 0 && eco(B, "Espiritu").length === 0 && B.sc.getObjects("Espiritu").length === 0, "se van en los dos");
  }
  // Un golpe recibido en un telefono gasta la misma bala en el otro, y solo esa
  { const b = [[A, 0], [B, 6], [A, 200], [B, 206]].map(([X, dx]) => { const o = X.sc.createObject("ProyectilesEnemigos"); o.setPosition(300 + dx, 400); X.v("Extra.Control.Tipo", o).setString("EsferaEnergia"); X.v("Extra.Control.Estado", o).setString("Activo"); return o; });
    B.logica = () => { B.logica = null; B.gdjs.astraRed.choque(B.sc, [b[1]]); }; await avanzar(0.5);
    ok(A.s("Extra.Control.Estado", b[0]) === "Destruir" && A.s("Extra.Control.Estado", b[2]) === "Activo", "la bala que golpea al invitado se gasta en el anfitrion, y solo esa"); b.forEach((o) => o.deleteFromScene()); await avanzar(0.5); }
  // Pausa: nada del companero avanza ni se apaga mientras el juego esta detenido
  { B.logica = null; const t = tiro(A), eB = () => eco(B, "ProyectilesJugador")[0]; t.setPosition(100, 700); await avanzar(0.3); const o = eB(); ok(o, "disparo del anfitrion en vuelo");
    const nave = eco(B, "Jugador")[0]; for (const X of [A, B]) X.v("Temporal.Partida.Flujo.MenuEstado").setString("Pausa"); await avanzar(0.1); const y = o.y, x = nave.x; J(A).x += 60; await avanzar(1.5);
    ok(eB() === o && o.y === y && nave.x === x, "en pausa el disparo del otro y su nave no se mueven ni desaparecen");
    for (const X of [A, B]) X.v("Temporal.Partida.Flujo.MenuEstado").setString("Jugando"); await avanzar(0.15); ok(!eB() || o.y < y, "y al reanudar sigue desde donde estaba"); t.deleteFromScene(); J(A).x -= 60; await avanzar(2); ok(!eB(), "y acaba"); }
  // Botin: el iman del invitado lo atrae y se recoge una vez
  J(B).setPosition(360, 1000); B.v("StatsFinales.Stats.RadioIman", J(B)).setNumber(200); J(A).setPosition(100, 200); await avanzar(0.5); B.sonidos.length = 0;
  const orbe = A.sc.createObject("OrbeXP"); A.v("Colectable.Tipo", orbe).setString("OrbeXPVerde"); orbe.setPosition(360, 850); await avanzar(2.5);
  ok(A.botin === 1 && !A.sc.getObjects("OrbeXP").length && !B.sc.getObjects("OrbeXP").length && B.sonidos.filter((x) => x === "sfx_xp.ogg").length === 1, "el invitado atrae y recoge un orbe, una sola vez y con sonido");
  A.botin = 0; const cerca = A.sc.createObject("OrbeXP"), lejos = A.sc.createObject("OrbeXP"); for (const o of [cerca, lejos]) A.v("Iman.Activo", o).setBoolean(true); cerca.setPosition(150, 260); lejos.setPosition(360, 700); await avanzar(0.3);
  ok(A.n("Iman.Red", cerca) === 0 && A.n("Iman.Red", lejos) === 1 && lejos.y > 700 && cerca.y === 260, "cada orbe va hacia la nave mas cercana"); cerca.deleteFromScene(); lejos.deleteFromScene(); await avanzar(0.5);
  const orbe3 = A.sc.createObject("OrbeXP"); orbe3.setPosition(360, 500); await avanzar(0.4); ok(orbe3.y === 500, "fuera del radio de iman no se mueve"); orbe3.deleteFromScene(); await avanzar(0.3); J(A).setPosition(360, 1000);
  A.v("Stats.Salud.Intangible", e).setNumber(2); await avanzar(0.3); golpe(() => B.v("Stats.Salud.VidaBase", c).sub(30)); await avanzar(1);
  ok(A.n("Stats.Salud.VidaBase", e) === 70, "no se dana a un enemigo intangible");
  A.v("Stats.Salud.Intangible", e).setNumber(0); e.deleteFromScene(); await avanzar(1);
  ok(B.sc.getObjects("Hexaptero_Esmeralda").length === 0, "desaparece en los dos");
  // Jefe con pieza
  const jefe = A.sc.createObject("BroteGuardian"); A.v("Stats.Salud.Intangible", jefe).setNumber(0); const pz = A.sc.createObject("PiezaBoss"); A.v("Pieza.Combate.Vida", pz).setNumber(500); await avanzar(1);
  const jb = B.sc.getObjects("BroteGuardian")[0], pb = B.sc.getObjects("PiezaBoss")[0];
  ok(jb && pb && jb.lk && jb.lk.includes(pb), "jefe y pieza enlazados");
  golpe(() => B.v("Stats.Salud.VidaBase", jb).sub(1e9)); await avanzar(1);
  ok(A.n("Stats.Salud.VidaBase", jefe) >= 0, "un golpe imposible no deja vida negativa");
  golpe(() => B.v("Pieza.Combate.Dano.Pendiente", pb).setNumber(40)); await avanzar(1);
  ok(A.n("Pieza.Combate.Dano.Pendiente", pz) === 40 && B.n("Pieza.Combate.Dano.Pendiente", pb) === 0, "dano a la pieza");
  A.v("Stats.Salud.FaseActual", jefe).setNumber(2); await avanzar(1); ok(B.n("Temporal.Red.Limpiar") === 1, "cambio de fase limpia balas");
  jefe.deleteFromScene(); pz.deleteFromScene();
  // Emisiones
  let recibidas = 0;
  A.logica = () => { A.logica = null; const q = A.v("Temporal.Combate.Proyectiles.Cola").getChild("0"); q.getChild("Tipo").setString("EsferaEnergia"); q.getChild("X").setNumber(77); A.v("Temporal.Combate.Proyectiles.ColaN").setNumber(1); };
  B.logica = () => { if (B.n("Temporal.Combate.Proyectiles.ColaN") > 0) { recibidas += B.n("Temporal.Combate.Proyectiles.ColaN"); if (B.n("Temporal.Combate.Proyectiles.Cola.0.X") !== 77) recibidas = -99; } };
  await avanzar(1); ok(recibidas === 1, "una emision llega una vez"); B.logica = null;
  // XP, nivel y cartas de cada uno
  A.v("Temporal.Jugador.Mejoras.XPCorriente").setNumber(42); await avanzar(1); ok(B.n("Temporal.Jugador.Mejoras.XPCorriente") === 42, "XP compartida");
  A.v("Temporal.Jugador.Mejoras.NivelActual").setNumber(2); await avanzar(1);
  ok(B.n("Temporal.Jugador.Mejoras.XPCorriente") === B.n("Temporal.Jugador.Mejoras.XPRequerido") && A.n("Temporal.Red.Esperar") === 1, "el invitado sube su nivel y el anfitrion espera");
  B.v("Temporal.Jugador.Mejoras.NivelActual").setNumber(2); B.v("Temporal.Partida.Flujo.MenuEstado").setString("SubidaNivel"); await avanzar(1);
  ok(A.n("Temporal.Red.Esperar") === 1, "sigue esperando mientras elige"); B.v("Temporal.Partida.Flujo.MenuEstado").setString("EsperaRed"); await avanzar(1);
  ok(A.n("Temporal.Red.Esperar") === 0 && B.n("Temporal.Red.Esperar") === 0, "nadie se queda bloqueado"); B.v("Temporal.Partida.Flujo.MenuEstado").setString("Jugando");
  A.logica = () => { A.logica = null; A.v("Temporal.UI.Mesa.Pendientes").add(1); }; await avanzar(1); ok(B.n("Temporal.UI.Mesa.Pendientes") === 1, "la mesa de cartas llega a los dos");
  A.logica = () => { A.logica = null; A.v("Temporal.Jugador.Proyeccion.Recogidas").add(1); }; await avanzar(1); ok(B.n("Temporal.Jugador.Proyeccion.Pendientes") === 1, "la carta de amor que recoge uno proyecta a los dos");
  A.v("Temporal.UI.Mesa.Pendientes").setNumber(0); B.v("Temporal.UI.Mesa.Pendientes").setNumber(0); await avanzar(1);
  // Caida y rescate
  B.v("Temporal.Red.Caido").setNumber(1); await avanzar(5); ok(B.s("Temporal.Red.Orden") === "Levantar", "el anfitrion cerca levanta al invitado");
  await avanzar(4); ok(B.v("Temporal.Red.Orden").setString("") || (await avanzar(3)) || B.s("Temporal.Red.Orden") === "", "y no se le levanta dos veces");
  B.v("Temporal.Red.Caido").setNumber(3); await avanzar(1); ok(A.n("Temporal.Red.Companero.Caido") === 0 && B.s("Temporal.Red.Orden") === "", "levantandose cuenta como en pie"); B.v("Temporal.Red.Caido").setNumber(0); await avanzar(0.5);
  B.v("Temporal.Red.Orden").setString(""); B.v("Temporal.Red.Caido").setNumber(0); await avanzar(1);
  // Quien se levanta elige lo que subio caido y el otro espera, sea quien sea
  for (const [X, Y, n] of [[A, B, "anfitrion"], [B, A, "invitado"]]) {
    const cartas = X.v("Temporal.Jugador.Mejoras.CartasPendientes"); Y.sc.getObjects("Jugador")[0].setPosition(100, 200); J(X).setPosition(600, 1000);
    X.v("Temporal.Red.Caido").setNumber(2); cartas.setNumber(2); await avanzar(1); ok(Y.n("Temporal.Red.Esperar") === 0, "espectador con cartas (" + n + "): no detiene la partida");
    X.v("Temporal.Red.Caido").setNumber(0); await avanzar(1); ok(Y.n("Temporal.Red.Esperar") === 1, "se levanta y elige: el otro espera");
    cartas.setNumber(1); await avanzar(1); ok(Y.n("Temporal.Red.Esperar") === 1, "hasta la ultima carta");
    cartas.setNumber(0); await avanzar(1); ok(Y.n("Temporal.Red.Esperar") === 0 && X.n("Temporal.Red.Esperar") === 0, "y siguen los dos");
    X.v("Temporal.Red.Orden").setString(""); Y.v("Temporal.Red.Orden").setString("");
  }
  // Corte breve
  if (cortar) {
    cortar(true); await avanzar(5);
    ok(A.n("Temporal.Red.Esperar") === 0 && A.n("Temporal.Red.Mult.Dano") === 1 && A.n("Temporal.Red.Companero.Activo") === 0 && A.n("Temporal.Red.Objetivo") === 0 && A.s("Temporal.Red.Aviso") === "Red_SocioAusente" && eco(A, "Jugador").length === 1, "sin noticias del invitado el anfitrion sigue, nadie lo busca y su nave queda quieta");
    ok(B.n("Temporal.Red.Esperar") === 1 && B.s("Temporal.Red.Aviso") === "Red_Inestable" && B.n("Temporal.Red.Cuenta") > 0, "y el invitado espera con cuenta atras");
    cortar(false); await avanzar(12); ok(A.n("Temporal.Red.Mult.Dano") === 0.5 && A.n("Temporal.Red.Companero.Activo") === 1 && B.n("Temporal.Red.Esperar") === 0, "se recupera sola");
    // Plazo agotado: espectador, sin detener a su companero
    J(A).setPosition(100, 200); B.v("Temporal.Red.Caido").setNumber(1); await avanzar(10); ok(B.n("Temporal.Red.Rescate.Plazo") < 11 && B.n("Temporal.Red.Rescate.Plazo") > 7 && B.s("Temporal.Red.Orden") === "", "caido: el plazo corre");
    await avanzar(11); ok(B.s("Temporal.Red.Orden") === "Espectador", "sin rescate queda de espectador"); B.v("Temporal.Red.Orden").setString(""); B.v("Temporal.Red.Caido").setNumber(2);
    B.v("Temporal.Partida.Flujo.MenuEstado").setString("Pausa"); await avanzar(1); ok(B.s("Temporal.Red.Sala.Boton") === "Espectador" && A.n("Temporal.Red.Esperar") === 0 && A.s("Temporal.Red.Orden") === "", "tiene boton de salir y no detiene la partida"); B.v("Temporal.Partida.Flujo.MenuEstado").setString("Jugando");
  } else B.v("Temporal.Red.Caido").setNumber(1);
  A.v("Temporal.Partida.Economia.MonedasTotales").setNumber(50); await avanzar(1); B.v("Perfil.Economia.FragmentosTotales").setNumber(9); B.v("Perfil.Progreso.Bestiario.Prueba").setNumber(3); B.v("Perfil.Progreso.Bestiario.OjoDelBosque").setNumber(7);
  A.v("Temporal.Red.Caido").setNumber(1); await avanzar(1);
  ok(A.s("Temporal.Red.Orden") === "Derrota", "los dos caidos: derrota");
  A.v("Temporal.Red.Orden").setString(""); A.v("Temporal.Partida.Flujo.MenuEstado").setString("Derrota"); await avanzar(1); ok(B.s("Temporal.Red.Orden") === "Derrota", "derrota tambien en el invitado");
  B.v("Temporal.Partida.Flujo.MenuEstado").setString("Derrota"); await avanzar(1);
  ok(dinero(B) === 150 && frag(B) === 5 && !B.v("Perfil.Progreso.Bestiario").hasChild("Prueba") && B.n("Temporal.Red.SinGuardar") === 0 && B.n("Guardado.SolicitudGuardado") === 1, "el invitado solo se queda con las monedas...");
  ok(B.n("Perfil.Progreso.Bestiario.OjoDelBosque") === 7, "...y las bajas del Codice");
  // Segunda partida y salida a medias
  A.abrir("Menu Principal"); B.abrir("Menu Principal"); await avanzar(1); ok(A.s("Temporal.Red.Sala.Estado") === "Conectado" && dinero(B) === 150, "la sala sigue tras la partida y no se cobra dos veces");
  A.v("Escenario.EscenarioSeleccionado").setString("Tutorial"); A.abrir("Game"); await avanzar(1.5); ok(B.s("Escenario.Transiciones.Solicitud.Destino") === "", "el cooperativo no lleva al tutorial");
  A.v("Temporal.Partida.Escenario.Actual").setString("Bosque"); await avanzar(1.5); ok(B.s("Escenario.Transiciones.Solicitud.Destino") === "Game", "y si a otro nivel"); B.abrir("Game"); await avanzar(1.5); ok(B.n("Temporal.Red.Esperar") === 0 && A.n("Temporal.Red.Companero.Activo") === 1, "segunda partida");
  // El invitado sale a mitad de partida: el anfitrion sigue, y puede volver con sus mejoras sin escribir el codigo
  const M = "Temporal.Jugador.Mejoras.", sala = A.s("Temporal.Red.Sala.Codigo");
  ok(A.n("Temporal.Red.Mult.XP") === 0.5 && B.n("Temporal.Red.Mult.XP") === 0.5, "XP a la mitad para los dos");
  B.v("MejorasRun.Vida.Nivel", J(B)).setNumber(3); B.v("Barra.Energia", J(B)).setNumber(40); A.v(M + "NivelActual").setNumber(1); B.v(M + "NivelActual").setNumber(1); await avanzar(4);
  B.abrir("Menu Principal"); await avanzar(2);
  ok(A.s("Temporal.Red.Rol") === "Anfitrion" && A.s("Temporal.Red.Sala.Estado") === "Esperando" && A.n("Temporal.Red.Mult.Dano") === 1 && A.n("Temporal.Red.Mult.XP") === 1 && A.n("Temporal.Red.Esperar") === 0 && B.s("Temporal.Red.Rol") === "Solo", "si el invitado sale, el anfitrion sigue solo y con todo normal");
  ok(B.s("Temporal.Red.Sala.Boton") === "Regreso" && B.s("Temporal.Red.Aviso") === "Red_HayPartida", "y al invitado le sale Volver a la partida");
  A.v(M + "NivelActual").setNumber(5); B.v("Temporal.Red.Sala.Pedido").setString("Volver"); await avanzar(8);
  ok(A.s("Temporal.Red.Sala.Codigo") === sala && B.s("Temporal.Red.Sala.Estado") === "Conectado" && B.s("Escenario.Transiciones.Solicitud.Destino") === "Game", "vuelve a la misma sala y partida");
  ok(A.n("Temporal.Red.Esperar") === 0, "mientras solo carga, el anfitrion sigue jugando");
  B.abrir("Game"); await avanzar(4);
  ok(B.n("MejorasRun.Vida.Nivel", J(B)) === 3 && B.n("Barra.Energia", J(B)) === 40, "conserva sus mejoras y su energia");
  ok(B.n(M + "NivelActual") === 4 && B.n(M + "CartasPendientes") === 3 && A.n("Temporal.Red.Esperar") === 1 && A.s("Temporal.Red.Aviso") === "Red_SocioVuelve" && B.n("Temporal.Red.Esperar") === 0, "recibe los niveles que faltan como cartas y el anfitrion espera con su aviso");
  B.v(M + "CartasPendientes").setNumber(0); B.v(M + "NivelActual").setNumber(5); await avanzar(2); // el ultimo nivel sube de la forma normal
  ok(A.n("Temporal.Red.Esperar") === 0 && A.n("Temporal.Red.Mult.Dano") === 0.5 && B.n("Temporal.Red.Mult.Dano") === 0.5 && A.n("Temporal.Red.Companero.Activo") === 1, "y al terminar de elegir juegan los dos");
  // Carta RevivirCompanero, en los dos sentidos y solo si hace falta
  J(A).setPosition(100, 200); J(B).setPosition(600, 1000);
  B.v("Temporal.Red.Caido").setNumber(2); await avanzar(1); ok(A.n("Temporal.Red.Mult.Dano") === 1, "con un espectador, el otro juega con todo normal");
  A.v("Temporal.Red.Sala.Pedido").setString("Levantar"); await avanzar(1); ok(B.s("Temporal.Red.Orden") === "Levantar", "la carta del anfitrion revive al invitado, aunque sea espectador");
  B.v("Temporal.Red.Orden").setString(""); B.v("Temporal.Red.Caido").setNumber(0); await avanzar(1);
  B.v("Temporal.Red.Sala.Pedido").setString("Levantar"); await avanzar(1); ok(A.s("Temporal.Red.Orden") === "", "sin nadie caido no hace nada");
  A.v("Temporal.Red.Caido").setNumber(1); await avanzar(1); ok(A.s("Temporal.Red.Orden") === "", "ni guarda la peticion anterior");
  B.v("Temporal.Red.Sala.Pedido").setString("Levantar"); await avanzar(1); ok(A.s("Temporal.Red.Orden") === "Levantar", "la carta del invitado revive al anfitrion");
  A.v("Temporal.Red.Orden").setString(""); A.v("Temporal.Red.Caido").setNumber(0); await avanzar(1);
  // Salir caido no revive al volver
  B.v("Temporal.Red.Caido").setNumber(1); await avanzar(4); B.abrir("Menu Principal"); await avanzar(1); B.v("Temporal.Red.Sala.Pedido").setString("Volver"); await avanzar(8); B.abrir("Game"); await avanzar(2);
  ok(B.n("Temporal.Red.Caido") === 2, "quien sale caido vuelve de espectador");
  // El anfitrion cierra: el codigo deja de existir
  A.abrir("Menu Principal"); await avanzar(3); B.abrir("Menu Principal"); await avanzar(1); B.sc.createObject("RedEntrada").texto = sala; B.v("Temporal.Red.Sala.Pedido").setString("Unirse"); await avanzar(3);
  ok(B.s("Temporal.Red.Sala.Boton") !== "Regreso" && B.s("Temporal.Red.Sala.Estado") !== "Conectado", "cerrada la sala, no se puede volver a ella"); B.v("Temporal.Red.Sala.Pedido").setString("Cerrar"); await avanzar(1); B.abrir("Menu Principal");
  if (!cortar) return;
  // El anfitrion se pierde o se va a mitad de partida: aviso y nada guardado
  for (const [corta, aviso] of [[true, "Red_AnfitrionPerdido"], [false, "Red_AnfitrionSalio"]]) {
    A.abrir("Menu Principal"); A.v("Temporal.Red.Sala.Pedido").setString("Crear"); await avanzar(4);
    B.sc.createObject("RedEntrada").texto = A.s("Temporal.Red.Sala.Codigo"); B.v("Temporal.Red.Sala.Pedido").setString("Unirse"); await avanzar(8);
    A.v("Escenario.EscenarioSeleccionado").setString("Bosque"); A.abrir("Game"); await avanzar(1.5); B.abrir("Game"); await avanzar(1.5);
    A.v("Temporal.Partida.Economia.MonedasTotales").setNumber(70); await avanzar(1); B.v("Perfil.Economia.FragmentosTotales").setNumber(9);
    if (corta) { cortar(true); await avanzar(46); cortar(false); } else { A.abrir("Menu Principal"); await avanzar(2); }
    ok(B.n("Temporal.Red.Esperar") === 1 && B.n("Temporal.Red.SinGuardar") === 1 && B.s("Escenario.Transiciones.Solicitud.Destino") === "Menu Principal", "sin anfitrion la partida del invitado se cierra");
    B.abrir("Menu Principal"); const orig = B.logica; let pag = ""; B.logica = () => { pag = pag || B.s("Temporal.Red.Sala.Pagina"); }; await avanzar(1); B.logica = orig;
    ok(pag === "RedSala" && B.s("Temporal.Red.Aviso") === aviso && dinero(B) === 150 && frag(B) === 5, "vuelve a la sala con el aviso (" + aviso + ") y sin guardar nada");
    if (corta) ok(A.s("Temporal.Red.Rol") === "Anfitrion" && A.n("Temporal.Red.Mult.Dano") === 1, "y el anfitrion sigue solo");
  }
}

if (typeof module !== "undefined" && require.main === module) {
  const proyecto = JSON.parse(require("fs").readFileSync(require("path").join(__dirname, "..", "..", "Astraflare.json"), "utf8"));
  console.error = (...a) => { process.stderr.write(a.map((x) => (x && x.stack) || x).join(" ") + "\n"); process.exitCode = 1; };
  Date.now = () => reloj.t; const plazos = []; global.setTimeout = (f, ms) => plazos.push([reloj.t + ms, f]);
  const red = new Map(); let corte = false; const vuelo = [];
  const P2P = () => {
    let id = "", colas = {}, con = new Set();
    const yo = { id: () => id, entra: (n, d, de) => (colas[n] = colas[n] || []).push([d, de]), con };
    return { yo, overrideId: (i) => { id = i; }, useCustomICECandidate: () => {}, useDefaultBrokerServer: () => red.set(id, yo), disconnectFromAll: () => { con.forEach((c) => red.get(c) && red.get(c).con.delete(id)); con.clear(); for (const [k, x] of red) if (x === yo) red.delete(k); }, isReady: () => true, onError: () => false, getLastError: () => "",
      connect: (o) => { if (!corte && red.has(o)) { con.add(o); red.get(o).con.add(id); } }, getConnectionInstance: (o) => (con.has(o) ? {} : undefined), disconnectFromPeer: (o) => { con.delete(o); if (red.get(o)) red.get(o).con.delete(id); },
      sendDataTo: (o, n, d) => { if (con.has(o)) vuelo.push([reloj.t + 40 + Math.random() * 60, o, n, d, id]); }, // desordena los mensajes a proposito
      getEvent: (n) => ({ isTriggered: () => !!(colas[n] || []).length, getData: () => colas[n][0][0], getSender: () => colas[n][0][1], popData: () => colas[n].shift() }) };
  };
  const ga = { evtTools: { p2p: P2P() } }, gb = { evtTools: { p2p: P2P() } }, A = Banco(ga, proyecto), B = Banco(gb, proyecto);
  const avanzar = async (s) => { for (let i = 0; i < s * 20; i++) { reloj.t += 50;
    for (let k = plazos.length - 1; k >= 0; k--) if (plazos[k][0] <= reloj.t) plazos.splice(k, 1)[0][1]();
    for (let k = vuelo.length - 1; k >= 0; k--) if (vuelo[k][0] <= reloj.t) { const [, o, n, d, de] = vuelo.splice(k, 1)[0]; if (red.get(o)) red.get(o).entra(n, d, de); }
    A.fotograma(A.logica); B.fotograma(B.logica); } };
  const cortar = (si) => { corte = si; if (si) { ga.evtTools.p2p.yo.con.clear(); gb.evtTools.p2p.yo.con.clear(); } };
  guion(A, B, avanzar, cortar).then(() => console.log("OK"), (e) => { console.error(e.stack); process.exitCode = 1; });
}
