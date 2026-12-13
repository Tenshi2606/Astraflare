# Astraflare — Estado del proyecto

Última revisión: 2026-12-11 (fluidez y control).

Categorías (no se mezclan):
1. **Bugs confirmados:** causa demostrada en el archivo **y** reproducida en el juego.
2. **Bugs potenciales:** hay evidencia en el archivo, pero falta la prueba o la causa no está demostrada.
3. **Herramientas de debug:** atajos intencionados para pruebas. No son bugs.
4. **Pendientes de auditoría:** zonas sin revisar o sin verificar.
5. **Mejoras técnicas recomendadas:** cambios opcionales, no son errores.

Un bug pasa a **Corregido** solo tras una revisión.

## 1. Bugs confirmados
Ninguno por ahora.

## 2. Bugs potenciales pendientes de verificar

### P1. Las migraciones de guardado v2 y v3 nunca se ejecutan
- **Ubicación:** `Sistema_Guardado`, paso "6) Migraciones encadenadas".
- **Evidencia en el archivo:**
  - `Guardado.Config.VersionActual = 1`.
  - Los bloques de migración exigen `Guardado.Config.VersionActual >= 2` y `>= 3`.
  - Al guardar se hace `Perfil.Version = VersionActual`, es decir, 1.
- **Impacto probable:** un guardado antiguo con la mejora `"Daño"` no copiaría su nivel a `"Dano"` (ID actual en `Datos.MejorasPermanentes.DB`).
- **Falta para confirmar:** prueba con un guardado antiguo; saber si existen guardados reales anteriores a v3 (si no, impacto nulo); decidir la versión correcta del formato.

### P2. La mejora permanente Suerte multiplica los drops por 7 en el nivel 1 — **Corregido** (probado en el juego, 2026-12-11)
- **Ubicación:** `Datos.MejorasPermanentes.DB.Suerte`; se lee en `Game` > "3) Puentes Sincronizar" (bono = `ValorPorNivel * NivelActual`), `Stats.Suerte = 1 + SuerteBonus` y `Recompensas_Drops` > "Aplicar Suerte" (`min(100, Chance * Stats.Suerte)`).
- **Causa (verificada en el archivo):** `ValorPorNivel = 6` daba x7 / x13 / x19 en los niveles 1 a 3.
- **Cambio:** `ValorPorNivel 6 → 0.06`, `EscalaUI 1 → 100`, `Unidad "" → "%"` (mismo patrón que `Dano`). Ahora x1.06 / x1.12 / x1.18 y el menú muestra "+6%". Backup: `Backups/Astraflare_20261211_0615.json`.
- **Guardado:** compatible; solo se guarda `NivelActual`, el bono se recalcula al iniciar `Game`.
- **Falta:** prueba en el juego (menú muestra +6%/+12%/+18%; tasa de drops razonable) y validar el balance (+18% relativo al máximo puede quedarse corto).

### P3. El tick de Quemadura usa el daño de la primera instancia — **Corregido** (Fase 2 validada en el juego, 2026-12-11)
- **Resolución:** el tick DoT de `Combate_Dano` va ahora dentro de "Para cada objeto" (una petición por instancia).
- **Ubicación:** `Combate_Dano` > "Aplicar daño", evento de tick de Quemadura.
- **Evidencia en el archivo:**
  - El evento no tiene "Para cada objeto".
  - Fija `PeticionDano.Cantidad = Grp_Enemigos.Stats.Estados.QuemaduraDano` con varias instancias seleccionadas (se lee la primera).
  - El Link a `Combate_DanoPeticion` aplica ese valor a todas.
- **Impacto probable:** solo si las quemaduras activas tienen distinto daño (por ejemplo, si `DanoMult` cambió entre aplicaciones).
- **Falta para confirmar:** prueba con varios enemigos quemados con distinto `QuemaduraDano`.
- **Corrección propuesta (si se confirma):** envolver el tick en "Para cada objeto Grp_Enemigos".
- **Decisión 2026-12-11:** no se parchea aislado; se resuelve dentro de la Fase 2 (DoT centralizado) de `PlanImplementacion.md`.

### P4. Los niveles 2 y 3 de Suerte cuestan 0 monedas — **Corregido** (probado en el juego, 2026-12-11)
- **Ubicación:** `Menu_SelectorMejoras` > "1) Coste de mejoras (fuente unica)".
- **Evidencia en el archivo:** coste = `floor(CostoBase * pow(MultiplicadorCosto, NivelActual))` y `Suerte.MultiplicadorCosto = 0` → 500, 0, 0.
- **Falta para confirmar:** comprobar en el menú que el nivel 2 sale gratis y la intención de diseño. `Revivir` también tiene 0 pero su máximo es 1, así que no le afecta.
- **Corrección:** aplicado `MultiplicadorCosto 0 → 1.5` (500, 750, 1125), decisión de Tenshi. Backup previo: `Backups/*_preP4.json`.

### P5. Seis expresiones leen datos de Fuego Voraz en la entrada de Explosión Nuclear — **Corregido** (probado en el juego, 2026-12-11)
- **Ubicación:** `Jugador_Control` (FactorHabilidad, `ReduccionPenalizacion`), 3 acciones `PeticionDano.Quema = ...QuemaDuracion` fuera de `Habilidad_Lanzallamas`, `Combate_Enemigos` 1 (`ExplosionRadio`, `ExplosionDano`).
- **Evidencia en el archivo:** usan `ConfigGame.Combate.Mejoras.DB.ExplosionNuclear.Niveles[Jugador.MejorasRun.Bonos.FuegoVorazNivel - 1].<campo>` (antes `EsferaExplosionAmpliada`); esos campos solo existen en `DB.FuegoVoraz.Niveles`. `Habilidad_Lanzallamas` 5 usa correctamente `DB.FuegoVoraz`.
- **Impacto probable:** valor 0 → sin reducción de penalización de movimiento, quemadura de duración 0 en esas rutas y explosión de radio/daño 0.
- **Falta para confirmar:** prueba con Fuego Voraz nv1-3. **Corrección aplicada (decisión de Tenshi):** `ExplosionNuclear` → `FuegoVoraz` en las 6 expresiones; todos los campos existen en `DB.FuegoVoraz.Niveles`.

- **Música del menú en partida (Android), 2026-12-12: bug potencial.** `Sistema_Musica` > JsCode: al cambiar de pista se llamaba a `stopMusicOnChannel`; el motor (`HowlerSound.stop`) lo ignora si la pista aún carga y la reproduce al terminar (verificado en el código del motor y simulado; no reproducido en un teléfono). Además el fundido la deja casi en silencio, así que puede no explicar todo el síntoma. Cambio: `silenciar()` pone volumen 0 y la detiene cuando intente sonar. Probar en APK.

## 3. Herramientas de debug
Atajos de teclado intencionados. Solo se disparan con teclado físico (PC, web, o Android con teclado). Todos usan "Tecla de texto pulsada" + "Disparar una vez". Ninguno está desactivado.

| ID | Escena > grupo | Tecla | Efecto |
|---|---|---|---|
| D1 | `Menu Principal` > "0) Debugs Temporales" | E | `Perfil.Economia.MonedasTotales += 1000` y `Guardado.SolicitudGuardado = 1`. |
| D2 | `Menu Principal` > "0) Debugs Temporales" | Y | Transición de menú a "Opciones", efecto "Cortina". |
| D3 | `Menu Principal` > "0) Debugs Temporales" | U | Transición de menú a "Jugar", efecto "Fundido". |
| D4 | `Menu Principal` > "0) Debugs Temporales" | I | Transición de menú a "Opciones", efecto "Iris". |
| D5 | `Game` > "A) BASE Y DEPURACION" | E | `Temporal.Partida.Progreso.Distancia += 300` y `Jugador.ArmaActual.Stats.Dano += 50`. |
| D6 | `Game` > "A) BASE Y DEPURACION" | R | `Jugador.Barra.Energia += 100`. |

Notas:
- **D1 es el más delicado:** escribe en `Perfil` y pide guardado, así que las 1000 monedas **quedan persistidas** en el guardado ("PartidaGuardada"/"MiProgreso"). No se revierte al cerrar el juego.
- D2 a D4 solo escriben `Escenario.Transiciones.Solicitud.{Destino, Modo, Efecto}`; sirven para probar los efectos de transición.
- D5 y D6 solo afectan a la partida en curso. Las transiciones (D2 a D4) y D5/D6 no tocan el guardado directamente.
- Los comentarios de D5/D6 dicen "Debug desactivado" y "+10 daño", pero los eventos están activos y la acción suma +50. Es un comentario desactualizado, no un fallo de lógica.
- Antes de una build de publicación, desactivar o retirar D1 a D6 (ver M1).

## 4. Pendientes de auditoría
- [ ] **A1. Enemigos:** rol, IA y ataques de cada entrada de `ConfigGame.Combate.Enemigos.DB` (Abrojo_Alfa, Abrojo_Beta, Enemigo_Plantilla, Flor_Explosiva, Gravitator, Hexaptero_Esmeralda, Meteoro, Phantasma, Polilla_Espiral, Tronco). Confirmar que `Enemigo_Plantilla` no aparece en partida.
- [ ] **A2. Jefes:** lista de jefes por escenario (`Datos.Escenarios.DB[esc].Bosses`), objetos `Nave` y `BroteGuardian` (`Grp_Bosses`), ataques, fases y recompensa.
- [ ] **A3. Tiers:** contenido de `Datos.Escenarios.DB[esc].Tiers` por escenario, condiciones de avance (distancia y `KillsRequeridas`) y curva de dificultad.
- [ ] **A4. Base de habilidades posiblemente duplicada:** `Datos.HabilidadesDB` y `ConfigGame.Combate.Habilidades.DB` tienen las mismas claves. Verificar si duplican datos o cumplen roles distintos (menú frente a combate).
- [ ] **A5. Escenario `Test`:** confirmar que no es accesible para el jugador.
- [ ] **A6. `Efectos_Luces`:** lógica y topes de instancias.
- [ ] **A7. `Jugador_HabilidadesMejoras`:** selección de cartas y evoluciones.

## 5. Mejoras técnicas recomendadas
- **M1. Bandera de debug:** agrupar D1 a D6 bajo una sola condición (propuesta nueva: una variable global de debug que no exista hoy en el proyecto) o desactivar los grupos antes de publicar.
- **M2. Comentarios de debug en `Game`:** actualizarlos para que digan lo que hacen los eventos (activos, +50 de daño).
- **M3. Versión del formato de guardado:** decidir el valor correcto de `Guardado.Config.VersionActual` (relacionado con P1).
- **M4. Revisión de traducciones:** hecha 2026-12-11 (2 claves huérfanas borradas: `Btn_Idioma`, `UI_SiguienteNivel`).
- **M5. Portugués:** añadido 2026-12-11 (`Textos.pt` + selector existente). Prueba en el juego pendiente; revisar textos largos en pt.
- **M6. Habilidades nuevas, pendientes de Tenshi:** iconos de carta (copia del de Esferas), texturas placeholder (Espina, círculo de marcas), balance, no hay mejora de "daño de contacto" (solo sinergia de Cadencia), la Plaga no envenena jefes por contagio.
- **M7. Revisión QoL 2026-12-11 (solo lectura, sin cambios):** (a) Esferas Ígneas y Hojas de Hades siguen amontonándose según Tenshi; no se halla la causa leyendo eventos (bug potencial; prueba pendiente), (b) menú Opciones solo tiene Sonido/Créditos: faltan filtro CRT, vibración, modo de control (Arrastre/Joystick), sacudida de cámara, (c) Derrota/Victoria sin botón de reintentar, (d) `LockBotones` 0,3 s tras cada botón ignora toques rápidos, (e) `MenuAmbiente.mp3` SÍ se usa vía `Datos.Musica.Defecto.Menu` (corregido 2026-12-11). Resuelto 2026-12-11 (prueba pendiente): (a) órbitas rehechas, (b) opción Filtro CRT, (c) Derrota/Victoria vuelven al mapa. También resuelto 2026-12-11 (prueba pendiente): submenú Opciones > General (Filtro CRT + Vibración); el modo de control se quitó de Opciones por decisión de Tenshi (queda Arrastre fijo). Siguen abiertos: sacudida de cámara, `LockBotones`.
- **M8. Música:** solo `MenuAmbiente` tiene audio; falta asignar `Recurso` a Nivel_*/Boss_*; Habilidades/Mejoras cortan la música (propuesta: usar `MenuAmbiente` en `Datos.Musica.Estados`).

## Decisiones
- 2026-12-11: aprobada la estructura `CLAUDE.md` (reglas), `Documentacion/Arquitectura.md` (mapa técnico) y `Documentacion/EstadoProyecto.md` (estado). Nombre oficial: Astraflare.
- 2026-12-11: los atajos E/R de `Game` y E/Y/U/I de `Menu Principal` son herramientas de debug, no bugs.
- 2026-12-11 (selector): `Datos.Escenarios.DB[Id]` tiene dos flags nuevos en TODAS las entradas: `Oculto` (1 = no se dibuja nodo, ruta ni etiqueta en `Menu_SelectorMapa`; Cueva, Test y Abismo = 1 para ocultarlos sin perder datos, para verlos poner 0) y `SoloAviso` (1 = Aceptar no entra en Game, solo `sfx_error`; Proximamente = 1). Nuevo escenario `Proximamente` (X360 Y450, `DesbloqueadoInicial` 0, se desbloquea al vencer a Bosque porque está en `Bosque.SiguienteDesbloqueo`, último de la lista). Scroll vertical conservado (`Alto` 3000): Bosque Y2800, Proximamente Y2350. Nombres ES/EN/PT: Test Abismo, Test General, Test Cueva.
- 2026-12-11 (juego): `ConfigGame.Combate.Tiempo.Escalas.General = 0` (el menú General no existía en las escalas). `Combate_Generador` 3.8 borra las luces `VFX_LuzUniversal` ligadas a `ProyectilesJugador` antes de borrarlos. Fondos `BG_*`: ancho 800 → 720 y `ConfigGame.AudioCamara.Ambiente.Creacion.X` -32 → 0 (la textura mide 720: sobraban 80 px que repetían el borde). Sigue abierto: las texturas de 1588 px de alto no enlazan en vertical (arte).
- 2026-12-11 (jefes): los presets `ConfigGame.Combate.Bosses.VFX.Presets.*` tienen `Sonido` (clave: CanonGrande, CanonPequeno, Espinas, Roca o "") y `Volumen`. `Efectos_Feedback` 4.9.2 reproduce el WAV de cada clave al crear el VFX, con antirrepetición `ConfigGame.AudioCamara.Sonido.Intervalos.<Clave>` / `Temporal.Sonido.Ultimo<Clave>`. Una clave nueva requiere su evento (el recurso de audio no puede ser dinámico). DisparoCanonGrande/Pequeno: `Adelante` 30 y `Centrar` 0 (antes +30 fijo hacia abajo, quedaba dentro del cañón cuando apuntaba arriba en Meteoros). El disparo pasivo de la Nave usa `EsferaCanonGrande` (copia de EsferaEnergia, velocidad 850). Generador de los WAV: `Herramientas/generar_sfx_jefes.js` (Node). Panel de escenarios: ajuste de línea a `Panel.Ancho - 2 * Panel.MargenTexto` (40).
- 2026-12-12 (sistemas nuevos, Tenshi): críticos 2% base ×2 solo en el disparo (las habilidades, explosiones, DoT y piezas no critan; se amplía con `Critico.Fuentes`); el golpe de gracia usa el daño real con crítico. Minas: delante del jugador dentro del carril, esperan si están al máximo, afectan a jefes, sin tiempo de vida. Fusión: sustituye la carta del hueco 0 (Habilidad). Contador de fragmentos del menú Habilidades movido bajo el botón Volver (pared lisa), solo datos; el de monedas del menú Mejoras no cambia. Corrección del informe del 12-12: el icono y el texto del contador **no** se solapaban (el icono tiene el origen en el centro); el problema era solo que estaban sobre el teléfono dibujado.

- 2026-12-12 (sonido, Tenshi): intro `sfx_intro_solarin.wav` (3.9 s, estéreo) sincronizada con los 16 cuadros de `LogoEstudio` (destello 0.08 s, llamarada 0.32 s, glitch 0.56 s, SOLARIN 0.80 s, STUDIOS 1.0 s). Música: `MenuHabilidades` ↔ `MenuMejoras` intercambiadas (Habilidades = MusicaTienda, Mejoras = MusicaHabilidades). Clics de UI de 2017 (switch8, mouseclick1, switch1) sustituidos por `sfx_ui_toque/mapa/alterna.wav`. Sonidos nuevos con throttle donde puede repetirse (`Intervalos.Critico`, `Intervalos.PlagaNube`). Los SFX se generan con `Herramientas/generar_sfx_mejoras.js` (no se pudieron escuchar en la sesión: ajustar volúmenes/volumen por oído).

- 2026-12-12 (audio y parpadeo, Tenshi): el menú usa el loop `MusicaMenuRelax.ogg` (16 compases, 76 BPM, Volumen 80) en lugar de `MenuAmbiente.mp3`; en derrota la caída del título suena con `sfx_derrota_letras.wav` (`Golpe.mp3` queda solo para victoria); la gracia de reanudar ya no se aplica con el reloj de partida recién iniciado (quitaba el parpadeo al empezar). Generador: `Herramientas/generar_derrota_menu.js`.
- **Bug potencial (alto), 2026-12-12:** en el archivo actual (cambio hecho después del commit 0.0.2) los eventos de `Habilidad_Lanzallamas`, `Jugador_Control` (7.2.2) y `Combate_Enemigos` leen `Mejoras.DB.ExplosionNuclear.Niveles[...]` con el índice de Fuego Voraz; esos campos (Onda*, Quema*, Explosion*) solo existen en `DB.FuegoVoraz`. Falta reproducirlo en el juego (Lanzallamas + Fuego Voraz).

- 2026-12-12 (avisos, pausa y slots, Tenshi): sonidos para los avisos de Círculos, Abanico y Embestida de la Nave y el Barrido de brazos del Brote, aparición de élite, latido con vida baja (`Sonido.VidaBaja.Umbral` 0.3, `Intervalos.Latido` 1.1) y compra sin fondos. El recuento de monedas de resultados ya tenía sonido. En pausa se ven las mejoras de la run (`IconoMejora`, iconos provisionales en `assets/iconos_mejoras/`). Base de slots: `Mejoras.Slots.Max` = 0 (sin límite, decisión pendiente).
- **Decisión tomada (diseño de mejoras), 2026-12-12:** Resonancia ya no da cadencia (daño 12/22/28/35%); Frenesí eliminado y fusionado en Sobrecarga (+25% daño y cadencia 8 s, vía `StatExtra`/`ValorExtra`); Reacción en Cadena Nv2 sube a 18%; Atracción Gravitatoria da +2/2/3% de daño por moneda (máx. 5/7/7 cargas) en lugar de velocidad; Hojas de Hades destruyen balas con `Proyectiles.DB[Tipo].Bloqueable` = 1 (no: Carril*, Raiz*, Roca, EsferaCanonGrande). Pendiente de prueba en el juego.
- **Bug resuelto (estático), 2026-12-12:** FuegoVoraz → ExplosionNuclear al guardar. Causa probable: `ConfigGame.Combate.Mejoras.DB.FuegoVoraz` tenía el mismo `persistentUuid` que `DB.ExplosionNuclear` (copia de variable); GDevelop sigue los renombres por ese id y reescribía las referencias. Se le asignó un id nuevo; ya no quedan uuid repetidos en variables globales ni de escena. **Pendiente:** 60 variables de objeto comparten uuid entre objetos distintos (objetos copiados); no se tocó. Confirmar guardando en GDevelop que FuegoVoraz se mantiene.
- 2026-12-12: élites con borde blanco fino (`Elites`, Outline 2.5) y brillo morado (`ElitesBrillo`, Glow); pausa con mejoras arriba (`PausaMejoras.YBase` 150) y `PausaFondo` ajustado a y 400, alto 600 (comprobar submenús Opciones/Sonidos); créditos estilo Star Wars en `Menu_Creditos`.

## Registro de revisiones
| Fecha | Tipo | Alcance | Resultado |
|---|---|---|---|
| 2026-12-11 | Auditoría (sesión anterior) | Referencias a variables, objetos, traducciones, presets de feedback y sonidos | Consistentes. Hallazgos que hoy son P1 a P3 y D1 a D6. |
| 2026-12-11 | Inspección de solo lectura | Arquitectura y evidencia de P1 a P3 | Evidencia en el archivo; ninguno probado en el juego. |
| 2026-12-11 | Inspección de solo lectura | Grupos de debug de `Menu Principal` y `Game` | Documentados D1 a D6 con sus acciones exactas. |
| 2026-12-11 | Implementación | P2 Suerte: `ValorPorNivel`, `EscalaUI`, `Unidad` en `Datos.MejorasPermanentes.DB.Suerte` | JSON válido, diff de 3 valores, sin cambios de referencias. Prueba en el juego pendiente. Detectado P4. |
| 2026-12-11 | Implementación | P4: `Datos.MejorasPermanentes.DB.Suerte.MultiplicadorCosto` 0 → 1.5 | JSON válido, diff de 1 valor. Prueba en el juego pendiente. |
| 2026-12-11 | Auditoría (Fase 0) | Dependencias de las 6 fases de `PlanImplementacion.md` | Mapa en `MapaDependencias.md`. Sin bugs nuevos. Hallazgos: 2 quemaduras distintas, carga solo por impactos de proyectil, contadores de menú en la misma posición. |
| 2026-12-11 | Implementación (Fase 1) | Renombrado de 7 claves de `ConfigGame.Combate.Mejoras.DB` y todas sus referencias | JSON válido y con formato idéntico; 0 referencias viejas; NivelPorMejora = claves DB; iconos, textos es/en, sinergias y patrones resuelven; Links intactos. Detectado P5. Prueba en el juego pendiente. Sin backup (preferencia: cada 5 cambios; van 2 desde `_preP4`). |
| 2026-12-11 | Implementación | P5: 6 expresiones de Fuego Voraz apuntan ahora a `DB.FuegoVoraz` | JSON válido, diff de 6 textos. Prueba en el juego pendiente. Cambios desde último backup: 3. |
| 2026-12-11 | Implementación (Fase 2) | Sistema DoT centralizado: `ConfigGame.Combate.Estados.DB` (Quemadura, Veneno, Sangrado), `PeticionDano.Estado/EstadoDano`, ticks por instancia en `Combate_Dano` (enemigos y bosses), flotantes por tipo (naranja/verde/rojo), Venganza Ígnea nv2 migrada, limpiezas | JSON válido y con formato idéntico; 0 referencias a `QuemaduraT/Tick/Dano`, `Represalia.QuemaduraIntervalo/Duracion` (borradas, ahora en DB); textos es/en añadidos. Backup `_0652_preF2` (contador a 0). Prueba en el juego pendiente. Piezas de jefe: sin DoT. |
| 2026-12-11 | Prueba en el juego (Tenshi) | Fases 1 y 2 | Funcionan. Fases 1 y 2 validadas; P3 corregido. |
| 2026-12-11 | Implementación (Fase 3) | Carga de habilidad por daño efectivo: `ConfigGame.Combate.Carga` (`PorHabilidad`, `MultBoss`), `PeticionDano.Carga`, cálculo en `Combate_DanoPeticion` (enemigos, bosses, piezas); quitada la carga por impacto de `Jugador_Disparos` 2.2 | JSON válido y con formato idéntico; variables nuevas declaradas; Links intactos; Reacción en Cadena y Enfriamiento Ardiente sin cambios. Backup `_0714_preF3` (contador a 0). Prueba en el juego pendiente. |
| 2026-12-11 | Prueba en el juego (Tenshi) | P2, P4, P5 | Funcionan. Corregidos. |
| 2026-12-11 | Implementación (Fases 4, 5 y 6) | F4 desbloqueo → selector con cámara y pop; F5 alerta "¡ALERTA!" antes de todo jefe; F6 posiciones por menú de icono y contadores | JSON válido y con formato idéntico; variables, objeto `TextoAlertaBoss` (con carpeta) y textos es/en declarados; Links intactos. Sin backup nuevo (1 lote desde `_0714_preF3`). Prueba en el juego pendiente. |
| 2026-12-11 | Implementación (fluidez y control) | Delta del jugador sin hitstop, suavizado `1-exp`, joystick 750/0.6, modo Arrastre 1:1 (por defecto), gracia al reanudar 0.8 s, pausa automática al minimizar (JsCode vía registro); plantillas `Boss_Plantilla` y `Enemigo_Plantilla` completadas con las variables que ya tienen todos los jefes/enemigos; 3 comentarios obsoletos de la primitiva Disparo | JSON válido y con formato idéntico; variables nuevas declaradas; helper JS probado con node (marca y consumo). Backup `_0811_preFeel`. Prueba en el juego pendiente (sobre todo el modo Arrastre en móvil y la pausa al minimizar en Android). |
| 2026-12-11 | Implementación (jefes, decisión de Tenshi) | Nave: E5 Meteoros → primitiva nueva `LluviaEnemigos` (CreateByName en `Grp_Enemigos`, tope por nombre con `ObjectName()`); E6 Ráfagas → primitiva nueva `Rafagas` (`SlotsDisparo` en bits). Mismos valores y mismo fin (Recuperacion 0; LluviaEnemigos reinicia `TimerPasivo` como antes) | JSON válido y con formato idéntico; 0 referencias a `Ataques.Meteoros/Rafagas`; variables nuevas declaradas (`Estado.ObjetosVivos`, campos de datos). Backup `_0811_preFeel` (2 lotes desde él). Prueba en el juego pendiente: pelea de la Nave en fase 1-2. |
| 2026-12-11 | Implementación (habilidades) | EsferasIgneas con 2 esferas en sentido opuesto; nuevas habilidades Hojas de Hades y Plaga Infernal (datos, textos es/en, objetos, eventos, Links) | JSON válido, formato idéntico. Prueba en el juego pendiente. Backup `_0846_preHabilidades` (cambios desde entonces: 3). |
| 2026-12-11 | Investigación | Informe de Tenshi: `FuegoVoraz` cambia a `ExplosionNuclear` al guardar variables de escena | **Bug potencial, no reproducido:** en el archivo actual y en todos los backups `Habilidad_Lanzallamas` tiene 40 refs a `DB.FuegoVoraz` y 0 a `ExplosionNuclear`. Falta: comparar el archivo antes/después de guardar en GDevelop (posible refactor de renombrado). |
| 2026-12-11 | Implementación (idioma) | Portugués (`Textos.pt`, `Datos.Idiomas.DB.pt`, overlay en `Sistema_Idioma`); 2 claves huérfanas borradas; `HojaHades`/`PlagaZona` a carpeta de objetos | JSON válido, formato idéntico. Backup `_0930_prePortugues`. Prueba pendiente. |
| 2026-12-11 | Implementación (balance, permiso de Tenshi) | Bosque: Vida/Daño de tiers 1-4 y 8-11 (T4 y T11 = crescendo antes de jefe, más spawns y élites); Resonancia DanoMult 0.1/0.2/0.3; Daño permanente 5% → 8%/nivel (textos es/en/pt) | JSON válido. Estimación en papel, sin probar en el juego. |
| 2026-12-11 | Implementación | Cadencia fusionada en Resonancia (4 niveles); 3 niveles para Adaptación/Atracción/Cosecha/Perforación; `CostoFragmentos` por escenario + escenario especial `Abismo`; 7 sonidos nuevos + explosión + vibración | JSON válido, formato idéntico, recursos de audio existen. Backup `_1000_preFusion`. Prueba en el juego pendiente. |
| 2026-12-11 | Implementación | Órbitas con renumeración por fotograma; `Sistema_Opciones` + opción Filtro CRT (guardada); Derrota/Victoria → mapa en el último escenario; revisión del sistema de música | JSON válido, formato idéntico, sin variables duplicadas. Backup `_1500_preOrbitas`. Prueba en el juego pendiente. |
- **M9. Sonidos de game feel 2026-12-11 (prueba pendiente):** 8 SFX nuevos generados (`sfx_xp`, `sfx_pieza`, `sfx_jefe_muerte`, `sfx_transicion`, `sfx_derrota`, `sfx_revivir`, `sfx_habilidad`, `sfx_elegir`) y `sfx_impacto`/`sfx_muerte_enemigo` rehechos (versiones anteriores en `Backups/sfx_v1/`). Impacto y XP con límite de frecuencia (`Temporal.Sonido.UltimoImpacto` 0,04 s, `UltimoXP` 0,035 s). Backup `_2015_preGeneralSonidos`.
- **M10. Sonidos ronda 2 2026-12-11 (prueba pendiente):** 9 SFX nuevos (`sfx_compra`, `sfx_desbloqueo`, `sfx_cura`, `sfx_listo`, `sfx_pausa`, `sfx_reanudar`, `sfx_golpe_jefe`, `sfx_disparo_enemigo`, `sfx_victoria`) conectados en Menu_SelectorMejoras/Habilidades, Jugador_HabilidadesMejoras (cura), Interfaz_HUD (habilidad lista, una vez con `Once`), Sistema_EstadosGame (pausa/reanudar), Combate_DanoPeticion (golpe a jefe, sin DoT ni explosiones), Combate_ProyectilesEnemigos y Interfaz_DerrotaVictoria. Con límite de frecuencia: `Temporal.Sonido.UltimoCura/UltimoGolpeJefe/UltimoDisparoEnemigo`. El sonido de prueba del slider SFX ya existía. No hechos (QoL, Tenshi eligió solo sonidos): LockBotones, aviso de compra insuficiente, cuenta atrás al reanudar, sacudida de cámara apagable, música en Habilidades/Mejoras. Backup `_2045_preSonidos2`.
- **M11. Música, lanzallamas y fragmento 2026-12-11 (prueba pendiente):** loops propios `assets/musica/MusicaHabilidades.ogg` (misteriosa, ~55 s) y `MusicaTienda.ogg` (relajante lo-fi, ~46 s), asignados solo con `Datos.Musica.Contextos.MenuHabilidades/MenuMejoras.Recurso` (el gestor ya los usaba por estado). `sfx_impacto` rehecho (mini explosión de fuego, sin saturar). Lanzallamas: `sfx_llama_inicio` al encender y `sfx_llama` en bucle cada `Intervalos.Llama` mientras exista el cono. `sfx_fragmento` sustituye a la moneda al recoger fragmentos. Texto arcoíris: `TextoFragmentoObtenido` (jefe) y flotantes con `Tipos[t].Arcoiris` (vueltas/s; solo Fragmento = 1,5). Todos los límites de frecuencia de sonido pasan a `ConfigGame.AudioCamara.Sonido.Intervalos.*` (impacto 0,06 s). Scripts generadores en `Herramientas/`. Música y sonidos no escuchados por mí (solo comprobados por análisis de señal: costura del loop, picos). Backup `_2110_preMusica`.
- **M12. Música de nivel y jefes 2026-12-11 (prueba pendiente):** loops propios (estilo swing/Cuphead generado por script): `MusicaNivelBosque` (bosque mágico, Do mayor 150 BPM, ~51 s; también usada por Abismo), `MusicaBossNave` (swing marcial en Re menor 172 BPM, ~45 s), `MusicaBossBrote` (Mi menor 120 BPM, pesada, ~64 s, crece por secciones). Asignadas solo en `Datos.Musica.Contextos.Nivel_Bosque/Boss_Nave/Boss_BroteGuardian.Recurso`. Explosión de Esfera de Fuego: `sfx_explosion_esfera` (1,1 s; la explosión común sigue con Explosion 10), preset de cámara y hitstop `ExplosionEsfera` (shake 16 px, 0,45 s) y ráfaga de 5 `VFX_MiniExplosion` dentro del radio (tope 30). No hecho: efectos extra para otras habilidades. Backup `_2135_preNivelBoss`. Música no escuchada por mí; mezcla (melodía vs. ritmo) sin verificar.
- **M13. Música v3 y atenuación 2026-12-11 (prueba pendiente):** Tenshi dijo que la v2 sonaba infantil y fuerte. Bosque, Nave y Brote Guardián recompuestos como big band de aventura (sin campanas; saxo/metales con brillo dinámico, ride, fills y platos; compresión suave, pico 0,45). v2 guardada en `Backups/musica_v2/`. Volumen por contexto: Nivel_Bosque 55, Boss_* 60, MenuHabilidades/MenuMejoras 60. Atenuación: `Datos.Musica.Atenuar[MenuEstado]` (Pausa/Opciones/General 0,35, Creditos 0,5, SubidaNivel 0,45, Derrota/Victoria 0,4) → `Temporal.Musica.Atenuacion`, aplicada por `gdjs.projectFireMusic.atenuar` con rampa de 0,35 s; Sonidos no atenúa (para oír el volumen real). Backup `_2150_preMusicaV3`.
| 2026-12-11 | Implementación | Selector de escenarios, menú General, luces del jefe, fondos del Bosque | Backup `Backups/Astraflare_20261211_2215_preSelectorFondos.json`. JSON válido, formato idéntico salvo el cambio. Sin referencias rotas nuevas; es/en/pt = 194 claves. **Todo pendiente de prueba en el juego.** Ver "Decisiones". |
| 2026-12-11 | Implementación | Nave/Brote: VFX de boca, sonidos de disparo, proyectil rápido del cañón grande; ajuste de texto del panel de escenarios | Backup `Backups/Astraflare_20261211_2240_preSonidosNave.json`. JSON válido, sin referencias rotas nuevas, 4 recursos WAV nuevos existentes. **Pendiente de prueba en el juego** (posición del VFX en Meteoros, mezcla de volúmenes, velocidad 850). |
| 2026-12-12 | Implementación | Contador de fragmentos (datos), golpes críticos (helper `Combate_TiradaCritico`, número Critico, mejora Instinto Letal), habilidad Detonador Abisal (objeto `MinaAbisal`, módulo nuevo), registro de fusiones + primera fusión Hojas del Tártaro | Backup `Backups/Astraflare_20261212_0910_preSistemasNuevos.json`. JSON válido; diff de git: 10 líneas modificadas, el resto añadidas. Sin Links rotos ni objetos nuevos sin declarar; textos es/en/pt 210 claves cada uno. Prueba en el juego pendiente (lista en el mensaje de entrega). |
| 2026-12-12 | Implementación (sonido) | 12 WAV nuevos (intro, crítico, mina x3, fusión x2, hoja, plaga, UI x3) conectados; música Habilidades/Mejoras intercambiada; eliminados `click5.ogg`, `jingles_STEEL00.ogg`, `switch1/8.ogg`, `mouseclick1.ogg` y 5 archivos de `assets/` sin recurso (`Click_01.aac`, `Gun 5.aac`, `Hit 1.aac`, `Impact 1.aac`, `Jump_Light_01.wav`; recuperables con git) | Backup `Backups/Astraflare_20261212_0945_preSonidos.json`. JSON válido, sin Links rotos, todos los sonidos existen como recurso. Prueba auditiva pendiente. |
| 2026-12-12 | Implementación (audio, parpadeo) | Loop de menú nuevo, sonido de letras de derrota, parpadeo inicial | Backup `Backups/Astraflare_20261212_1040_preDerrotaMenu.json`. Pendiente prueba en el juego. |
| 2026-12-12 | Implementación (avisos, pausa, slots) | 7 SFX, evento externo `Interfaz_PausaMejoras`, objetos `IconoMejora`/`TextoIconoMejora`, base de slots | Backup `Backups/Astraflare_20261212_1110_preSlotsAvisos.json`. Validación estática sin Links rotos ni sonidos sin recurso. Pendiente prueba en el juego. |
| 2026-12-12 | Implementación (balance, élites, pausa, créditos, uuid) | Mejoras.DB, Proyectiles.DB, efectos élite, `Menu_Creditos`, `TextoCreditos` | Backup `Backups/Astraflare_20261212_1144_preBalanceCreditos.json`. Validación estática sin cambios en referencias rotas. Pendiente prueba en el juego. |
| 2026-12-12 | Implementación (música móvil, créditos, arte Brote) | `Sistema_Musica`, `Menu_Creditos`, `Datos.Musica`, `ProyectilesEnemigos`, `Proyectiles.DB` | Backup `Backups/Astraflare_20261212_1516_preMusicaBrote.json`. Marcas de Carril/Raíz reducidas al tamaño del golpe (escala 10→5 y 6→3). Validación estática sin referencias rotas; FuegoVoraz se mantiene tras guardar en GDevelop. Pendiente prueba en el juego. |

## Alfa — Bloque 1 (2026-12-13, prueba en el juego pendiente)
- **Limpieza:** borrados 279 archivos de arte/fuentes que ningún recurso referenciaba (recuperables con git) y 4 recursos sin archivo (`Marcas_Formas/*`, cierra ME-2). Backup: `Backups/Astraflare_20261213_1520_preAlfa1.json`. Los atajos de debug D1–D6 se dejan activos por decisión de Tenshi (CR-1 sigue abierto antes de publicar).
- **Créditos (C1, bug potencial, causa no demostrada):** `Sistema_Musica` M5 > evento "M6" llama a `gdjs.projectFireMusic.vigilar` en cada fotograma mientras `MenuEstado = "Creditos"`; si la pista objetivo no suena, la reinicia desde 0 (máx. 1 vez/s). Es una red de seguridad: no se ha reproducido el fallo original. **Prueba:** menú → jugar → volver → créditos (PC y APK); la música debe empezar desde el inicio y repetirse al acabar.
- **Versión:** objeto `TextoVersion` (Menu Principal, grupo `E) VERSION DEL JUEGO`), esquina inferior izquierda, lee `properties.version` por JS (hoy "v0.0.1"). Oculto en la Intro.
- **Balance de disparo (patrones en `ConfigGame.Combate.Disparos.Patrones`):** Fragmentación (Dispersión Nuclear) pasaba de ~14,7× el daño base por segundo a ~3,3× en Nv3 (MultDano 0,25/0,25/0,28; divisiones 0,06/0,1/0,055; Nv2 una sola generación). Salva Prismática 0,7/0,7/0,8; Perseguidor 0,8/0,9/1,1 con divisiones 0,25/0,3. Objetivo: en Nv3 ≈ 2× el DPS del disparo base (base = 1 disparo cada 0,6 s). Falta prueba de partida (primer jefe con daño "decente").
- **Mejoras permanentes** (`Datos.MejorasPermanentes.DB`): Daño 150×1,9, 5 niv., +5%; Vida 200×1,8, 5 niv., +300; XP 250×1,9, 5 niv., +10%; Suerte 300×1,8, 5 niv., +4%; Imán 200×2,2, 3 niv., +80; Regeneración 150×1,9, 5 niv., +2. Revivir queda en 10000 (1 nivel). Supuesto no verificado: ~250 monedas por partida. Los guardados antiguos siguen siendo válidos (niveles ≤ 3).
- **Páginas (base):** `Datos.Paginas.{DB,Orden}`, `Datos.Escenarios.DB[X].Pagina` y `OcultoBase`, `Escenario.Mapa.Pagina` (activa). `Menu_SelectorMapa` 2: recalcula `Oculto` al abrir (OcultoBase o página distinta), vuelve al último nivel desbloqueado de `Niveles` (si no hay desbloqueo pendiente) y dibuja `FondoPagina` (animación = `Datos.Paginas.DB[Pagina].Fondo`). **No hay aún botones para cambiar de página** (solo existe Mundo1).
- **Efectos:** cono de Fuego Voraz = 8 cuadros `assets/vfx/Llama_Cono_*.png` en `Hab_Lanzallamas` (misma máscara y origen); `FuegoBoton` (anillo de fuego, evento `Interfaz_HUD` 2.6) aparece con el botón listo y se apaga en ~0,45 s al usarlo. Generadores en `Herramientas/generar_llama_cono.py` y `generar_fuego_boton.py` (arte provisional, sin verlo en el juego).

## Alfa — Bloque 1, corrección (2026-12-13, prueba pendiente)
- **Cono del Lanzallamas:** restaurada la textura original (6 cuadros `640 sin título_*.png`); se eliminó el arte `Llama_Cono_*` y su generador. Lo que Tenshi pedía era la **llamarada de Fuego Voraz Nv1**: `Hab_OndaFuego` usa ahora `Onda_Solar_0..5` (media luna con lenguas; tinte naranja quitado en `Habilidad_Lanzallamas` porque el arte trae color; máscara cuadrada intacta) y el fuego sobre enemigos quemados `Hab_QuemaFuego` usa `Quema_Llama_0..5` (llama vertical, provisional). Generador: `Herramientas/generar_fuego_ondas.py`.
- **Dispersión Nuclear (Fragmentación):** subida ~40%: MultDano 0,35/0,35/0,4; divisiones 0,08/0,14/0,08 (≈1,4× / 2,0× / 2,9× el DPS base en Nv1/2/3 si todo impacta). Disparo de corto alcance (380–440 px).

## Alfa — Bloque 2 (2026-12-13, prueba en el juego pendiente)
- **Pesos de mejoras que suben daño:** Resonancia 5→4, Salva Prismática 5→4, Cazador Adaptativo 5→4, Perforación Infernal 6→5, Sobrecarga 3→2 (`Mejoras.DB[Id].Peso`).
- **Sonido:** `sfx_cura` a SFX×0,3 y `Intervalos.Cura` 0,3→1,0 s. Cada llamarada de Fuego Voraz (`Hab_OndaFuego`) suena con `sfx_llama_inicio` a tono 0,7 (provisional; el bucle `sfx_llama` no se tocó).
- **Resultados:** las mejoras de la run se muestran en el panel de Derrota/Victoria reutilizando `Interfaz_PausaMejoras` (variable `Temporal.UI.PausaMejoras.Modo` = "Pausa" o "Fin"; posición `ConfigGame.UI.PausaMejoras.FinYBase/FinYMax` = 600, entre las estadísticas y "Rendimiento"; opacidad = la del panel). Las 6 estadísticas del panel usan `KiwiSoda.ttf` como el título. **Pendiente de ver en el juego:** colisión visual con "Rendimiento" si hay más de 10 mejoras (2 filas), color del texto "Mejoras" sobre el panel.
- **Sin hacer (siguen pendientes):** guía tipográfica global (81 textos), inventario de sonidos faltantes, A1 animaciones de sprites.

- **Decisión 2026-12-13:** se acabaron los backups en carpeta (`Backups/`); el control de cambios es git (lo hace Tenshi). Los backups antiguos y `Backups/Astraflare_20261213_1520_preAlfa1.json` quedan como están, sin usar.

## Alfa — Bloque 3 (2026-12-13, prueba en el juego pendiente)
- **Tipografía:** regla: títulos, alertas, contadores y nombres en `KiwiSoda.ttf`; descripciones largas de cartas (`CartaDescripcion`, `CartaEvolucion`) siguen con la fuente por defecto por legibilidad. Cambiados a KiwiSoda: `TextoDescripcionEscenario`, `TextoCuentaRegresiva`, `TextoAlertaBoss`, `TextoNivelXP`, `TextoIconoMejora`, `CartaNombre` (22→24, mejora la jerarquía con la descripción de 18). Sin tocar tamaños de cajas: comprobar desbordes en es/en/pt.
- **Sonido:** `EsferasIgneas` suena al crearse cada esfera (`sfx_llama_inicio`, tono 1,3). Inventario de módulos sin sonido propio: `EsferaFuego` (usa `sfx_habilidad` al lanzar y `sfx_explosion_esfera`), disparos Salva/Dispersión/Perseguidor (comparten `sfx_disparo`). Sin hacer: sonidos propios de esos patrones y del tick de quemadura (evitar saturar).
- **A1 animaciones de sprites:** sin definir, no se ha tocado.
