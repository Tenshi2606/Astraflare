// Juega el proyecto exportado (GDevelop > Exportar > HTML5) sin abrir el editor. Uso: NODE_PATH=$(npm root -g) node Herramientas/probar/jugar.js <carpeta build> <guion.js>
// El guion exporta async ({ nuevo, hilo, foto, entrar }) => {}; ejemplos: probar_proyeccion.js, probar_partida.js. nuevo({ page }) recarga la misma pagina (conserva el guardado). Necesita Playwright.
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const dir = path.resolve(process.argv[2]), guion = require(path.resolve(process.argv[3]));
const srv = http.createServer((q, r) => { const f = path.join(dir, decodeURIComponent(q.url.split('?')[0]).replace(/^\/$/, '/index.html')); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'Content-Type': { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.ogg':'audio/ogg','.wav':'audio/wav' }[path.extname(f)] || 'application/octet-stream' }); r.end(d); } }); });
srv.listen(0, async () => {
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const nuevo = async (o = {}) => {
    const page = o.page || await (await b.newContext({ locale: 'es-ES', viewport: { width: 360, height: 640 }, deviceScaleFactor: o.escala || 1 })).newPage();
    page.errores = [];
    page.on('console', (m) => { if (['error', 'warning'].includes(m.type()) && !/GL Driver|WebGL|swiftshader|404|AudioContext/i.test(m.text())) page.errores.push(m.text().slice(0, 400)); });
    page.on('pageerror', (e) => page.errores.push('EXC ' + (e.stack || e.message).slice(0, 700)));
    await page.goto('http://127.0.0.1:' + srv.address().port + '/', { waitUntil: 'load' });
    await page.addScriptTag({ content: `
      gdjs.RuntimeGame.prototype.startGameLoop && 0;
      const R0 = gdjs.RuntimeGamePixiRenderer || gdjs.RuntimeGameRenderer; R0.prototype.startGameLoop = function (f) { window.__f = f; };` });
    await page.waitForFunction(() => window.__f, null, { timeout: 60000 });
    if (o.preview) await page.evaluate(() => { gdjs.RuntimeGame.prototype.isPreview = () => true; });
    await page.evaluate(() => {
      let t = performance.now();
      window.paso = (n, ms = 33) => { for (let i = 0; i < n; i++) window.__f(ms); };
      window.juego = () => window.__g; const s0 = gdjs.SceneStack.prototype.step; gdjs.SceneStack.prototype.step = function (e) { window.__g = this._runtimeGame; return s0.call(this, e); };
      window.sc = () => window.__g.getSceneStack().getCurrentScene();
      window.dibuja = false;
      window.toca = (x, y) => { const i = __g.getInputManager(); i.onMouseMove(x, y); i.onMouseButtonPressed(0); paso(2); i.onMouseButtonReleased(0); paso(1); };
      // robot(n, f): n fotogramas; pasa dialogos y elige cartas; f(jugador) mueve
      window.robot = (n, f) => { for (let k = 0; k < n; k++) { const e = T('Temporal.Partida.Flujo.MenuEstado');
        if (N('Temporal.UI.Dialogo.Abierto') > 0) { if (k % 8 === 0) toca(360, 1000); }
        else if (e !== 'Jugando' && e !== 'Cinematica' && k % 10 === 0) toca(360, 640);
        const j = O('Jugador')[0]; if (e === 'Jugando' && j && f) f(j, k); paso(1); } return T('Temporal.Partida.Flujo.MenuEstado'); }; const P = Object.getPrototypeOf(window.__g ? 0 : gdjs.RuntimeScenePixiRenderer.prototype) && gdjs.RuntimeScenePixiRenderer.prototype, r0 = P.render; P.render = function () { if (window.dibuja) return r0.apply(this, arguments); };
      window.V = (r, o) => { const p = r.split('.'); let c = o ? o.getVariables() : (window.sc().getVariables().has(p[0]) ? window.sc().getVariables() : window.__g.getVariables()); let v = c.get(p[0]); for (const k of p.slice(1)) v = v.getChild(k); return v; };
      window.N = (r, o) => V(r, o).getAsNumber(); window.T = (r, o) => V(r, o).getAsString();
      window.O = (n) => window.sc().getObjects(n) || [];
    });
    return page;
  };
  const hilo = async (page, seg, ms = 33) => { const n = Math.round(seg * 1000 / ms); for (let i = 0; i < n; i += 10) await page.evaluate(([k, m]) => paso(k, m), [Math.min(10, n - i), ms]); };
  const foto = async (page, f) => { const u = await page.evaluate(() => { dibuja = true; paso(1, 20); dibuja = false; return document.querySelector('canvas').toDataURL('image/jpeg', 0.9); }); fs.writeFileSync(f, Buffer.from(u.split(',')[1], 'base64')); };
  const entrar = async (page, nivel, seg = 0) => {
    await hilo(page, 0.5);
    await page.evaluate((n) => { V('Escenario.EscenarioSeleccionado').setString(n); window.__vieja = sc(); V('Escenario.Transiciones.Estado').setString('Reposo'); V('Escenario.Transiciones.Solicitud.Modo').setString('Escena'); V('Escenario.Transiciones.Solicitud.Destino').setString('Game'); }, nivel); // por la transicion real: pide las imagenes del nivel
    for (let i = 0; i < 400 && !(await page.evaluate(() => { paso(1); return !!sc() && sc() !== __vieja && sc().getName() === 'Game'; })); i++) await new Promise((r) => setTimeout(r, 50));
    for (let i = 0; i < 150 && await page.evaluate(() => { robot(10); return T('Temporal.Partida.Flujo.MenuEstado') !== 'Jugando'; }); i++);
    if (seg) await hilo(page, seg);
  };
  let c = 0; const t0 = Date.now();
  try { await guion({ nuevo, hilo, foto, entrar }); } catch (e) { console.log('FALLO', e.message.slice(0, 900)); c = 1; }
  console.log('tiempo', ((Date.now() - t0) / 1000).toFixed(1)); await b.close(); srv.close(); process.exit(c);
});
