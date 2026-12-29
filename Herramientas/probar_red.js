// Prueba del modulo de red (externo Red_Conexion) sin abrir el juego: dos telefonos simulados con las variables y datos reales
// de Astraflare.json y una red en memoria. Uso: node Herramientas/probar_red.js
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
    toJSObject() { return this.t === "structure" ? Object.fromEntries([...this.h].map(([k, c]) => [k, c.toJSObject()])) : this.t === "array" ? [...this.h.values()].map((c) => c.toJSObject()) : this.x; }
  }
  class Vars {
    constructor(l) { this.m = new Map(l.map((d) => [d.name, new Var(d)])); }
    get(k) { if (!this.m.has(k)) this.m.set(k, new Var()); return this.m.get(k); }
  }
  let ids = 1;
  class Obj {
    constructor(d, sc) { this.d = d; this.sc = sc; this.id = ids++; this.vars = new Vars(d.variables || []); Object.assign(this, { x: 0, y: 0, a: 0, sx: 1, sy: 1, o: 255, z: 0, c: "255;255;255", an: "Idle" }); this.cb = []; }
    getName() { return this.d.name; } getVariables() { return this.vars; }
    getX() { return this.x; } getY() { return this.y; } setX(v) { this.x = v; } setY(v) { this.y = v; } setPosition(x, y) { this.x = x; this.y = y; }
    getCenterXInScene() { return this.x; } getCenterYInScene() { return this.y; } getWidth() { return 80; } getHeight() { return 80; } getAABBBottom() { return this.y + 40; }
    getAngle() { return this.a; } setAngle(v) { this.a = v; } getScaleX() { return this.sx; } getScaleY() { return this.sy; } setScaleX(v) { this.sx = v; } setScaleY(v) { this.sy = v; } setScale(v) { this.sx = this.sy = v; }
    getOpacity() { return this.o; } setOpacity(v) { this.o = v; } getZOrder() { return this.z; } setZOrder(v) { this.z = v; } getColor() { return this.c; } setColor(v) { this.c = v; }
    getAnimationName() { return this.an; } setAnimationName(v) { this.an = v; } registerDestroyCallback(f) { this.cb.push(f); }
    getString() { return this.texto || ""; }
    deleteFromScene() { this.sc.objs = this.sc.objs.filter((o) => o !== this); this.cb.forEach((f) => f()); }
  }
  const game = { vars: new Vars(proyecto.variables), getVariables() { return this.vars; }, getGameData: () => ({ properties: proyecto.properties }) };
  function Escena(nombre) {
    const L = proyecto.layouts.find((l) => l.name === nombre), defs = new Map([...proyecto.objects, ...L.objects].map((o) => [o.name, o]));
    const sc = {
      objs: [], vars: new Vars(L.variables), primero: true, getName: () => nombre, getGame: () => game, getVariables: () => sc.vars,
      getObjects: (n) => sc.objs.filter((o) => o.d.name === n), createObject: (n) => { if (!defs.has(n)) return null; const o = new Obj(defs.get(n), sc); sc.objs.push(o); return o; },
      getElapsedTime: () => 50, getTimeManager: () => ({ isFirstFrame: () => sc.primero })
    };
    return sc;
  }
  gdjs.LinksManager = { getManager: () => ({ linkObjects: (a, b) => { (a.lk = a.lk || []).push(b); } }) };
  gdjs.evtTools.camera = { setCameraZoom() {}, setCameraX() {}, setCameraY() {} };
  const codigo = (function busca(es) { for (const e of es) { if (e.type.endsWith("JsCode")) return e.inlineCode; const r = busca(e.events || []); if (r) return r; } })(proyecto.externalEvents.find((e) => e.name === "Red_Conexion").events);
  const paso = new Function("gdjs", "runtimeScene", (Array.isArray(codigo) ? codigo.join("\n") : codigo));
  const G = (n) => proyecto.layouts.find((l) => l.name === "Game").objectsGroups.find((g) => g.name === n).objects.map((o) => o.name);
  const CLASES = [["Enemigo", G("Grp_Enemigos")], ["Jefe", G("Grp_Bosses")], ["Pieza", ["PiezaBoss"]], ["Proyectil", ["ProyectilesEnemigos"]], ["Colectable", G("Grp_Colectables")], ["Decorado", G("Grp_RedDecorado")]];
  const b = {
    sc: null,
    v(r, dentro) { const p = r.split("."); let x = (dentro ? dentro.vars : p[0] === "Temporal" || p[0] === "ConfigGame" ? b.sc.vars : game.vars).get(p[0]); for (const k of p.slice(1)) x = x.getChild(k); return x; },
    n: (r, d) => b.v(r, d).getAsNumber(), s: (r, d) => b.v(r, d).getAsString(),
    abrir(nombre) { b.sc = Escena(nombre); if (nombre === "Game") { const j = b.sc.createObject("Jugador"); j.setPosition(360, 1000); b.sc.createObject("Jugador_Hitbox"); b.v("Salud.Salud", j).setNumber(1000); b.v("StatsFinales.Stats.VidaMax", j).setNumber(1000); b.v("Temporal.Partida.Flujo.MenuEstado").setString("Jugando"); b.v("Temporal.Jugador.Mejoras.NivelActual").setNumber(1); b.v("Temporal.Partida.Escenario.Actual").setString(b.s("Escenario.EscenarioSeleccionado")); } },
    fotograma(logica) {
      paso(gdjs, b.sc);
      if (b.n("Temporal.Red.PedirServidor") === 1) gdjs.evtTools.p2p.useDefaultBrokerServer();
      if (logica) logica(b);
      if (b.sc.getName() === "Game") { gdjs.astraRed.emisiones(b.sc); b.v("Temporal.Combate.Proyectiles.ColaN").setNumber(0); for (const [c, l] of CLASES) gdjs.astraRed.capturar(b.sc, c, b.sc.objs.filter((o) => l.includes(o.d.name))); }
      gdjs.astraRed.envio(b.sc); b.sc.primero = false;
    }
  };
  return b;
}

// Guion comun a la red en memoria y a la real: avanzar(segundos) hace correr los dos telefonos.
async function guion(A, B, avanzar, cortar) {
  const ok = (c, t) => { if (!c) throw new Error("FALLO: " + t); console.log("ok  " + t); };
  const golpe = (f) => { B.logica = () => { B.logica = null; f(); }; }; // como en el juego: el dano ocurre a mitad del fotograma
  A.abrir("Menu Principal"); B.abrir("Menu Principal");
  A.v("Temporal.Red.Pedido").setString("Crear"); await avanzar(4);
  const cod = A.s("Temporal.Red.Codigo");
  ok(A.s("Temporal.Red.Estado") === "Esperando" && cod.length === 6, "crear sala da un codigo de 6");
  const ent = B.sc.createObject("RedEntrada");
  ent.texto = "abc"; B.v("Temporal.Red.Pedido").setString("Unirse"); await avanzar(0.3);
  ok(B.s("Temporal.Red.Aviso") === "Red_CodigoMal", "codigo mal escrito se rechaza");
  ent.texto = cod.toLowerCase(); B.v("Temporal.Red.Pedido").setString("Unirse"); await avanzar(8);
  ok(A.s("Temporal.Red.Estado") === "Conectado" && B.s("Temporal.Red.Estado") === "Conectado" && B.s("Temporal.Red.Rol") === "Invitado", "se conectan");
  A.v("Escenario.EscenarioSeleccionado").setString("Bosque"); A.abrir("Game"); await avanzar(2);
  ok(A.n("Temporal.Red.Esperar") === 1, "el anfitrion espera a que entre el invitado");
  ok(B.s("Escenario.Transiciones.Solicitud.Destino") === "Game" && B.s("Escenario.EscenarioSeleccionado") === "Bosque", "el invitado sigue al mismo nivel");
  B.abrir("Game"); await avanzar(1.5);
  ok(A.n("Temporal.Red.Esperar") === 0 && B.n("Temporal.Red.Esperar") === 0 && B.n("Temporal.Red.MultDano") === 0.5 && A.n("Temporal.Red.Companero.Activo") === 1, "partida en marcha, dano a la mitad");
  // Enemigo, dano y muerte
  const e = A.sc.createObject("Hexaptero_Esmeralda"); e.setPosition(300, 200); A.v("Comportamientos.DBAplicada", e).setNumber(1); A.v("Stats.Salud.VidaBase", e).setNumber(100); A.v("Stats.Salud.VidaMax", e).setNumber(100);
  await avanzar(1);
  const c = B.sc.getObjects("Hexaptero_Esmeralda")[0]; ok(c && Math.abs(c.x - 300) < 2, "el enemigo aparece en el invitado");
  B.v("Comportamientos.DBAplicada", c).setNumber(1); await avanzar(0.6);
  ok(B.n("Stats.Salud.VidaBase", c) === 100, "con la vida del anfitrion");
  golpe(() => B.v("Stats.Salud.VidaBase", c).sub(30)); await avanzar(1);
  ok(A.n("Stats.Salud.VidaBase", e) === 70 && B.n("Stats.Salud.VidaBase", c) === 70, "el golpe del invitado baja la vida una sola vez");
  A.v("Stats.Salud.Intangible", e).setNumber(2); golpe(() => B.v("Stats.Salud.VidaBase", c).sub(30)); await avanzar(1);
  ok(A.n("Stats.Salud.VidaBase", e) === 70, "no se dana a un enemigo intangible");
  A.v("Stats.Salud.Intangible", e).setNumber(0); e.deleteFromScene(); await avanzar(1);
  ok(B.sc.getObjects("Hexaptero_Esmeralda").length === 0, "desaparece en los dos");
  // Jefe con pieza
  const jefe = A.sc.createObject("BroteGuardian"); A.v("Stats.Salud.Intangible", jefe).setNumber(0); const pz = A.sc.createObject("PiezaBoss"); A.v("Pieza.Combate.Vida", pz).setNumber(500); await avanzar(1);
  const jb = B.sc.getObjects("BroteGuardian")[0], pb = B.sc.getObjects("PiezaBoss")[0];
  ok(jb && pb && jb.lk && jb.lk.includes(pb), "jefe y pieza enlazados");
  golpe(() => B.v("Stats.Salud.VidaBase", jb).sub(1e9)); await avanzar(1);
  ok(A.n("Stats.Salud.VidaBase", jefe) >= 0, "un golpe imposible no deja vida negativa");
  golpe(() => B.v("Pieza.Combate.DanoPendiente", pb).setNumber(40)); await avanzar(1);
  ok(A.n("Pieza.Combate.DanoPendiente", pz) === 40 && B.n("Pieza.Combate.DanoPendiente", pb) === 0, "dano a la pieza");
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
  A.v("Temporal.UI.Mesa.Pendientes").setNumber(0); B.v("Temporal.UI.Mesa.Pendientes").setNumber(0); await avanzar(1);
  // Caida y rescate
  B.v("Temporal.Red.Caido").setNumber(1); await avanzar(5); ok(B.s("Temporal.Red.Orden") === "Levantar", "el anfitrion cerca levanta al invitado");
  B.v("Temporal.Red.Orden").setString(""); B.v("Temporal.Red.Caido").setNumber(0); await avanzar(1);
  // Corte breve
  if (cortar) { cortar(true); await avanzar(5); ok(A.n("Temporal.Red.Esperar") === 1 && B.s("Temporal.Red.Aviso") === "Red_Inestable", "corte: los dos se detienen"); cortar(false); await avanzar(8); ok(A.n("Temporal.Red.Esperar") === 0 && B.n("Temporal.Red.Esperar") === 0, "se recupera sola"); }
  A.v("Temporal.Red.Caido").setNumber(1); B.v("Temporal.Red.Caido").setNumber(1); await avanzar(1);
  ok(A.s("Temporal.Red.Orden") === "Derrota", "los dos caidos: derrota");
  A.v("Temporal.Red.Orden").setString(""); A.v("Temporal.Partida.Flujo.MenuEstado").setString("Derrota"); await avanzar(1); ok(B.s("Temporal.Red.Orden") === "Derrota", "derrota tambien en el invitado");
  B.v("Temporal.Partida.Flujo.MenuEstado").setString("Derrota"); await avanzar(1);
  // Segunda partida y salida a medias
  A.abrir("Menu Principal"); B.abrir("Menu Principal"); await avanzar(1); ok(A.s("Temporal.Red.Estado") === "Conectado", "la sala sigue tras la partida");
  B.v("Escenario.Transiciones.Solicitud.Destino").setString(""); A.abrir("Game"); await avanzar(1.5); B.abrir("Game"); await avanzar(1.5); ok(B.n("Temporal.Red.Esperar") === 0 && A.n("Temporal.Red.Companero.Activo") === 1, "segunda partida");
  B.abrir("Menu Principal"); await avanzar(2);
  ok(A.s("Temporal.Red.Rol") === "Solo" && A.n("Temporal.Red.MultDano") === 1 && A.n("Temporal.Red.Esperar") === 0 && B.s("Temporal.Red.Rol") === "Solo", "si el invitado sale, el anfitrion sigue solo con su dano normal");
}

if (typeof module !== "undefined" && require.main === module) {
  const proyecto = JSON.parse(require("fs").readFileSync(require("path").join(__dirname, "..", "Astraflare.json"), "utf8"));
  console.error = (...a) => { process.stderr.write(a.map((x) => (x && x.stack) || x).join(" ") + "\n"); process.exitCode = 1; };
  Date.now = () => reloj.t; const plazos = []; global.setTimeout = (f, ms) => plazos.push([reloj.t + ms, f]);
  const red = new Map(); let corte = false; const vuelo = [];
  const P2P = () => {
    let id = "", colas = {}, con = new Set();
    const yo = { id: () => id, entra: (n, d, de) => (colas[n] = colas[n] || []).push([d, de]), con };
    return { yo, overrideId: (i) => { id = i; }, useDefaultBrokerServer: () => red.set(id, yo), disconnectFromAll: () => { con.forEach((c) => red.get(c) && red.get(c).con.delete(id)); con.clear(); }, isReady: () => true, onError: () => false, getLastError: () => "",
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
