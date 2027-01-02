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

### P1. Las migraciones de guardado v2 y v3 nunca se ejecutan — **Corregido en el archivo** (2026-12-22, `VersionActual` 1 → 3; falta prueba en el juego)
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
- **M3. Versión del formato de guardado (hecho 2026-12-22: 3):** decidir el valor correcto de `Guardado.Config.VersionActual` (relacionado con P1).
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
- 2026-12-11 (jefes): los presets `ConfigGame.Combate.Bosses.VFX.Presets.*` tienen `Sonido` (clave: CanonGrande, CanonPequeno, Espinas, Roca o "") y `Volumen`. `Efectos_Feedback` 4.9.2 reproduce el WAV de cada clave al crear el VFX, con antirrepetición `ConfigGame.AudioCamara.Sonido.Intervalos.<Clave>` / `Temporal.Sonido.Ultimo<Clave>`. Una clave nueva requiere su evento (el recurso de audio no puede ser dinámico). DisparoCanonGrande/Pequeno: `Adelante` 30 y `Centrar` 0 (antes +30 fijo hacia abajo, quedaba dentro del cañón cuando apuntaba arriba en Meteoros). El disparo pasivo de la Nave usa `EsferaCanonGrande` (copia de EsferaEnergia, velocidad 850). Generador de los WAV: `Herramientas/audio/generar_sfx_jefes.js` (Node). Panel de escenarios: ajuste de línea a `Panel.Ancho - 2 * Panel.MargenTexto` (40).
- 2026-12-12 (sistemas nuevos, Tenshi): críticos 2% base ×2 solo en el disparo (las habilidades, explosiones, DoT y piezas no critan; se amplía con `Critico.Fuentes`); el golpe de gracia usa el daño real con crítico. Minas: delante del jugador dentro del carril, esperan si están al máximo, afectan a jefes, sin tiempo de vida. Fusión: sustituye la carta del hueco 0 (Habilidad). Contador de fragmentos del menú Habilidades movido bajo el botón Volver (pared lisa), solo datos; el de monedas del menú Mejoras no cambia. Corrección del informe del 12-12: el icono y el texto del contador **no** se solapaban (el icono tiene el origen en el centro); el problema era solo que estaban sobre el teléfono dibujado.

- 2026-12-12 (sonido, Tenshi): intro `sfx_intro_solarin.wav` (3.9 s, estéreo) sincronizada con los 16 cuadros de `LogoEstudio` (destello 0.08 s, llamarada 0.32 s, glitch 0.56 s, SOLARIN 0.80 s, STUDIOS 1.0 s). Música: `MenuHabilidades` ↔ `MenuMejoras` intercambiadas (Habilidades = MusicaTienda, Mejoras = MusicaHabilidades). Clics de UI de 2017 (switch8, mouseclick1, switch1) sustituidos por `sfx_ui_toque/mapa/alterna.wav`. Sonidos nuevos con throttle donde puede repetirse (`Intervalos.Critico`, `Intervalos.PlagaNube`). Los SFX se generan con `Herramientas/audio/generar_sfx_mejoras.js` (no se pudieron escuchar en la sesión: ajustar volúmenes/volumen por oído).

- 2026-12-12 (audio y parpadeo, Tenshi): el menú usa el loop `MusicaMenuRelax.ogg` (16 compases, 76 BPM, Volumen 80) en lugar de `MenuAmbiente.mp3`; en derrota la caída del título suena con `sfx_derrota_letras.wav` (`Golpe.mp3` queda solo para victoria); la gracia de reanudar ya no se aplica con el reloj de partida recién iniciado (quitaba el parpadeo al empezar). Generador: `Herramientas/arte/generar_derrota_menu.js`.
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
- **Cono del Lanzallamas:** restaurada la textura original (6 cuadros `640 sin título_*.png`); se eliminó el arte `Llama_Cono_*` y su generador. Lo que Tenshi pedía era la **llamarada de Fuego Voraz Nv1**: `Hab_OndaFuego` usa ahora `Onda_Solar_0..5` (media luna con lenguas; tinte naranja quitado en `Habilidad_Lanzallamas` porque el arte trae color; máscara cuadrada intacta) y el fuego sobre enemigos quemados `Hab_QuemaFuego` usa `Quema_Llama_0..5` (llama vertical, provisional). Generador: `Herramientas/arte/generar_fuego_ondas.py`.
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

## Alfa — Bloque 4 (2026-12-13) — prueba en juego PENDIENTE
- **Ventana de nivel con vista previa**: `VistaPreviaNivel` (Menu Principal; anim = escenario: Bosque/Abismo/Test/Cueva/Proximamente) dentro del panel de `Menu_SelectorMapa` grupo 9. `Escenario.Mapa.Panel` Y 220, Alto 660, DescripcionY 315, VistaAncho 340, VistaAlto 191, VistaY 110. Imágenes `assets/vistas/Vista_Bosque.png`, `Vista_Cueva.png`. Por verificar en juego: solape de la descripción/coste con los botones (PosY 760) y la imagen de "Proximamente" estirada.
- **Sonidos nuevos** (`Herramientas/audio/generar_sfx_disparos.py`, WAV en `assets/sfx/`): `sfx_disparo_salva/dispersion/perseguidor` (uno por patrón, en `Jugador_Disparos` subeventos de la salva por `Salva.Patron`; el disparo recto mantiene `sfx_disparo.ogg`), `sfx_quemadura_tick` y `sfx_veneno_tick` (subeventos de los ForEach de DoT en `Combate_Dano`, por `Estados.Clave`), `sfx_hojas_giro` (evento final de `Habilidad_HojasHades`, mientras exista HojaHades). Límites: `ConfigGame.AudioCamara.Sonido.Intervalos.QuemaTick 0.35 / VenenoTick 0.6 / HojasGiro 1.6`; marcas `Temporal.Sonido.UltimoQuemaTick/UltimoVenenoTick/UltimoHojasGiro`. DetonadorAbisal ya tenía sonidos (lanzar/armar/detona): sin cambios. Volúmenes a ajustar de oído.

### Alfa — Bloque 4b, ajuste de SFX (2026-12-13) — prueba pendiente
SFX de disparo/DoT/hojas regenerados más suaves (senos redondeados, sin ruido agudo; generador `Herramientas/audio/generar_sfx_disparos.py`) y volúmenes bajados (disparo base 0.25, patrones 0.5–0.6, hoja_desprende 0.4, giro 0.5, ticks 0.5; `Intervalos.HojasGiro` 2.0). Esfera Ígnea: quitado el sonido de alta; nuevo `sfx_esfera_golpe.wav` solo al golpear (`Habilidad_EsferasIgneas` grupo 6, esfera y proyectil Nv3 con `Golpe.Impacto>0`; throttle `Intervalos.EsferaGolpe` 0.12, `Temporal.Sonido.UltimoEsferaGolpe`).

## Pulido de calidad (2026-12-15) — prueba en GDevelop/Android PENDIENTE
Validación estática hecha (JSON, Links, sonidos, imágenes, variables nuevas, paridad es/en/pt). Nada probado en el juego.
- **Salva Prismática (causa confirmada en el archivo):** los 3 sonidos de patrón eran hermanos del evento "salva lista" (`Jugador_Disparos` 3.2.2) y sonaban cada fotograma desde que se elegía la mejora. Ahora son subeventos del disparo (3.2.2.2.4–7). Impacto propio cristalino `sfx_impacto_cristal.wav` (`Herramientas/audio/generar_sfx_cristal.py`) para `Patron.Tipo = "Multiple"`, con el mismo límite que el impacto base.
- **Música Android (bug potencial, falta APK):** `Sistema_Musica` JS: la pista del menú que el motor deja huérfana al cambiar de escena se para (`P.ref`); a volumen 0 no se reproduce (antes quedaba "sonando" muda y no volvía) y al subir el volumen arranca la del contexto. Probado con un simulacro en Node, no en el dispositivo.
- **Menú Sonidos:** etiquetas "Música/Efectos" (`TextoAudio`, claves `UI_Musica`/`UI_SFX`) y sliders 2× (menú) / 1,8× (pausa) centrados. Ver en juego: grosor del pulgar del slider al escalar.
- **Título:** `TituloJuego` centrado arriba (Y 215, escala 3,4, flotación suave) solo en Inicio/Principal, con fundido (`ConfigGame.UI.Titulo`).
- **Barra de recorrido:** `BarraProgresoLlena` (anim Llena) crece con el progreso suavizado (`Temporal.UI.HUD.RecorridoVisual`); el icono del jugador usa el mismo valor.
- **Cañón de la Nave:** al destruirse queda `VFX_DestruccionCanonGrandeNave` colgando de `Canon3` con balanceo, más explosión. El slot ya quedaba desactivado (no vuelve a disparar). Si el tope `MaxActivos` de VFX está lleno en ese instante, no aparece el resto.
- **Habilidades:** el icono sale de `Datos.HabilidadesDB[...].Icono` (antes forzaba Lanzallamas/EsferaFuego por estado y una anim "Bloqueada" inexistente). Tinte por estado (`ConfigGame.UI.OrbesHabilidad`), escala 1,8 (`Datos.UI.Indicadores.EscalaHabilidad`), nombre dentro del orbe (`TextoOrbeHabilidad`). Orbes bajados a los estantes (Y 232/398).
- **Cartas (causa confirmada en el archivo):** los ajustes del layout no se veían porque `Interfaz_Ventanas` 3.8.1 colocaba los textos con los `OffX/OffY` por defecto del objeto. Ahora se capturan del layout. Arte nuevo provisional: `Reacción en cadena .png` (antes apuntaba a Descargas) e `Instinto letal.png` (antes repetía Dispersión Nuclear), generador `Herramientas/generar_cartas_faltantes.py`.
- **Hadas y enemigo dorado:** nuevos (`Combate_Hadas`, `Combate_Dorado`; ver Arquitectura). Arte del hada provisional.
- **Detectado, sin tocar:** recursos con ruta a Descargas sin usar (`Exploción nuclear.png`, `Lansa espinas.png` y el antiguo de Reacción en cadena); Victoria suena `sfx_victoria.ogg` y `winner.mp3` a la vez; `sfx_hoja_desprende` sin límite dentro de un ForEach.

### Pulido, ronda 2 (2026-12-15) — prueba en GDevelop/Android PENDIENTE
Base: el `Astraflare.json` guardado por Tenshi en GDevelop (sprite nuevo de Tronco, ajustes de cartas). Validación estática OK.
- **Cartas:** el nivel sale del título a un texto propio `CartaNivel` (KiwiSoda 14 con contorno, abajo del panel del icono, Y = carta −160). `CartaNombre` queda solo con el nombre (15). Ver en juego: que el nivel no tape el dibujo del icono.
- **Enemigo dorado:** independiente (`EnemigoDorado`, arte provisional `Herramientas/arte/generar_dorado.py`). Cada golpe (máx. uno cada 0,35 s) suelta 4–6 monedas en explosión, tope 36; se va a los 8 s. Brillos en bucle (`sfx_dorado_brillo.wav`). **Valores de PRUEBA:** Probabilidad 1, intervalo 8–12 s, MaxPorPartida 5. Para juego: 0,15, 45–80 s, 2. Causa de "no suelta monedas" en la versión anterior: **no demostrada** (se sustituyó la detección por un contador en `Combate_Dano`).
- **Hadas:** movidas a `Recompensas_Colectables`; campanitas en bucle mientras haya una (`sfx_hada_campanitas.wav`, cada 1,3 s).
- **Raíz Dragón:** `Tronco` renombrado a `RaizDragon` en todo el proyecto; la cabeza apunta a la diagonal del movimiento.
- **Eventos externos:** `Combate_Hadas` y `Combate_Dorado` eliminados (su lógica vive en Colectables/Enemigos).
- **Recursos:** quitados 19 recursos sin uso (3 con ruta a Descargas) y sus 16 archivos.
- **Música del Bosque v4** (`Herramientas/generar_musica_4.py`): swing de bosque mágico (clarinete, celesta, arpa, escobillas, puente con trompeta con sordina), 150 BPM, bucle de 51 s, mismo volumen que la v3.

### Pulido, ronda 3 (2026-12-16) — prueba en GDevelop/Android PENDIENTE
Base: el `Astraflare.json` guardado por Tenshi (quitó `TextoOrbeHabilidad`, sin referencias restantes; importó los sprites de `assets/Flor explosiva/`). Validación estática OK (rutas de variables, grupos, recursos, textos).
- **Dorado, rareza de juego:** Probabilidad 0,05 por chequeo, cada 45–75 s, máx. 1 por partida (≈1 de cada 3 partidas de 10 min). Datos movidos a `Enemigos.DB.EnemigoDorado.Dorado`.
- **Dorado, sonido:** los brillos podían seguir ~1,5 s tras irse (sonaban mientras huía fuera de pantalla hasta borrarse en Y<−400). Causa leída en el archivo, **no reproducida**. Ahora suenan en su canal (`CanalBrillo` 7) solo en estado "Dorado" y el canal se corta al empezar a huir.
- **Hada:** datos en `Colectables.DB.Hada`; luz dorada por el sistema de luces (perfil `Luces.Colectables.Hada`, en `Grp_ConLuz`/`Grp_PerfilLuzColectable`); la luz se borra con el hada.
- **Proyectiles enemigos:** todos los perfiles de luz activos con color de peligro rosa (255;70;170; la EsferaEnergia conserva su violeta); perfiles nuevos PolvoLuminoso, EsferaCanonGrande, Petalo. `MaxLucesActivas` 40 → 60. Riesgo: rendimiento en móvil con muchas balas; con el tope lleno, las balas nuevas salen sin luz.
- **Raíz Dragón, marca:** el grosor de la marca usaba el alto del sprite (622 px × 1,4 ≈ 870 px). Ahora `AltoMult` multiplica el ANCHO del emisor (`Combate_Marcas` 1.3.4) y `AltoMult` = 0,7 (≈134 px). Solo la Raíz usa `AltoMult` desde enemigos.
- **Flor explosiva:** animaciones Idle, Aviso, Ataque, IdleSinPetalos, Dead (orden corregido: antes iba al revés) y DeadSinPetalos. Al atacar explota en 16 pétalos (8 direcciones × 2, velocidad alterna con `VariacionVelocidad` 0,3) que frenan (`Aceleracion` −480) y se apagan a los 2 s; luego se retira sin pétalos. Pétalo provisional `assets/vfx/Petalo_*.png` (`Herramientas/arte/generar_petalo.py`). Muerte genérica: `"Dead" + Comportamientos.Animaciones.SufijoMuerte`.
- **Vida por tier (Bosque y Abismo):** multiplicadores de los tiers 1–6 subidos ×1,25/1,3/1,25/1,2/1,15/1,1 (tier 0 y 7+ igual). Bosque: 1 · 1,62 · 2,21 · 2,88 · 3,48 · 2,76 · 3,3 · 4,2… El daño real del jugador por tier **no está medido**: ajustar tras probar.
- **Hexápteros laterales:** patrones `FilaLateral`, `EscaleraLateral`, `DobleFilaLateral` (`Lateral` = 1): entran por un lado al azar a una Y aleatoria, cruzan en diagonal dejando huecos y se borran al salir por el otro lado. En las pools de Bosque/Abismo (tiers 1–11, peso 1) y Test (0–2).

### Pulido, ronda 4 (2026-12-16) — prueba en GDevelop/Android PENDIENTE
Base: el `Astraflare.json` guardado por Tenshi (solo normalizó estructuras de la ronda 3).
- **Pétalos de la Flor:** `Proyectiles.DB.Petalo` con Aceleracion 0 y VidaUtil 0: cruzan la pantalla y los borra el límite común de proyectiles (X −100/820, Y −200/1400).
- **Patrones mixtos:** `Lateral` pasa a cada miembro (0 arriba, 1 lado del patrón, −1 lado contrario). Nuevos `CruzHexapteros`, `EmboscadaHexapteros`, `TenazaHexapteros` (arriba + laterales a la vez, huecos de 200–360 px) en todos los tiers de Bosque/Abismo y en Test; `FilaLateral` desde el tier 0. `Combate_SpawnPatron` calcula la posición sin ramas (`MiembroLado`).
- **Cazador adaptativo:** perfora desde el nivel 1 (Perforación 1/1/2, Cantidad 2/2/3, MultDaño 1/1,1/1,2, división 0/0,4/0,5, intervalo 1 s). Bug de diseño corregido: el texto decía 120–190 % y la DB tenía 0,8–1,1.
- **Perforación infernal:** +1 enemigo por nivel (Valor 1/2/3; PotenciaMaxCargas 1/2/3).
- **Hojas de Hades:** ya no destruyen balas; solo Hoja de Tártaro (`Niveles[].Bloquea` = 0,0,0,1; condición en `Habilidad_HojasHades` 6.4). Textos es/en/pt.
- **Ojo del Bosque:** objeto `Polilla_Espiral` renombrado `OjoDelBosque` (TipoIA "Polilla" y `Temporal.Combate.Polilla.*` sin cambiar). Proyectil nuevo `Semilla` (animación de `ProyectilesEnemigos`, `assets/vfx/Semilla_*.png` por `Herramientas/arte/generar_semilla.py`) con luz amarilla parpadeante (`Luces...Semilla`). `PolvoLuminoso` queda sin uso (no borrado).
- **Orbes de Habilidades:** efecto Glow `EstadoBrillo` en `IconoHabilidad` (solo equipada) y escala por estado `ConfigGame.UI.OrbesHabilidad.*.Escala` (1,15/1/0,9) vía `Estados.EscalaEstado`; bloqueada más oscura (60;60;78).
- **Vista previa Bosque:** `assets/vistas/Vista_Bosque.png` recompuesta con capas del fondo y sprites (`Herramientas/arte/generar_vista_bosque.py`). Abismo y Test siguen usando esta imagen.
- **Bug potencial corregido:** `Combate_Enemigos` 1.2.9.2 restaba `Peligros.Activos` al borrar cualquier enemigo fuera de pantalla; ahora solo si `Peligro.Activo` = 1.
- **Pendiente detectado (sin tocar):** Victoria reproduce 2 sonidos a la vez; `sfx_hoja_desprende` sin límite de intervalo.

### Pulido, ronda 5 (2026-12-16) — prueba en GDevelop/Android PENDIENTE
Base: el `Astraflare.json` guardado por Tenshi (Hada Cadencia 0,8 / Duración 5; RaizDragon VidaBase 400).
- **Victoria:** sonaban `sfx_victoria.ogg` y `winner.mp3` a la vez; queda solo `winner.mp3` (recurso original) + el golpe al aterrizar el título. `sfx_victoria.ogg` borrado.
- **Hoja que se desprende:** ya salía como máximo 1 cada `DesprendeIntervalo` (4 s); se añade además el tope común `Sonido.Intervalos.HojaDesprende` (0,5 s). Lo anotado en la ronda 4 ("sin límite") era inexacto.
- **PolvoLuminoso borrado:** entrada de `Proyectiles.DB`, perfil de luz, animación `Polvo` de `ProyectilesEnemigos` y 2 PNG.
- **Fondo oscuro de fin de partida:** objeto `OverlayFin` (Drawer, capa UI) creado en la fase 1 de `Interfaz_DerrotaVictoria` grupo 4; datos en `Datos.UI.FinPresentacion.Fondo` (Color, Opacidad 190, Fade 0,5 s, ZOrder 0).
- **Raíz Dragón en X:** patrón `RaizEnX` (2 raíces, `Lateral` 1 y −1, `VelocidadX` 1, fuera de pantalla). La IA de la Raíz toma el lado de `VelocidadX` (±1) y la altura de creación cuando viene de patrón; la segunda espera a que la primera salga (`Peligros.Activos`) y cruza en sentido contrario. En todos los tiers con Raíz (3–11) y en Test; `LimitePantalla` de la Raíz = 2 (el patrón necesita 2).
- **Ojo del Bosque Espiral:** objeto `OjoDelBosqueEspiral` (sprites con tono girado, `Herramientas/arte/generar_ojo_espiral.py`), DB propia y grupo `Grp_OjoDelBosque` que ahora usa la IA. Nuevo estado "Espiral" por datos: `Stats.Disparo.EspiralDisparos/Brazos/Giro/Intervalo` (16 ráfagas de 2 semillas opuestas, giro 14°/0,09 s). El Ojo normal tiene `EspiralDisparos` 0 (abanico como antes).
- **Sonidos de equipar:** `sfx_equipar.wav` (arpegio) y `sfx_ya_equipada.wav` (doble nota suave) en `Menu_SelectorHabilidades` 1.5.2.2 (`Herramientas/audio/generar_sfx_equipar.py`).
- **Música al salir de la app:** GDevelop ya pausa los sonidos con los eventos pause/resume de Cordova (verificado en el código de GDJS); se añade `Howler.mute(document.hidden)` en el listener de `visibilitychange` (`Sistema_ReferenciasJs`) como respaldo (navegador/PWA). Prueba en Android pendiente.
- **Parallax:** factores Cielo 0,02 / Árbol 0,1 / Nubes 0,2 / Laterales 0,32 (antes la capa cercana iba más lenta que la lejana) y velocidad de fondo suavizada (`Temporal.Ambiente.VelFondo`, `Ambiente.Scroll.Suavizado` 1,2): sin saltos al entrar/salir un jefe o cambiar de tier.
- **Límites del jugador:** la fórmula restaba `Width()/Height()` aunque el origen está en el centro (asimétrico: 60 px a la izquierda y 82 px de hueco a la derecha). Ahora se limita el centro: X 36–684, Y 72–1222 (solo asoman las alas).
- **VFX_RastroFuego:** sin instancia en el editor; se crea al iniciar la escena (`Jugador_Control` grupo 3).
- **Tiers:** enemigos y patrones de Bosque y Abismo rehechos de fácil a difícil (enemigos nuevos de uno en uno; patrones arriba → laterales → mixtos → Raíz en X). Parámetros numéricos de los tiers (vida, densidad, picos antes de los jefes) sin cambios.
- **Luces:** opción "Luces" en General (Menú y pausa): Bajas 0 / Medias 45 / Altas 90 / Ultra 150 luces limitables (`Datos.Graficos.Luces.Calidades`, `Perfil.Opciones.Luces`, por defecto Altas; antes el tope fijo era 60). Las luces esenciales (jugador, colectables) se mantienen siempre. Se guarda y se carga con clamp.
- **Textos de cartas:** el texto con ajuste de línea se centra en su ancho sin escalar (código de GDJS), así que al escalar la carta se desplazaba. `OffX` ahora es el centro del texto y la X se recalcula restando `Width()/2`.
- **Organización:** 305 imágenes/sonidos sueltos de la raíz movidos a `assets/sprites/<Objeto>/`, `assets/sprites/{Fondos,VFX,_UI_Otros}`, `assets/sfx` y `assets/fuentes`; 11 PNG de la Flor duplicados en la raíz borrados (los recursos apuntan a `assets/Flor explosiva/`).
- **Traducciones:** 229 claves en es/en/pt, mismos números en los tres idiomas. Iguales al español solo palabras que coinciden en portugués y los nombres de prueba "Test …" de Cueva/Abismo/Test.

### Pulido, ronda 6 — cierre de pendientes (2026-12-17) — prueba en GDevelop/Android PENDIENTE
Base: guardado de Tenshi (proyectiles del jugador, paquete Android, posición del icono en Habilidades). Todo validado solo de forma estática (JSON, referencias, rutas `ConfigGame`/`Temporal` sin nuevas rotas, textos 229/229/229, 0 recursos sin uso).
- **Raíz Dragón:** `DB.RaizDragon.Stats.ComportamientoEspecial.DistanciaSpawn` = 590 (antes 480 fijo en el evento `Combate_Enemigos` 3.2.6.1.2). Con el sprite inclinado ~56° el borde de la cabeza queda a ~200 px del origen, por lo que ahora nace entero fuera de pantalla (X = −230 / 950).
- **Ojo del Bosque:** `Proyectiles.DB.Semilla.Escala` 1 → 1,25 (afecta también a la variante espiral y a su colisión).
- **Idioma por defecto:** `Idioma.Actual` y `Perfil.Idioma` = `en`. Un guardado existente con `es`/`pt` se respeta (Sistema_Guardado solo aplica `Guardado.Carga.Idioma` si existe en `Textos`).
- **Detonador Abisal:** luz de fuego en `MinaAbisal` (`Grp_ConLuz`, perfil `Luces.Habilidades.MinaAbisal`: 255/110/30, radio 130, parpadeo, Limitable 1) reutilizando `VFX_LuzUniversal`; se borra al detonar (`Habilidad_DetonadorAbisal` 4.4).
- **Luces (investigación + corrección):** el tope `MaxLuces` solo frenaba las entidades con `Luz.Limitable = 1` (balas enemigas); proyectiles del jugador, monedas y orbes (decenas de luces) y el jugador no contaban, y al cambiar la opción no se quitaban las luces ya creadas. Ahora: `MaxLuces` = 0 apaga todas (también jugador y jefes); `Limitable` 0 = siempre (si Max>0), 1 = amenaza (tope Max), 2 = decorativa (tope Max × `Luces.CosmeticoFraccion` 0,6; monedas, orbes, energía y disparos del jugador); al cambiar la opción se borran todas las luces y se reponen con el nuevo tope (`Temporal.Combate.Luces.Aplicada`). `Datos.Graficos.Luces.Calidades[i].Brillos` (0/0/1/1) controla el efecto Glow `ElitesBrillo` de los élites nuevos. Sin reproducir en juego el efecto de rendimiento.
- **Menú de pausa:** `PausaFondo` (layout externo Pausa) 128,400 480×600 → 90,380 540×660; `MenuData.General` (Game) BaseY 540, Separacion 120 (4 botones con Luces: el último quedaba en el borde inferior).
- **Cartas:** `CartaNombre` en mayúsculas (`ToUpperCase`, verificado en el código de GDevelop) con contorno oscuro; `CartaDescripcion` color 242;236;222. **No se movieron posiciones**: en el mock el nombre cae cerca del borde inferior del banner; hay que verlo en el juego.
- **Botón de habilidad:** la carga se dibuja como sector (Begin fill path + Path arc + End fill path) desde el centro, sentido horario; antes `Arc` sin cerrar rellenaba un segmento. Sin reproducir.
- **Barra de vida:** `SaludJugador` 96×20 → 128×22, centrada sobre el jugador (estaba desplazada 120 px a la izquierda) a Y −100 y acotada a la pantalla. La lógica de vida no cambia.
- **Regeneración:** `Stats.Regen` = permanente + run + `Efectos.RegenHada.Valor` (una sola fórmula; `CuracionMult` se aplica una vez en Curacion Centralizada). Ninguna mejora de run usaba `RegeneracionBonus` hasta ahora; cualquier mejora futura con `Stat` = `RegeneracionBonus` ya se suma.
- **Hadas modulares:** `Colectables.DB.Hada.Variantes[Id]` {Peso, Efecto, Valor, Duracion, Anim, LuzPerfil}; el spawn elige por peso (frecuencia, intervalo y `Max` sin cambios, por lo que cada variante sale ~la mitad). `Cadencia` (0,8 / 5 s, antes `Hada.Cadencia/Duracion`, eliminados tras comprobar que solo los usaban 2 acciones) y `Regeneracion` (+30 HP/s durante 5 s = 150 HP, `Efectos.RegenHada`, sprites `Hada_Regen_*` con `Herramientas/arte/generar_hada_regen.py`, luz verde `Luces.Colectables.HadaRegen`).
- **Nave:** `DanoProyectil` 200 → 220 (+10 %).
- **Cañón grande (`EsferaCanonGrande`):** ya tenía luz (radio 90) pero era Limitable 1 y se perdía con muchos proyectiles; ahora Limitable 0, radio 130, parpadeo.
- **Brote Guardián:** vida +20 % en Bosque (13800), Abismo (20700) y Test (6000); `VelocidadBase` 200 → 230 y `VelocidadMovimiento` 300 → 345 en AbanicoEspinas, CanonRoca e Invocar (+15 %).
- **Hexápteros del Brote:** `Invocar.Patron` = `TrioLateral` (nuevo, 3 miembros `Lateral` 1 como `FilaLateral`); `TrioHexapteros` queda para los tiers.
- **Pendiente / sin hacer:** "Iconos: mostrar el nombre" (ambiguo; ver la pregunta entregada), alineación fina de las cartas (necesita captura del juego).

### Brote Guardián — invocación multi-patrón (2026-12-17) — prueba en GDevelop PENDIENTE
- `Invocar.Patron` → `Invocar.Pool` (nombre de lista en `ConfigGame.Generador.Patrones.Pools`). `Combate_Bosses` 1.2.5.5.12 elige un patrón aleatorio del pool en cada oleada. Pool `BroteCentral`: Cuna, MuroConHueco, ColumnaCentral, LineaCentral, DiagonalCentral (las tres últimas, nuevas, copias con XMin/XMax 320–400).
- `Invocar`: Oleadas 3, MaxVivos 10, Cadencia 1.0, Duracion 8. `TrioLateral` queda en la DB sin uso.
- Cañones del Brote (`Piezas.BroteGuardian.Lista[0|1].Vida`): 1200 → 1680 (+40 %, menor que la vida mínima del jefe, 6000 en Test).
- Verificado en archivo (no reproducido): con `Regen` → `Curacion.Pendiente` × `CuracionMult` (Jugador_HabilidadesMejoras 6.5.9), el +20 % de Instinto de Supervivencia SÍ multiplica también la regeneración permanente.
- (2026-12-17) Invocar acortado para que el Brote no se quede parado invocando: Cadencia 0.3, Duracion 3, MaxVivos 14 (las 3 oleadas salen seguidas tras el aviso de 0.8 s y vuelve a Descanso; el resto de ataques continúa). Prueba pendiente.
- (2026-12-17) Invocar del Brote, 2ª pasada: pool `BroteCentral` ampliado con laterales (TrioLateral, FilaLateral, EscaleraLateral, DobleFilaLateral); `Invocar.VelocidadMult` 1.6 (nueva var `Temporal.Generador.Patron.MultVel`, 1 por defecto, la usa `Combate_SpawnPatron` en Velocidad y VelocidadX); Aviso 0.5, Cadencia 0.15, Recuperacion −0.6 (la Pausa de Descanso de 1.2 s arranca ya con 0.6 s transcurridos). Prueba pendiente.

### Selector de escenarios: universos y constelaciones (2026-12-18) — prueba en GDevelop/Android PENDIENTE
- Universo = entrada de `Datos.Paginas.DB` (ya existía como "página"): `Disponible`, `Portada`, `Fondo`, `Mapa.{Ancho,Alto}`, `Visual.{Estrellas,Brillantes}`, `Decoracion[]` {Anim, X, Y, Escala, Opacidad, Z, Parpadeo, Velocidad}. Orden del carrusel: `Datos.Paginas.Orden`. Config común: `Datos.Paginas.Config`. Los niveles siguen en `Datos.Escenarios.DB[X]` (`Pagina` = universo, `Mapa.X/Y` = posición). Se quitó `Paginas.DB.Mundo1.Niveles` (duplicaba `Pagina`).
- Nuevo estado de menú `Universos` (MenuData.Universos). Comenzar → `Universos` si `Perfil.Universos.EnMapa` = 0, si no directo al mapa (`Jugar`). Volver del mapa → `Universos` (EnMapa = 0). `Perfil.Universos.Actual` se guarda (ToJSON(Perfil)); se valida al entrar.
- Menu_SelectorMapa: grupos nuevos "1.5) Universos: navegacion" y "1.6) Universos: selector horizontal"; mapa con cámara X/Y (`Camara.ActualX/MinX/MaxX`), `Escenario.Mapa.Ancho/Alto` = dimensiones del universo activo; decoración `DecoUniverso`; flecha `FlechaNivel` al nivel desbloqueado jugable más alto; línea de desbloqueo animada en `MapaRutasAnim`.
- Fondo antiguo del mapa (`FondoMapa` + "Fondo del selector de mapas .png") eliminado del proyecto; `FondoPagina` usa `Fondo_Mundo1/2.png` (placeholders de `Herramientas/arte/generar_universos.py`).
- Pendiente de prueba: gesto/encaje del carrusel, arrastre 2D y toque sin selección accidental, flecha, línea de desbloqueo tras completar un nivel, persistencia al cerrar/abrir, partidas antiguas (sin `Perfil.Universos` → Mundo1).

### Ajustes del selector, música astral y revisión (2026-12-18) — prueba en GDevelop/Android PENDIENTE
- Constelaciones centradas: niveles de Mundo1 desplazados a Y 1085–1915 (centro del mapa de 3000); la cámara arranca en el nivel de la flecha (`Flecha.Centrado`, una vez por entrada; si hay animación de desbloqueo se mantiene su arranque).
- Nombre del universo: opacidad 255 en el central → 0 a media separación (`TextoUniverso`). «PRÓXIMAMENTE» sigue sobre la tarjeta bloqueada.
- Música: `MusicaAstral.ogg` (generador `Herramientas/audio/generar_musica_astral.py`, 58 s, loop) → contexto `MenuAstral`; `Datos.Musica.Estados`: Universos/Jugar/Confirmar → `MenuAstral` (misma pista = sin corte entre universos, mapa y confirmación). Sin escuchar en juego: ajustar `Volumen` (60) si hace falta.
- REVISIÓN (hecha sobre mis cambios, ver diff 19aae5d..HEAD). **Bug confirmado en el archivo, corregido**: `Combate_SpawnPatron` 1.4.3.5/1.4.3.6 (mi cambio del Brote, `MultVel`) había escrito la expresión en el parámetro del operador → la velocidad de TODOS los patrones (también del generador normal) quedaba mal; corregido (operador "=", valor × `MultVel`). Pendiente de reproducir en juego. **Defecto corregido**: `Perfil.Universos` no se restauraba (el merge del guardado solo copia campos conocidos) → añadido en `Sistema_Guardado` 1.3.21. **Defecto corregido**: tocar una tarjeta lateral la centraba y entraba/daba error en el mismo toque (orden de subeventos).
- Revisión, sin cambiar (limitaciones): la flecha usa «Mapa.Y menor entre los desbloqueados jugables» (válido mientras la constelación avance hacia arriba); ~95 `DecoUniverso` con parpadeo = una acción por fotograma, vigilar en gama baja (`Visual.Estrellas`, `MaxEstrellas`); el texto «PRÓXIMAMENTE» no se atenúa con la tarjeta lateral; `Fondo_Mundo1` 720 px estirado ×2 en horizontal (placeholder).
- Herramienta nueva de validación (manual): comprobar que en `Set*Variable` el parámetro de operador sea `= + - * /` (no lo detectaba `val.py`).
- Análisis (sin cambios): patrones por mapa. Hoy: `ConfigGame.Generador.Patrones.DB` plano (19) + `Datos.Escenarios.DB[X].Patrones` (lista por mapa con Peso/Tier) + `Patrones.Pools` (jefes). Los 15 patrones usados se comparten entre 2-3 mapas (p. ej. TrioHexapteros en Bosque/Abismo/Test) → `Patrones.Bosque.<Patron>` obligaría a duplicar. Alternativa recomendada: agrupar por familia (`DB.Verticales`, `DB.Laterales`, `DB.Mixtos`, `DB.Escolta`) y dejar la asignación por mapa en `Escenarios.DB[X].Patrones` (ya existe). Coste: ~14 lecturas `DB[PatronElegido]` (Combate_Generador 5, Combate_SpawnPatron 3, Combate_Bosses 6) → `DB[Familia][PatronElegido]` con `Temporal.Generador.Patron.Familia` (campo `Familia` en la lista por mapa y en `Pools`). Riesgo bajo, mecánico; no aplicado.

### Patrones por familias y revisión de organización (2026-12-18) — prueba en GDevelop PENDIENTE
- `ConfigGame.Generador.Patrones.DB.<Familia>.<Patron>`: Verticales (10), Laterales (4), Mixtos (3), Especiales (EscoltaAbrojo, RaizEnX). Las listas por nivel (`Datos.Escenarios.DB[X].Patrones`) y los `Pools` de jefes siguen nombrando solo el patrón.
- `Combate_Generador` (inicio de escena) indexa `Temporal.Generador.Patron.Familias[Patron] = Familia`; al fijar `PatronElegido` (Generador y Bosses) se fija `Temporal.Generador.Patron.Familia`. Lecturas → `DB[Familia][PatronElegido]` (13 en eventos + JsCode de límites, ruta `GenPatronFamilia` en Sistema_ReferenciasJs).
- Regla: nombre de patrón único entre familias (lo comprueba el validador). Patrón nuevo = entrada en su familia + nombre en la lista del nivel. Familia nueva = estructura nueva, sin eventos.
- Selector de universos: literales 360/640 → `Escenario.Mapa.VistaAncho/VistaAlto / 2`.
- Revisión de organización (sin cambios, propuestas): ver informe del hilo 2026-12-18 — (1) ataques propios de Nave/Brote en `Combate_Bosses` (≈470 eventos, 333 refs a Nave, 140 a Brote) → migrar a primitivas por datos; (2) carga de `PatronesDB.*` duplicada en Generador y Bosses → helper común; (3) dos raíces de configuración (`ConfigGame` de escena y `Datos` global) con `UI` en ambas; (4) literales de pantalla sueltos en Combate_Enemigos/Bosses/Disparos.

### Helper de patrones, CanonRoca a primitiva y limpieza (2026-12-18) — prueba en GDevelop PENDIENTE
- Nuevo externo `Combate_PatronPreparar` (helper vía Link): entrada `Temporal.Generador.Patron.PatronElegido`; salida `Familia` y `PatronesDB.{Tamano,XMin,XMax,AnchoLibre,Velocidad}`. Sustituye las 6 acciones duplicadas de `Combate_Generador` (4.2.6.2) y `Combate_Bosses` (1.2.5.5.12); ambos hacen `Link` a él y luego a `Combate_SpawnPatron`.
- Esquema completo en los 19 patrones: se añadieron 33 campos que faltaban (`YMin`, `YMax`, `VelocidadX` = 0) en Verticales/Especiales; antes dependían de que un hijo inexistente leyera 0.
- Revisión estática de spawn: ningún patrón repite (Lateral, OffsetX, OffsetY) entre miembros (el aislamiento con `PickNearest` no confunde instancias); `Velocidad` > 0 en todos salvo `RaizEnX` (0 a propósito, usa el signo de `VelocidadX`). Sin defectos.
- Brote: `CanonRoca` pasa a la primitiva `Disparo` (`Rafagas` 3, `Primitiva` 'Disparo'; `DuracionMovimiento` eliminado); grupo propio `E5. CanonRoca` borrado de `Combate_Bosses`. CAMBIO DE COMPORTAMIENTO: el jefe se mueve mientras dispara, sin pre-movimiento de 1,5 s; el ataque dura ≈2,4 s en vez de ≈4,7 s. `BarridoBrazos` queda como único ataque propio (lógica de postura de brazos sin equivalente en primitivas) y sigue leyendo `Ataques.CanonRoca.TipoProyectil`.
- Limpieza (sin referencias en eventos/JS/otras variables): `ConfigGame.AudioCamara.Ambiente.MaxParticulasGlobal`, `ConfigGame.UI.OrbesHabilidad.TextoAnchoMax` y `.TextoOffsetY`. Falsos positivos del detector (acceso dinámico, se conservan): `Temporal.Jugador.Mejoras.NivelPorMejora.*`, `Mejoras.DB.*.HabilidadReq`, `Luces.CosmeticoFraccion`.
- Detectado sin tocar: `recursos sin fichero` en el validador: `Nave.png` y `Cañon .png` (referencias de recursos sin archivo en disco; pendiente de comprobar si los usa algún objeto).
- Siguiente paso propuesto: migrar los ataques de Nave a primitivas de uno en uno.

### Nave (Rafagas) y ambiente del bosque (2026-12-18) — prueba en GDevelop/Android PENDIENTE
- Primitiva `Rafagas` (`Combate_Bosses` 1.2.5.9) ampliada con datos opcionales: `Aviso` (espera tras alinearse antes del primer tiro; `TimerDisparo` arranca en -Aviso), `Cantidad`/`Cono` (abanico por tiro y slot; antes siempre 1 tiro recto, sin leer estos campos) y `DesvioPorRafaga` (grados entre rafagas, centrado en `Contador`). Sin los campos = comportamiento anterior (Cantidad mínima 1).
- Nave `Rafagas`: Aviso 0,6, Cantidad 2, Cono 10, DesvioPorRafaga 7 (antes 1 tiro recto por cañón). Pasa de 24 a 48 proyectiles por ataque, con la primera salva avisada y las tres rafagas abiertas en abanico (-7°/0°/+7°). Ajustable solo con datos. `Meteoros` (LluviaEnemigos) y los ataques propios de Nave (Abanico, Barrido, Circulos, Embestida) sin cambios.
- Blur de fondo: causa en el archivo = `BlurLejano` valía 0 en el perfil `Dia` (el efecto se desactiva por debajo de `Efectos.Blur.Umbral`); ahora Dia 2 / Crepusculo 2,5 / Corrupto 3 / JefeBrote 3. Solo afecta a `Fondo_Lejano` (cielo y árbol). Coste en móvil sin medir.
- Motor de emisores ambientales (`Efectos_Parallax` 1.7): `Datos.Escenarios.DB[X].Ambiente.Emisores[Nombre]` (Objeto vacío = inactivo) crea instancias de `Grp_AmbienteParticulas` con cadencia Intervalo / (densidad del perfil × `Carga.Factor` si Suprimible), topes `Max` y `ConfigGame.AudioCamara.Ambiente.Emisor.MaxTotal`; se mueven, desvanecen y borran por datos. Campos nuevos: `Z`, `Animacion`, `Borde`, `Alterna`, `Variacion`, `Orientar`, `Parpadeo`. Config nueva: `Ambiente.Area.{Ancho,Alto,Margen}` y `Ambiente.Emisor.*`.
- Bosque: `Luciernagas` activo (objeto `Amb_Luciernaga`, `DensLuciernagas`: Dia 0,4 / Crepusculo y Corrupto 1 / Jefe 0); `HexSombra` (silueta negra muy rápida, 1000 px/s, capa Fondo_Medio, cada ≈11 s) y `HexBorroso` (pequeño y borroso, 110 px/s, capa Fondo_Lejano, cada ≈7 s); `DensHexSombra`/`DensHexBorroso` en los 4 perfiles (en el jefe: sombra 0, borroso 0,5, para no tapar amenazas). Sprites generados por `Herramientas/arte/generar_sprites_ambiente.py` desde Hexaptero_Esmeralda.
- Limitaciones: emisores `Hojas` y `Rayos` siguen sin objeto (sin sprite). Cueva/Test no tienen `Emisores`. Spawn Y siempre aleatorio en pantalla (hojas que caen aparecerían a media altura). Nombre de objeto/animación y capas por datos: un typo no avisa.

### Ajustes: generador, flecha, zoom del mapa, ambiente y Brote (2026-12-18) — prueba en GDevelop/Android PENDIENTE
- Generador de patrones (revisión, bug POTENCIAL: no reproducido): la lógica y los datos son idénticos a bf87a4b (velocidades, listas, tiers); único cambio desde entonces = helper `Combate_PatronPreparar`. Causa probable de los huecos: un intento rechazado (límite por tipo, `MaxPatronesPantalla`, o sin X libre en `Combate_SpawnLibre`) consumía todo `TimerSpawnPatron` (2,7-4,2 s) y los miembros de un patrón vertical tardan ≈3-5 s en salir de la franja `FranjaSuperiorY` (160, a 85-95 px/s desde Y -100/-400), con `AnchoLibre` de hasta 520 sobre un ancho de 720, así que muchos intentos se rechazan. Cambio: grupo "2.2.4) Reintento" en `Combate_Generador` (4.2.6.2): si `Patron.Listo` = 0 el siguiente intento ocurre a los `ConfigGame.Generador.Patrones.Reintento` (0,6 s). La probabilidad (`ProbabilidadPatron`) sigue consumiendo el temporizador completo. 4.2.6.2 reorganizado en grupos: 2.2.1 elegir/preparar, 2.2.2 validar límites, 2.2.3 ubicar y crear, 2.2.4 reintento (mismo orden de ejecución).
- Flecha del mapa (`Menu_SelectorMapa` 1.10.4.1): quitada la condición `SoloAviso = 0`; ahora puede apuntar a «Próximamente» (Y menor que Bosque) cuando está desbloqueado. Antes los nodos SoloAviso quedaban excluidos y la flecha se quedaba en Bosque.
- Zoom con pellizco en el mapa de niveles: grupo "3b) Zoom con pellizco" en `Menu_SelectorMapa` (JS mínimo lee `getAllTouchIdentifiers`/`getTouchX/Y` → `Temporal.UI.Mapa.Zoom.{Toques,Dist}`; eventos escalan `Zoom.Actual`). Límites: `Escenario.Mapa.ZoomMin` 0,5 y `ZoomMax` 1,8, con mínimo efectivo = max(ZoomMin, Vista/Mapa) para no mostrar fuera del mapa. Límites de cámara recalculados cada fotograma con el zoom (1.8.x); `ZoomCamera` sobre la capa "Mapa". Mientras se pellizca se cancelan arrastre y toque de nodos. Zoom sobre el centro de la vista (no sigue el punto medio de los dedos). Al salir del mapa el zoom vuelve a 1 (Universos comparte la capa "Mapa"). Sin rueda de ratón (solo táctil).
- Ambiente: emisores con `Patrones` (lista de patrones verticales existentes) y `PatronEscala`: las manadas se colocan con los `Miembros` del patrón (OffsetY = a lo largo del vuelo, OffsetX = transversal). `HexSombra` (Pareja/Trío, escala 0,35), `HexBorroso` (6 patrones, escala 0,4; Tenshi lo dejó en `Fondo_Medio`) y nuevo `RaizSombra` (silueta de Raíz Dragón, ~1400 px/s, cada ≈28 s, `DensRaiz`, 0 en el jefe). Objeto `Amb_Raiz` (`Herramientas/arte/generar_sprites_ambiente.py`). Borrado direccional (solo si sale alejándose) para que los miembros nacidos fuera no se borren. `Emisor.MaxTotal` 30.
- Brote Guardián: `Datos.Escenarios.DB.Bosque.Bosses[Bosque_BroteGuardian].Vida` 13800 → 20000 (+45 %). Los cañones (1680 cada uno) no cambian.
- Pendiente de prueba en juego: huecos del generador tras el reintento; flecha tras completar Bosque; pellizco en Android; aspecto de manadas y raíz; dificultad del Brote con 20000.

### Fusión, hexápteros de fondo, Hojas de Hades y Onda de fuego (2026-12-19) — prueba en GDevelop/Android PENDIENTE
- Fusión `HojasTartaro`: `Mejoras.Fusiones.HojasTartaro.NivelCatalizador` 1 → 3 (Hojas de Hades 3 + Perforación Infernal 3 = ambas al máximo). Causa (verificada en el archivo): la condición de `PoolFusion` (Jugador_HabilidadesMejoras 4.5.20) compara con `NivelCatalizador`, que valía 1. Regla de datos: receta nueva = poner `NivelBase`/`NivelCatalizador` iguales al `MaxNivel` de cada mejora.
- Hexápteros de fondo: volaban de espaldas. `Hexaptero_Esmeralda` mira hacia abajo con ángulo 0 (su IA usa `atan2(VelBase, VelX) - 90`); los emisores `HexSombra`/`HexBorroso` ahora llevan `Angulo` 180 (ángulo final = rumbo − 90). `RaizSombra` ya lo tenía.
- Hojas de Hades (nivel con `Desprende` > 0): ahora se desprenden y persiguen también a jefes. Antes solo buscaban `Grp_Enemigos` (sin enemigos en el combate de jefe nunca se desprendían) y el jefe quedaba fuera de alcance (`DistBusqueda` 700). Nuevo `HojasHades.Config.DistBusquedaJefe` 1400. Orden de objetivo: enemigo, luego `PiezaBoss` golpeable, luego `Grp_Bosses` (`Habilidad_HojasHades` 2.2.7.x y 4.2.x). El daño por contacto a jefe/pieza ya existía.
- Onda de Fuego Voraz: antes `OndaAncho` 160 × `Extra.Escala` (el cono mide 508 px y ≈330 px en la punta) y no seguía al cono. Ahora ancho = `Hab_Lanzallamas.Width()` × `OndaPuntaRel` (0,65 = ancho relativo del cono en su punta, medido del sprite) y alto = ancho × `OndaAlto`/`OndaAncho` (proporción previa). Sigue al cono cuando este crece (Nv2-3), pero la onda no crece durante su vuelo. Datos en los 3 niveles de `FuegoVoraz.Niveles`.
- Pendiente de prueba en juego: que Hojas Tártaro solo aparezca con 3+3; rumbo de los hexápteros; hojas contra Nave/Brote; tamaño de la onda frente a la punta del cono.

### Mapa móvil, balance, textos largos y hadas por datos (2026-12-20) — prueba en GDevelop/Android pendiente
- Mapa (`Menu_SelectorMapa`): un toque sobre un nodo desbloqueado abre ya la ventana de confirmación (Aceptar/Cancelar); se eliminó el paso "seleccionar" (1.6.5.1.4) y la condición `Marcado` de 1.6.5.1.3, así que el nodo ya no crece al primer toque (`Marcado` solo lo usa el pop de desbloqueo). El arrastre (1.6.4) divide el desplazamiento por `Zoom.Actual` (antes con zoom el mapa iba más rápido que el dedo). Nuevo evento en 3b: al quedar un dedo tras un pellizco se re-ancla el arrastre con `Arrastrando = 1`, para que no salte ni cuente como toque. Límites: ya dependían del zoom (1.8.4).
- Límite conocido (no verificado): el arrastre sigue el cursor emulado por el toque; si se levanta el primer dedo del pellizco, el dedo restante no arrastra hasta volver a tocar. El zoom sigue centrado en la vista, no en el punto medio de los dedos.
- Balance: `PerforacionInfernal.Niveles[].PotenciaPorPerforacion` 0,25/0,30/0,35 → 0,20/0,25/0,30 (máx. +20/+50/+90 %). `InstintoLetal` (`CriticoBonus`) 5/10/15 % → 4/8/12 %. Textos es/en/pt actualizados.
- Textos largos de cartas: `ConfigGame.UI.SubidaNivel.AjusteTexto.<Objeto> = {Base, Min, Alto}` y un JS en `Jugador_HabilidadesMejoras` 5.2.4 que baja el tamaño de letra hasta que el texto cabe en `Alto` (CartaNombre/Nivel/Descripcion/Evolucion). Otro texto = una entrada de datos. Valores de `Alto` tomados de las instancias del layout externo "Ability/Skill"; pueden necesitar ajuste a ojo. Depende de que `getHeight()` refleje el cambio de tamaño en el mismo fotograma (no verificado en juego).
- Hadas: cada variante de `Colectables.DB.Hada.Variantes` lleva `Mod` (clave de `Jugador.StatsFinales.Mods`: Cadencia, Regen). Un único bucle en `Jugador_HabilidadesMejoras` 6.3 suma `Efectos[Efecto].Valor` al mod; desaparecen las líneas fijas de `CadenciaHada`/`RegenHada`. `Mods.Regen` nuevo (`Stats.Regen` lo lee). Hada nueva con mod existente = una entrada en `Variantes` + animación en `Hada` + perfil en `Luces.Colectables`. Mod nuevo = añadirlo a `StatsFinales.Mods` y leerlo en su cálculo.
- Pendiente de prueba: arrastre/pellizco en Android, toque único, cartas con textos largos, hada de regeneración (Regen se aplica ahora vía Mods).

### Zoom del mapa, derrota del Brote, luces y Hexáptero Zafiro (2026-12-22) — prueba en GDevelop/Android pendiente
- **Zoom del mapa (causa verificada en el archivo):** `ZoomCamera` estaba en `Menu_SelectorMapa` grupo 4, en el evento de "fragmentos insuficientes", así que el pellizco cambiaba `Zoom.Actual` sin aplicarse a la cámara, pero sí movía sus límites (por eso se veía fuera del fondo). Error introducido el 2026-12-18. Ahora se aplica cada fotograma en el grupo 5. El grupo 3b se rehízo: ancla en el punto medio de los dedos (`Zoom.AnclaX/AnclaY/MedX/MedY/ToquesPrev`), también desplaza con dos dedos y con el que quede.
- **Brote Guardián:** `Bosses.Muerte.Jefes.BroteGuardian.Post` {Pausa, DuracionSubida, Y, AnimRecompensa, TiempoRecompensa, DuracionSalida, YSalida}. Muerte > quieto en el último fotograma > sube al centro superior con la cámara > `Recompesas` > suelta la recompensa > se retira hacia arriba. Otro jefe: basta con añadirle `Post`.
- **Luces:** `MaxLuces` 0/45/90/150 → 40/80/140/220. Disparos del jugador `Limitable` 2 → 1 (tope completo, no el 60 % cosmético). Bug potencial cerrado: una luz sin dueño se quedaba en (0,0) ocupando tope; ahora se borra en el propio recorrido.
- **Hexaptero_Zafiro:** enemigo nuevo (objeto, DB, `Vuelo`, sprites generados con `Herramientas/arte/generar_hexaptero_zafiro.py`). No está en Bosque; solo en el escenario oculto `Test`, con los patrones `BandadaZafiro` y `BandadaZafiroLateral`.
- **Barrido estático de fallos:** animaciones, objetos y sonidos inexistentes, condiciones contradictorias, temporizadores sin iniciar y acciones duplicadas: sin hallazgos nuevos.
- **Validado sin jugar:** JSON, referencias, número de parámetros, paridad de textos; simulación aparte del vuelo (200 vuelos por formación: conserva la formación y siempre acaba saliendo). Guardado sin cambios.

### Derrota del Brote (2), giros del Zafiro y sistema de diálogos (2026-12-22) — prueba en GDevelop/Android pendiente
- **Brote sin piezas (verificado en los sprites):** los fotogramas 57-62 traían los dos cañones pintados. `Herramientas/arte/generar_brote_muerte_sin_piezas.py` crea `57..62_SinPiezas.png`; las animaciones Dead y Recompesas usan esos. Los originales siguen en la carpeta y en recursos.
- **Recompensa:** Recompesas pasa de 0,16 s a 1,05 s (brilla, se apaga, vuelve a brillar) con un impulso hacia abajo (`Post.Impulso`); suelta el premio brillando, espera `PausaSalida` 0,45 s y sale en `DuracionSalida` 0,55 s (antes 1,3) tomando impulso.
- **Giros del Zafiro (causa verificada en el archivo, no reproducida en juego):** el grupo "Hexaptero Zafiro IA Completa" había quedado dentro del bucle `Para cada Grp_Enemigos`, así que el rumbo se giraba una vez por enemigo vivo y fotograma (con 5 enemigos, 5 veces más rápido). Ahora está en el mismo grupo 2 pero fuera del bucle. **No volver a meterlo dentro.** Además: giro con aceleración y frenada (`Suavidad` 6, `VelGiro` 170 → 95), intervalos 1,3-2,3 → 2,6-4,2 s, giros de 30-120°, siempre hacia el lado del centro. Simulación aparte (120 vuelos por formación): conserva la formación y siempre sale.
- **Nota:** el grupo "Enemigo dorado" también está dentro del bucle. Con `MaxPorPartida` 1 no causa daño, pero solo se evalúa con algún enemigo vivo, y `Count(EnemigoDorado) = 0` no vería a otro dorado si se sube ese máximo. No se ha tocado.
- **Diálogos:** nuevo externo `Sistema_Dialogos` (ver Arquitectura, "Diálogos de personajes"). Los diálogos de ejemplo están solo en el escenario oculto `Test`; el resto de campos están vacíos.
- **Guardado:** campo nuevo opcional `Perfil.Progreso.Dialogos.<Id>` = 1; las partidas anteriores cargan igual. `VersionActual` no cambia.
- **Validado sin jugar:** JSON, referencias, número de parámetros, paridad de textos es/en/pt. Pendiente en juego: ritmo de la derrota, giros, y diálogos al inicio, antes y después de jefe y en el mapa.

### Diálogos: máquina de escribir, voces y aspecto (2026-12-22) — prueba en GDevelop/Android pendiente
- Escritura letra a letra con pausas en puntuación y voz por sílabas (15 WAV generados), configurable en `Datos.Dialogos`. Panel nuevo, placa del nombre sobre el retrato, entrada deslizante y rebote del icono al hablar.
- Validado sin jugar: JSON, firmas, paridad de textos y el bloque JS con un motor simulado (10 frases). No verificado: medida de texto en el motor real, latencia de audio en Android.
- Sugerencias sin aplicar: `UnaVez` = 1 en los diálogos de jefe definitivos (con 0 se repiten en cada intento) y botón "Saltar" para conversaciones largas.

### Bestiario, muerte de la Nave y menú de Habilidades (2026-12-22) — prueba en GDevelop/Android pendiente
- **Nave (causa verificada en los sprites):** los fotogramas PreDead y Dead llevan pintado el cañón intacto. `Herramientas/generar_nave_muerte_sin_canon.py` crea las 13 variantes con el cañón destruido; se eligen por `SufijoPiezaRota`.
- **Bestiario:** 10 entradas visibles y 4 ocultas (ver Arquitectura). Campo de guardado nuevo y opcional `Perfil.Progreso.Bestiario`; `VersionActual` no cambia. Empieza a contar desde esta versión.
- **Guardado al pausar:** entrar en Pausa pide guardado. Antes solo se guardaba al terminar, y salir desde la pausa y cerrar el juego habría perdido las bajas.
- **Habilidades:** `Tienda.png` editada con `Herramientas/editar_tienda_mostrador.py` (se quita una balda de cada estantería y el mostrador sube 58 px de imagen, 169 px en pantalla). Ventana, textos, botón, orbes y contador de fragmentos recolocados.
- **Otras mejoras:** ortografía en 14 textos en español; la versión se oculta donde la ventana llega a la esquina (Habilidades, Mejoras, Bestiario); quitados los recursos `Nave.png` y `Cañon .png` (sin archivo ni uso); los 8 fotogramas del Hexáptero Esmeralda pasan de la raíz a su carpeta.
- **Validado sin jugar:** JSON, referencias, número de parámetros, paridad de textos (277 por idioma), ancho de los textos en los tres idiomas y montaje de ambas pantallas con los datos reales.

**Revisión de escalabilidad (sin aplicar, por prioridad)**
1. `Abismo` repite enteras las listas `Enemigos` y `Patrones` de `Bosque` (iguales hoy): cada ajuste de Bosque hay que hacerlo dos veces. Propuesta: campo `HeredaDe` resuelto al cargar.
2. Los ataques de la Nave siguen siendo propios (unas 290 líneas del volcado de `Combate_Bosses`, el externo más grande). Propuesta: pasarlos a las primitivas que ya usa el Brote, de uno en uno.
3. Los iconos de Mejoras permanentes siguen colocados a mano en el layout; se puede hacer lo mismo que con las habilidades.
4. El Bestiario y `Enemigos.DB` están separados porque `ConfigGame` es de la escena Game y el menú no lo ve: una criatura nueva necesita entrada en los dos sitios.
- No hay bloques de eventos grandes duplicados entre los externos.

### Mesa de cartas, avisos y base de anuncios (2026-12-22) — prueba en GDevelop/Android pendiente
- **Avisos:** icono de esquina con sonido al descubrir una entrada del Bestiario en partida.
- **Bestiario y Mejoras:** tocar lo ya elegido cierra su ventana, igual que en Habilidades. El Bestiario ya no abre la primera ficha solo.
- **Mesa de cartas:** 20 % por élite (× Suerte), 3 por partida como máximo. En Bosque los élites salen desde el tier 4. Al elegir se enseñan atenuadas las cartas descartadas.
- **Anuncios:** base lista con `Datos.Anuncios.Habilitado` = 0 y proveedor simulado. AdMob NO está incluido: añade una dependencia al APK y necesita el App ID.
- **Guardado:** campo nuevo opcional `Perfil.Anuncios`; `VersionActual` no cambia.
- **Límite conocido:** el botón de anuncio del menú principal reaparece tras la espera al volver a entrar en Principal, no estando dentro.
- **Validado sin jugar:** JSON, referencias, firmas, paridad de textos (286 por idioma), diferencia estructural contra la versión anterior y montaje de las pantallas. Arte y sonidos generados (`Herramientas/generar_mesa_cartas.py`, `generar_sfx_mesa.py`), sustituibles sin tocar eventos.

### Menús sin botones (2026-12-22) — corregido, falta prueba en juego
- **Reportado por Tenshi:** menú principal, pausa e interfaces rotos. Introducido en la ronda de la mesa de cartas.
- **Causa (verificada en el archivo y en `GDJS/Runtime/variable.ts` v5.6.250):** `Interfaz_MotorMenus` preguntaba `Botones[I].Anuncio != ""`; 40 de 42 botones no tienen ese campo, se lee `"0"`, la disponibilidad `"0"` vale 0 y se borraba cada botón.
- **Corrección:** condición `VariableChildExists2` en el motor, en `Sistema_Anuncios` (petición) y en `StatExtra` (mismo patrón, sin efecto visible).

### Luz del jugador en cinemáticas, Saltar, sacudida, "nuevo" y poca vida (2026-12-22) — prueba en GDevelop/Android pendiente
- **Bug corregido (reportado por Tenshi):** la luz del cuerpo se apagaba al entrar el jefe. `Combate_Generador` 5.8 elegía las luces enlazadas a `ProyectilesJugador` y las borraba; sin disparos en pantalla la elección no filtra y borraba todas (verificado en `linkedobjects.ts` v5.6.250). `Jugador.Luz.Activa` seguía en 1 y no se volvía a crear. Se quitó ese borrado: `Efectos_Luces` ya limpia las huérfanas.
- **Bug potencial corregido (mismo patrón):** `Recompensas_Colectables` 5, borrado de hadas al acabar la partida.
- **Bug potencial corregido:** `TableroCartas` tenía configuración de luz pero no estaba en `Grp_ConLuz` ni `Grp_PerfilLuzColectable`, así que no brillaba.
- **Nuevo:** botón Saltar en diálogos, opción Sacudida, marca de "nuevo" en Bestiario y borde rojo de poca vida (el sonido de latido ya existía). Recetas en Arquitectura.
- **Guardado:** campos nuevos opcionales `Perfil.Opciones.Sacudida` y `Perfil.Progreso.BestiarioVisto`; `VersionActual` no cambia. En partidas existentes, lo ya descubierto sale como "nuevo" hasta abrir su ficha.
- **Validado sin jugar:** JSON, referencias, firmas, paridad de textos (289 por idioma), diferencia estructural y montaje de pantallas. El validador nuevo marca los dos casos de luz en la versión anterior y ninguno en esta.

### Bestiario como lista deslizable (2026-12-22) — prueba en GDevelop/Android pendiente
- **Cambio:** las celdas en rejilla con páginas pasan a una fila por criatura (miniatura, nombre y bajas), una debajo de otra, que se desliza con el dedo. Tocar abre o cierra la ficha como antes, ahora al soltar y solo si no se ha deslizado. Al abrirla, la lista se mueve lo justo para dejar visible la fila tocada.
- **Eliminado por quedar sin uso:** botones y textos `Btn_PagAnterior`/`Btn_PagSiguiente`, `Datos.Bestiario.Rejilla` y las variables de página. El guardado no cambia.
- **Validado sin jugar:** JSON, referencias, firmas, paridad de textos (287 por idioma), diferencia estructural y montaje.

### Bestiario en rejilla deslizable y aviso de compra (2026-12-22) — prueba en GDevelop/Android pendiente
- **Cambio pedido por Tenshi:** vuelve la rejilla de 3 columnas (celdas como antes), que ahora baja deslizando cuando no caben las filas. La lista de una columna queda descartada.
- **Calidad de vida:** "!" en los botones Mejoras y Habilidades cuando hay algo que se puede comprar o desbloquear. El coste de mejoras sigue saliendo de `Menu_SelectorMejoras` grupo 1.
- **Validado sin jugar:** JSON, referencias, firmas, paridad de textos, validador de campos opcionales y montaje de la rejilla.

### Tronco Aeronáutico (antes Nave), ataques reutilizables y Meteoro en el Bestiario (2026-12-22) — prueba en GDevelop/Android pendiente
- **Ataques:** Barrido, Círculos, Abanico y Embestida pasan a primitivas por datos en `Combate_Bosses`; disparo pasivo, reposición, agotamiento y pesos contextuales se activan por datos en cualquier jefe. Desaparece el grupo "Nave IA Completa" y `Pools.Bonus`. Mismos valores de daño, tiempos y pesos.
- **Única diferencia de comportamiento:** si se rompe el cañón durante Círculos o Abanico, el jefe descansa su `Recuperacion` (1,2 s / 0,8 s) como el resto de primitivas; antes volvía sin ella.
- **Nombre:** `Nave` → `TroncoAeronautico` en objeto, claves, textos, recursos, carpetas y generadores. Las entradas anteriores de este documento conservan el nombre antiguo. El guardado traduce las claves viejas al cargar.
- **Barra de jefe:** `TextoNombreBoss` ensanchado de 480 a 560 px (el nombre mide 491 px y se partía en dos líneas).
- **Bestiario:** Meteoro visible (10 bajas para descubrirlo; solo sale en el combate del Tronco desde la fase 2).
- **Límite conocido:** `Temporal.Combate.Boss` (slots, primitiva actual) admite un solo jefe a la vez, igual que antes.

### Guardado del Bestiario y repaso de sistemas nuevos (2026-12-22) — prueba en GDevelop/Android pendiente
**Corregido**
- **Lo desbloqueado en el Bestiario se perdía (reportado por Tenshi).** Las bajas (`Combate_Enemigos` 1.2.14 y dorado, `Combate_Generador` 5.10.7) suben `Perfil.Progreso.Bestiario` sin pedir guardado; solo se escribía al entrar en Pausa, al recoger un fragmento o al terminar la partida. Cerrar el juego o la vista previa antes perdía las bajas, aunque el aviso ya hubiera salido. Ahora descubrir una criatura guarda al momento y las bajas se guardan cada 5 s.
- **Al minimizar en Android** la pausa automática pide el guardado en el siguiente fotograma, que puede no llegar si se cierra la app. El autoguardado reduce la pérdida del Bestiario a 5 s como mucho.
- **P1:** las migraciones estaban apagadas por la versión 1. Las partidas actuales pasan a la 3 al abrirse, con copia `MiProgreso_Backup_Migrado_v1`. Un proyecto anterior a este cambio no escribirá sobre una partida ya migrada (protección "Downgrade").
- **Victoria (bug potencial):** en `Interfaz_DerrotaVictoria` 6.7 "Disparar una vez" iba antes de dos condiciones; si una fallaba en ese fotograma, la victoria podía no salir. Pasa a ser la última.
- **Universo recordado:** entrar al mapa cambiaba `Perfil.Universos.EnMapa` sin guardarlo.

**Revisado sin fallos:** carga de todos los campos de `Perfil`, traducción de `Nave`, opciones, idioma, compras, diálogos `UnaVez`, límites de anuncios, marcas de "nuevo" y mesa de cartas (lectura de eventos y validadores; no en el motor).

**Pendiente de decidir o hacer**
- Salir desde Pausa (o cerrar la app a mitad de partida) descarta las monedas de esa partida: solo se suman en Derrota o Victoria.
- `properties.version` sigue en 0.0.1 (es la que muestra el juego).
- Antes de publicar: quitar los atajos D1 a D6.

### Bestiario que no se conserva y orden de la mesa de cartas (2026-12-22)
- **Bestiario, corregido (falta prueba en juego):** Tenshi vio en el guardado que `BestiarioVisto` se conserva y `Bestiario` no. Los dos se escriben juntos; solo se diferencian al cargar: `BestiarioVisto` pone un 1 fijo y `Bestiario` leía `floor(Guardado.Iter.Hijo)`. `Iter.Hijo` está declarada como estructura y era el único dato del proyecto leído así como número. Las bajas volvían a 0 al abrir y el siguiente guardado dejaba el 0 escrito.
  - Ahora se lee por su ruta (`Guardado.Carga.Progreso.Bestiario[Id]`, `Sistema_Guardado` 1.3.21.20). Mismo cambio en la migración antigua de audio (1.3.18.2).
  - **Inferido, no demostrado:** en el código de GDevelop v5.6.250 leído no aparece el punto exacto que da 0. La simulación con sus bibliotecas no genera el código de las expresiones, por eso no lo reproducía.
  - `probar_guardado.py` trata ese caso como 0: el proyecto anterior falla y el actual pasa.
- **Avisos de la consola, sin tocar:** `Unknown easing identifier: 0`, `Unable to find texture for resource ""` y la fuente `assets\8BitOperatorPlus8Regular.fnt` no encontrada (se usa la de defecto).
- **Mesa de cartas, corregido (falta prueba en juego):** la mezcla era solo visual; al voltear se leía `Slots.Lista` por hueco, siempre habilidad, pasiva, instantánea. Ahora la lista se mezcla al abrir la mesa (`Jugador_HabilidadesMejoras` 4.11-4.13). La subida de nivel normal no cambia.

### Marca de pendiente que no se quitaba del menú (2026-12-22) — corregido, falta prueba en juego
- **Causa (reportado por Tenshi, leída en los eventos):** Bestiario, Habilidades y Mejoras contaban en el grupo B, antes de "Aplicacion de Transiciones" (grupo C). En el fotograma del cambio de menú el botón nuevo se marcaba con el dato del menú anterior y `Novedades.Menu` se actualizaba al final, así que no se volvía a contar hasta reiniciar la escena.
- **Cambio:** los tres conteos pasan sin modificar sus instrucciones a `Interfaz_Indicadores` 3.1; el dibujo queda en 3.2.
- **Comportamiento que se mantiene:** la marca del Bestiario sigue mientras quede alguna ficha descubierta sin abrir.

### Texturas nuevas del selector, curación y crítico (2026-12-23) — prueba en GDevelop/Android pendiente
- **Selector descentrado (causa leída en el archivo):** los eventos colocaban cada sprite por su origen, y las imágenes nuevas tienen otro tamaño y otro origen (tarjeta 420×420 → 380×468, nodo 53×53 → 157×157 y 63×73, flecha con el origen en el centro en lugar de en la punta). Ahora tarjetas, nodos y flecha se colocan con `SetCenter`; los nodos miden `NodoAlto` y conservan su proporción. Ningún PNG modificado.
- **Nodo `Seleccionado`:** usaba el punto de "bloqueado"; ahora usa la estrella (solo aparece en el nivel recién desbloqueado).
- **Balas de Salva Prismática y Dispersión Nuclear (bug potencial, corregido):** las animaciones `Prismatico` y `Nuclear` tenían la máscara de colisión personalizada vacía. En el motor v5.6.250 eso deja el objeto sin zona de choque, así que no harían daño. Se añadió máscara y origen centrado.
- **Orígenes centrados:** `Perseguidor`, `EnemigoDorado`, `PlagaZona`, `Hada`. El Bestiario muestra el dorado nuevo.
- **HojaHades:** la animación sale de `Niveles[].Animacion`; la fusión usa `Tartaro`.
- **Curación:** `VFX_Curacion` sigue al jugador al salir el número verde (Efectos_Feedback 7).
- **Crítico:** `VFX_MiniExplosion` usa la animación `Critico`, también si la bala perfora.
- **Avisos de la consola:** la textura vacía es `VFX_LuzUniversal`, una luz sin textura (normal). El origen de `Unknown easing identifier: 0` sigue sin localizar: los presets y tipos con easing revisados tienen valor.
- **Sin tocar:** archivos sin uso en la raíz (`Barra.png`, `Explosión .png`, `Lansallamas .png`, `Lansallamas1.png`, `Cañon .png`, `Nave.png`, `595 sin título_20261215163809.png`); el hada de regeneración conserva su arte anterior.

### Constelación del primer universo (2026-12-23) — prueba en GDevelop/Android pendiente
- Bosque + `Proximamente`…`Proximamente6` (todos "Próximamente", solo aviso) dibujan una cabeza de gato. Líneas finas que no tocan las estrellas, con halo en las activas.
- Ganar el Bosque enciende las dos estrellas vecinas. Una partida que ya lo ganó ve `Proximamente6` apagado hasta ganarlo otra vez.
- `Test` se movió a (1180, 2150) y se quitó de `Bosque.SiguienteDesbloqueo` (ya empieza desbloqueado) para no cruzar la constelación.

### Fusiones, luces, textos y limpieza (2026-12-23) — prueba en GDevelop/Android pendiente
- Luz propia en Hojas de Hades, Hojas del Tártaro, Esferas Ígneas y todas las fusiones con objeto. Las luces se borran con su habilidad (`Habilidades_Limpieza`).
- 8 fusiones: Jauría Astral, Aurora Prismática, Fisión en Cadena, Infierno Eterno, Supernova, Gatos Radiactivos (`SolesRadiactivos`), Festín de la Plaga, Agujero Negro. Arte generado (placeholder) a partir del existente. Balance sin probar.
- Calidad de vida: la carta dice con qué se fusiona; la pausa muestra "MÁX" en las mejoras completas; iconos propios para Detonador Abisal y Hojas del Tártaro (salía el genérico).
- Textos: Bosque Hexa habla de hexápteros; mejoras permanentes sin cifras fijas (Daño decía +8 % y el dato es 5 %; XP decía +5 % y es 10 %); porcentajes de Salva Prismática y Dispersión Nuclear igualados a los datos.
- Limpieza: 31 recursos sin referencia y sus archivos, 2 duplicados (`Fondo2`, `Espejo (nivel)2`) y 41 imágenes de la raíz movidas a `assets/sprites/<Objeto>/`. Los nombres de recurso no cambian. `Astraflare.json.autosave` se conserva (lo crea GDevelop).
- Anotado, sin tocar: las esferas buscadoras de Explosión Nuclear piden la animación `Orbital`, que no existe en `ProyectilesJugador`, y se ven con la primera.

### Tutorial, Códice, mapa de prueba y sonido de XP (2026-12-23) — prueba en GDevelop/Android pendiente
- Recetas en Arquitectura.md: "Tutorial", "Códice: mejoras y fusiones", "Menú de prueba" y "Racha de experiencia".
- Bosque: diálogos cortos al empezar, en los tiers 2, 3 y 6 y con los dos jefes. Se ven una vez.
- `Test`: oculto; tiers por tipo de enemigo (Zafiro, Gravitator, Phantasma, meteoros, abrojos y ojos, flor y raíz) y los dos jefes. Sin Hexaptero_Esmeralda.
- Las mejoras empiezan a contar desde esta versión: un guardado anterior las ve todas por descubrir.
- **Placeholder:** Congelación Temporal, Enfriamiento Ardiente, Recompensa, Curación y Sobrecarga usan `icono_Generico.png` en el Códice.
- **Antes de publicar:** quitar el menú de prueba.
- **Comprobado solo de forma estática:** referencias, textos es/en/pt, campos opcionales, guardado y recetas (`validar_fusiones.py` ampliado). El balance del tutorial y el ritmo de los diálogos están sin probar.

### Arreglos del tutorial y repaso (2026-12-23) — prueba en GDevelop/Android pendiente
- **"Saltar tutorial" seguía en la Victoria (visto en juego por Tenshi):** `Sistema_EstadosGame` 1.6 fija `EstadoUI` = "Victoria"/"Derrota", así que `Interfaz_MotorMenus` 1.6 no veía el cambio de estado y no borraba los botones de la partida. CONTINUAR usa la misma clave "Boton1" y se mezclaban. Ahora los borra 1.6; además el tutorial quita el botón al terminar.
- **El tutorial acababa antes de ver la esfera (visto en juego por Tenshi):** la Esfera de Fuego no usa `Habilidades.Extra.Activa`, y el objetivo se cumplía en el fotograma del lanzamiento. Ahora cada paso tiene `Meta.Espera`.
- Al saltar, la partida seguía viva durante la transición (se podía morir o subir de nivel): ahora se congela.
- Arrastrar el dedo por encima de "Saltar" ya no lo pulsa.
- `VistaPreviaNivel` no tenía animación `Tutorial` (solo se veía con "Ver niveles"): usa la del Bosque.
- Los buscadores de Explosión Nuclear nivel 3 pedían la animación `Orbital`, que no existe: ahora `Niveles[].SeekAnim` = "Perseguidor".
- El jugador se llama **Avatar** en es/en/pt. "Astraflare" es solo el título del juego.
- **Sin localizar:** aviso `Unknown easing identifier: 0` de la consola.

### Tutorial guiado, Códice con iconos y orden de capas (2026-12-23) — prueba en GDevelop/Android pendiente
- **Subir de nivel antes de tiempo (visto en juego por Tenshi):** los hexápteros del paso 2 sueltan 70 de XP cada uno y el nivel 1 pide 224; con 4 bajas ya se subía. Ahora hay tope de XP hasta el paso Mejora y la habilidad no se carga hasta su paso.
- Hexápteros del tutorial: máximo 2 en el primer combate y 3 después, más espaciados (1,8 y 1,6 s) y sin salir entre pasos. Vida normal (antes ×0,6). Sin hadas ni dorado.
- Los diálogos sobre un enemigo (tutorial y Bosque: ojo, raíz, flor) esperan a que lleve 1,5 s en pantalla. Los de jefe ya salían con el jefe colocado.
- **Alerta de jefe por encima de la pausa (vista en juego por Tenshi):** `TextoAlertaBoss` y la cuenta atrás tenían Z 1000 y no estaban en la Ley de Interfaces. También se corrige el aviso de esquina (Z 30). Los disparos enemigos quedan por encima del jugador y de los efectos.
- Códice: tres pestañas con icono alineadas con la rejilla, Volver en el mismo sitio que en los demás menús y más separación.
- Mapa: Abismo, Cueva y Tutorial ya no aparecen ni con "Ver niveles"; solo `Test`. Los desbloqueos ya guardados no se borran, pero esos niveles siguen ocultos.

### Fusiones visibles, flechas, orden de variables y música del Bosque (2026-12-23) — prueba en GDevelop/Android pendiente
- **Hojas del Tártaro:** su carta era la única fusión sin el dibujo del catalizador. Usa ahora `Fusion_HojasTartaro.png`; la imagen original de Tenshi no se ha tocado y ya no la usa ningún objeto.
- **FUSIÓN / FUSIONABLE:** cinta de color sobre la carta (26 px) en lugar de texto de 14 px junto al nivel.
- **Flechas del mapa:** antes una sola, en el nivel desbloqueado más alto. Ahora una por cada camino abierto; la cámara se centra en la media.
- **Códice:** el botón Volver ocupa de y 45 a 126 y las pestañas empezaban en 120 (se pisaban). Pestañas a y 208, lista a 296.
- **Música del Bosque v5:** 168 pulsaciones, Re menor, 69 s en bucle, −23,0 LUFS (jefes: −22,3 y −22,8), pico −5,5 dB.
- **Sonidos nuevos:** cambio de fase de jefe, raíz que sale, flor que revienta, objetivo del tutorial, ficha del Códice. El desbloqueo en el mapa usa `sfx_desbloqueo`.
- **Variables sin uso borradas:** `Escenario.Mapa.{NodoAncho, UnlockIdx, Panel.ColorFondo}`, `MenuData.Layout`, `Temporal.Generador.Patron.Ocupado`, `Temporal.Combate.Eventos.Recogidas`, `Bosses.Ataques.PiezaDisparo`, `NivelPorMejora.Frenesi`, `Impacto.Presets.Mediano`, proyectil `Seguidora` (y su luz), diálogo `Ejemplo_Menu`, densidades `DensEsporas/DensNiebla/DensPolvo`.
- **Variables por carpetas:** 241 rutas movidas (lista en Arquitectura, "Variables por carpetas"). Comprobado en el archivo: al deshacer los nombres, los eventos quedan iguales a los de antes salvo los cambios de esta ronda; ninguna ruta sin resolver nueva. El guardado no usa ninguna de ellas.
- **Eventos sueltos a grupos:** Generador, HUD, DerrotaVictoria, PausaMejoras, Créditos, Tutorial, DebugJuego, Drops, HojasHades.

### Pausa, resultados, consola y comentarios (2026-12-23) — prueba en GDevelop/Android pendiente
- **"Unknown easing identifier: 0":** causa hallada en el archivo: la ficha del Códice abría su ventana sin preset. Corregido en `Menu_Bestiario`; falta comprobar la consola en el juego.
- **Resultados:** el texto era negro sobre el panel oscuro y el título decía siempre "Resultados" sin traducir. Ahora texto blanco en cajas y título VICTORIA / GAME OVER.
- **Pausa:** la ventana se ajusta a sus botones.
- **Comentarios:** unos 200 que solo repetían el evento, borrados; 17 reescritos (historial, valores de prueba viejos). Los números de evento citados en apuntes anteriores pueden haberse desplazado.

### Resultados centrados, fondos por capas y portales del Brote (2026-12-24) — prueba en GDevelop/Android pendiente
- **Resultados:** los textos tenían anclaje vertical "center" y los eventos ya restaban media altura: subían media altura de más (comprobado en `getDrawableY` de GDevelop v5.6.250). Los 7 textos usan ahora anclaje superior.
- **Mejoras:** mismo dibujo separado en estrellas lejanas, cercanas, brillos, constelación con destello y dos estrellas fugaces; neblina tenue añadida en la base.
- **Habilidades:** parpadean vendedor, planta, gato y caballero; teléfono, tele, armas y figuras reaccionan al toque.
- **Título:** tiembla al tocarlo (`ConfigGame.UI.Titulo.Temblor`).
- **Modo de prueba:** un toque en la ventana del fondo de Opciones lo alterna. TEMPORAL, quitar antes de publicar.
- **Brote Guardián:** Idle con runas en onda y parpadeo, Invocacion con carga de luz, portales que avisan 0,75 s dónde entra cada oleada. Mismos patrones, velocidad y número de oleadas; `MaxVivos` 10 → 12 y `Duracion` 8 → 6 (balance sin probar).
- Comprobado solo en el archivo: referencias, firmas, textos, recursos, guardado y campos opcionales. En reposo las capas de Habilidades dan la misma imagen que el fondo original.


### Modo de prueba solo desde el título (2026-12-24) — prueba en GDevelop/Android pendiente
- Se alterna con 10 toques en el título. Quitadas la ventana de Opciones y los toques en Créditos. Los botones "XP rápida" y "Ver niveles" y los atajos de teclado no cambian.


### Inmunidad abusable al despausar (2026-12-24) — corregido, prueba en GDevelop/Android pendiente
- Causa: `Sistema_EstadosGame` daba la gracia de 0,8 s en cualquier regreso a Jugando; pausando en bucle se era inmune. Ahora solo si `MenuAnterior` = "SubidaNivel" (incluye la mesa de cartas).
- Revisado en el archivo: Pausa, Opciones, Sonidos y General congelan el reloj de partida (`Tiempo.Escalas` = 0); las esperas de habilidades usan ese reloj y no se recargan en pausa. Revivir conserva su inmunidad propia.

### Fondos en movimiento (2026-12-24) — prueba en GDevelop/Android pendiente
- Opciones: brillo de flores en tres ritmos, motas que suben, reflejo en la ventana y cuatro hojas. Créditos y Universos: estrellas en capas con alguna fugaz.
- Mapa: estrellas que derivan, planetas y lunas que orbitan, niveles que parpadean; los bloqueados laten más apagados con un anillo punteado que gira.
- Fondos nuevos de Tenshi para Jugar (`Fondo.png`) y Universos (`Fonfo .png`, en la raíz; no moverlo sin pedirlo) conservados.
- Comprobado en el archivo, no en el juego. Rendimiento en móvil sin medir (unas 100 estrellas se mueven por fotograma en el mapa).

### Fusiones que se descubren y se recuerdan (2026-12-24) — prueba en GDevelop/Android pendiente
- Antes las cartas revelaban la receta siempre. Ahora solo cuando ya conseguiste esa fusión alguna vez (vale lo conseguido en partidas guardadas). Detalle en Arquitectura "Pistas de fusión en las cartas".
- El Códice no cambia: sigue mostrando los ingredientes ya usados de una fusión sin descubrir.
- Comprobado en el archivo y con una maqueta de las cartas, no en el juego.

### Mapa más vivo, pistas de fusión, hexápteros y botones (2026-12-24) — prueba en GDevelop/Android pendiente
- Mapa: las estrellas pintadas del fondo titilan en tres ritmos; nodos con arte animado nuevo (los originales siguen en su carpeta). Sin medir en móvil (3 texturas de 720×1500 más).
- Fusiones: pistas sin revelar la pareja (Hojas de Hades, Explosión Nuclear y Fuego Voraz siempre; el resto si ya llevas el otro ingrediente).
- Hexápteros: 13 formaciones apretadas separadas un 20 %. Balance sin probar.
- Botones apilados del mismo ancho; textos de la partida sin corchetes. Textos de Códice, escenarios, diálogos, habilidades y mejoras medidos con la fuente: caben.

### Limpieza y tablero de cartas (2026-12-24) — prueba en GDevelop/Android pendiente
- `Colectables.DB.TableroCartas.Chance` 20 → 45 (por élite, × Suerte; tope `MaxPorPartida` 3 sin cambiar).
- Borrado: texturas `Estrella de nivel.png`, `Nivel bloqueado .png`, `Fondo_Espacio.png` y el duplicado `Fondo.png` de la raíz; 6 recursos sin uso; layouts externos vacíos `Menu/Principal`, `Menu/Escenarios`, `Menu/Opciones`; el evento deshabilitado de separación de enemigos y su grupo `Grp_EnemigosSeparables`. `Menu_FondosVivos` queda con los demás menús.
- Se conservan a propósito: `voz_*.wav` (el juego arma el nombre por vocal), imágenes que usan los generadores (`Tienda.png`, `A-Menu de mejoras.png`, `663 sin título*`, `HojaHades_Tartaro_original.png`), plantillas (`Boss_Plantilla`, `Enemigo_Plantilla`) y los eventos sin acciones que preceden a un "Si no".

### Fondo del menú principal animado (2026-12-24) — prueba en GDevelop/Android pendiente
- `FondosVivos.Estados.Principal`: estrellas en tres ritmos, halo de luna, respiración de los dos personajes (píxeles enteros), brillo en las flores y luciérnagas que cruzan el prado de lado.
- `MenuData.Principal/Inicio.Luciernagas` = 0 (la capa a pantalla completa ya no se usa en ningún menú; sus eventos siguen en `Menu Principal` 3.5).
- `Fondo` (animación `Principal`) usa ahora `FondoVivo/Principal_Base.png`; el dibujo original `Fondo/Fondo de menu principal .png` es la fuente de `Herramientas/arte/generar_menu_principal.py` (no borrar).

### Renombrado, orden y objetos flotando (2026-12-24) — prueba en GDevelop/Android pendiente
- Imágenes con nombres tipo "sin título", números o espacios → `<Objeto>_<Animacion>_<nn>.png`; sueltos de `assets/` y la raíz movidos a subcarpetas. Tabla: `Documentacion/Renombrado_2026-12-24.md`. Los apuntes anteriores citan nombres viejos.
- `FondosVivos.Estados.Universos`: tres capas `Esquirlas*` (arte `Fondo/Objetos_Flotando.png`, `Herramientas/arte/generar_flotantes.py`).
- Generadores que ya no corrían antes del renombrado y siguen sin poder ejecutarse: `generar_sprites_ambiente.py` (pide `Dash5/7.png`, no existen), `generar_vista_bosque.py` (usa `Dash5.png`). No afectan al juego.

### Ayuda a la build y ritmo de los jefes (2026-12-24) — balance sin probar en el juego
- **Fusiones:** los ingredientes de la build pesan más según su nivel y las ofertas seguidas sin salir (`Mejoras.AyudaFusion`). Simulado con los datos reales (siempre se elige el ingrediente si sale): la mediana de subidas hasta fusionar baja entre un 20 % y un 56 % según la fusión (p. ej. Jauría Astral 34 → 17, Hojas del Tártaro 21 → 16). Al fusionar: cura del 30 % de la vida máxima y el efecto de Sobrecarga.
- **Brote Guardián:** cañón de roca en 3 direcciones fijas; `Roca` se rompe a 0,5 s (antes 0,85) en 5 fragmentos (antes 6); en `BarridoBrazos` el brazo de rocas dispara más lento; oleadas de espinas intercaladas; lluvia de 8 hojas; se recoloca al descansar; se agota 2 s tras 6 ataques en fase 3 (antes nunca).
- **Tronco Aeronáutico:** `Barrido` avisa 0,6 s y vuelve antes (0,9 s fuera); `Rafagas` avisa y se planta antes de cada ráfaga; `Abanico` con 3 ondas intercaladas; agotamiento desde la fase 2 (3 s).

### Bosque y tutorial no arrancaban (2026-12-24) — corregido, prueba en juego pendiente
- Causa (error de sintaxis visto en `preview/code1.js`): dos condiciones "variable de escena" en `Combate_Bosses` (cañón de roca, cambio anterior) apuntaban a `Grp_Bosses.…Modo`; el JavaScript de la escena `Game` entera no compilaba.
- Arreglo: `CompareStrings`. `validar_campos_opcionales.py` detecta ahora este caso.

### Cañón de rocas en movimiento (2026-12-24) — prueba y balance pendientes
- `BroteGuardian.CanonRoca`: el brazo barre 90° ± 40° (`BarridoBrazo`, `BarridoVel` 2,6; más rápido en fases altas) y dispara por donde apunta; 4 ráfagas cada 0,75 s (antes 3 cada 0,9).

### Tronco Aeronáutico más dinámico (2026-12-24) — prueba y balance pendientes
- `Abanico`: 5 ondas en zigzag (cada 0,45 s, cono 80) y el cañón grande gira en cada una. `Circulos`: la segunda vuelta gira al revés. `Embestida`: la segunda caída gira la onda medio hueco. `Rafagas`: 4 descargas. `Barrido` y pausas más cortas, recolocación más rápida. Sin cambios de vida ni daño.

## 2026-12-25 - Topes, luces y menú de Mejoras (sin probar en juego)
- Topes activos con `SceneInstancesCount`: balas del jugador 150, enemigas 250, esferas de fuego 24, fogonazos 6.
- Luces (`ConfigGame.AudioCamara.Luces`) con el color del sprite; moneda con parpadeo suave. Balas enemigas rosa sin cambios salvo EsferaEnergia, Semilla y Hojas.
- `Menu/Mejoras`: título del detalle 14 px más abajo.
- Revisados pausa, subida de nivel, diálogos y revivir: sin causa del fallo de disparo (sigue abierto).

## 2026-12-26 - Raiz Dragon y cinematicas (sin probar en juego)
- RaizDragon oculta en estado Espera (se veia asomada en SpawnY) y visible desde Aviso.
- Cinematicas: HojaHades, EsferaIgnea, Hab_Lanzallamas y VFX_Fogonazo se desplazan con el jugador (Efectos_Cinematicas, grupo nuevo; Temporal.Jugador.Seguimiento). La salida de Victoria ya no borra las habilidades.
- Fallo de disparo: ocurrio con debug (Prismatico y luego Supernova); pendiente la salida DIAG de la consola.

## 2026-12-26 - Arte del "Paquete con cambios" y ritmo de fusiones (sin probar en juego)
- Tienda: capas de Tenshi en `assets/sprites/FondoVivo/fuente_tienda`, montadas con `Herramientas/arte/generar_tienda.py` (sustituye a Tienda.png y a la seccion Habilidades de generar_fondos_vivos). Sin escopeta (no viene en el arte nuevo). `HabilidadesDB.PosY` 420.
- Sustituidos: 8 cartas de fusion y la de Instinto Letal, iconos de mejoras (64 px), reverso/mesa/recogible de cartas, caras y panel de dialogo, aviso y fondo del Codice (animacion `Bestiario`), gato de Soles Radiactivos, ataques Raiz y Carril del Brote (Escala 1,6 / 2,8 para conservar el tamano de golpe).
- Carta de Hojas del Tartaro: compuesta con su simbolo (no venia). Sin icono nuevo: EsferasIgneas, PlagaInfernal, EsferaFuego, Lanzallamas. Sin usar: "Proyectil gato uiao" y "Quemadura radioactiva".
- No volver a ejecutar sobre arte de Tenshi: generar_cartas_fusion, generar_variantes_fusion, generar_mesa_cartas, generar_ui_dialogo, generar_iconos_mejoras.
- Balance: XP por nivel 150 + 45n + 9n2 (antes 60n + 14n2); Cadencia y Resonancia 4 -> 3 niveles con el mismo tope; Aurora pide Resonancia 3; TableroCartas 65% y 9 por partida; Bosque con elites desde el tier 2 y garantizados en 5, 6, 8 y 10.

## 2026-12-26 - Fallo de disparo (causa hallada), Códice y primera derrota (sin probar en juego)
- **Corregido, fallo de disparo:** al pintar una carta de fusión se escribía en `Temporal.UI.Tarjetas.Fusion.Receta`, que era una referencia a la última entrada de `Mejoras.Fusiones` (Supernova). La receta de Supernova pasaba a ser la de otra fusión (p. ej. SalvaPrismatica + Resonancia): se ofrecía de más, subía SalvaPrismatica a un nivel 5 sin datos (sin balas ni sonido) y Explosión Nuclear seguía disponible. Causa comprobada en el JSON y en el código de la vista previa; falta reproducir en juego que ya no pasa.
- Iconos de EsferasIgneas y PlagaInfernal; orígenes de `BestiarioPrevia` corregidos a 32 (estaban a 21 desde el arte del Paquete).
- Pestañas del Códice con arte de Tenshi; primera derrota abre Mejoras con diálogo del Avatar (ver Arquitectura).

## 2026-12-26 - Pulido rapido (sin probar en juego)
- Fondo en las pestañas del Codice; costo de mejoras permanentes arriba a la derecha de su ventana (se encoge si no cabe).
- Proximamente usa la vista previa del bosque (provisional; la imagen del portal queda en recursos).
- Nivel Test: `MusicaNivelBosqueNoche.ogg` (`Herramientas/audio/generar_musica_bosque_noche.py`), no escuchada por nadie.
- Revision estatica (archivos, textos, animaciones, sonidos, guardado, validadores): sin fallos. Pendientes sin decidir: salir desde Pausa pierde las monedas de la partida; boton Atras de Android sin programar.

## 2026-12-26 - Limpieza, optimizacion y primer fragmento (sin probar en juego)
- Borrados (quedan en el historial de git): 3 imagenes sin uso del Brote, generadores que ya no se podian ejecutar o que pisaban arte dibujado, y los documentos MapaDependencias, PlanImplementacion y Renombrado_2026-12-24.
- Peso: PNG recomprimidos sin perdida y fuente NotoSansJP recortada (assets 23 -> 19 MB).
- Costo de mejoras con el mismo margen que el de habilidades.
- Primer fragmento: al salir de la partida abre Habilidades con un dialogo sobre Reaper.

## 2026-12-27 - Musica, costo de mejoras, boton de habilidad y fusiones (sin probar en juego)
- Costo de Mejoras arriba tras el primer dialogo: causa hallada (el panel movia el texto antes de capturar su posicion base).
- Musica en silencio: causa NO reproducida. Corregido el vigilante (solo cubria Creditos y no detectaba una pista detenida) y la musica bajo dialogos.
- Balance (valores de partida): Fision 2 crias y 25 %; Gatos Radiactivos 160 %, 4 proyectiles al 50 %; Infierno onda cada 0,7 s; Supernova secundarias 60 %; Tartaro 80 %; Jauria 100 %; Festin cura 6.

## 2026-12-28 - Jefes nuevos, enemigos del bosque nocturno y orden (sin probar en juego)
- **Ataques congelados al morir un jefe:** causa hallada en el archivo: el estado "Cinematica" paraba todo lo que solo corria en "Jugando". Ahora terminan su recorrido sin dano (ver Arquitectura).
- Hexaptero Zafiro en zigzag con picado (35 %); nuevos Semillero Blindado, Hongo Mortero, Enredadera Acechante y Polilla de Esporas; jefes Flora (2 fases) y Arbol Guardian (3 fases). Arte provisional generado por script. Balance sin probar.
- **Corregido, `Invocacion`:** en el borde izquierdo la direccion quedaba fija en -1 y el jefe podia quedarse pegado; ahora rebota en los dos lados.
- Orden: 171 variables a carpetas y listas largas de eventos en grupos con nombre. Comprobado que la secuencia de eventos es identica antes y despues, salvo las rutas.
- Guardado: solo campos nuevos; `Perfil` y `Guardado` sin cambios de nombre.

## 2026-12-28 (r62) - Arreglos del bosque nocturno (sin probar en juego)
- **Enredadera flotando (causa hallada en el archivo):** el punto Centro era automatico (mitad del sprite) y el giro desplazaba toda la planta 770 px. Centro = Origen (la punta): la cola queda siempre fuera del borde.
- **Ramas del Arbol sin dano sin perforacion (causa hallada en el archivo):** estaban dentro de la mascara del tronco y `Jugador_Disparos` destruia la bala contra el jefe intangible. Las balas lo atraviesan mientras haya ramas; ramas de 0,62 a 0,9 y mas abajo y separadas.
- **Esfera de Fuego contra jefe intangible:** su choque directo le hacia dano y explotaba en el. Faltaba comprobar `Intangible` = 0; anadido.
- **Bug potencial, el Arbol no entra tras Flora:** causa SIN demostrar. Hipotesis: la entrada espera a que no haya enemigos, balas ni colectables, y Semillero, Hongo y Enredadera tardan mucho en irse o no se les puede danar. Se anade un tope de espera de 6 s. Para confirmarlo: jugar `BosqueNoche` hasta 800 m; si vuelve a fallar, anotar que queda en pantalla.
- Polillas: orbita con distancia minima y velocidad limitada; solo se lanzan tras el aviso. Hongo: esporas entre X 170-550 e Y 450-950.
- Objetos de Game en carpetas por nivel. Guardado sin cambios.

## 2026-12-28 (r64) - Segundo jefe: parpadeo y no aparece (corregido, sin probar en juego)
- **Causa (demostrada en los eventos y en el codigo de la vista previa):** `Cinematicas.Estado.Marca` y `Camara.Salida` quedaban de la entrada del jefe anterior. La siguiente `BossEntrada` se daba por terminada en su primer fotograma, antes de que el generador creara al jefe, y se volvia a pedir sin fin.
- **Arreglo:** `Efectos_Cinematicas` 2.3 reinicia `Marca` = -1 y `Salida` = 0 al iniciar cualquier cinematica.
- Regla: un estado de cinematica que decide su cierre se reinicia al iniciar, no donde lo consume un jefe.
- **r65:** Tenshi volvio a verlo, pero su vista previa (06:55) seguia sin el arreglo de r64: GDevelop tenia abierto el proyecto anterior. Un modelo del ciclo reproduce lo observado: Tronco > Brote funciona (la entrada del Tronco dura 5 s, la corta `DuracionMax` y `Salida` no llega a 1), Flora > Arbol entra en bucle; con el arreglo aparecen todos.
- **Umbrales cruzados:** si la distancia ya superaba el umbral de dos jefes salia el ultimo de la lista (el final) y el otro se perdia. Ahora sale el primero.
- Nuevo `Herramientas/validar/validar_niveles.py`. Resultado: sin errores. Avisos: `Cueva` (oculto) tiene el jefe final en 300, igual que su ultimo tramo, y los tramos 0 y 4 del tutorial no tienen enemigos (guiado).

## 2026-12-28 (r66) - Bosque Hexa: Eclipse, Hexaptero Vengativo y orden (sin probar en juego)
- **Hongo Mortero disparaba al borde (causa hallada en el archivo y en el codigo de la vista previa):** el indice `k` del bucle no estaba declarado y GDevelop compilaba `TargetX` = 0. Lo mismo en `Orbita` (petalos de Flora saliendo todos del mismo angulo). Declarado en los dos; el validador ya lo detecta.
- Hongo: esporas repartidas alrededor del jugador. Zafiro: velocidad y zigzag distintos por individuo, picado con aceleracion y frenada, menos picados (35 -> 25 %).
- Nuevos: jefe Hexaptero Vengativo, nivel `BosqueNoche` (Bosque Hexa: Eclipse), niebla, esporas y esporas de peligro. `TestNoche` = la prueba oculta anterior con los tres jefes. Vidas, danos y tramos sin equilibrar.
- Orden: 15 `Enemigo_*`, `Bosses_Ataques`, `Bosses_Piezas`, `Boss_BroteGuardian`, `Combate_Portales`; objetos e imagenes por constelacion y nivel. Comprobado: con los enlaces expandidos, la secuencia de eventos es identica antes y despues.
- Guardado compatible: `Proximamente` queda en guardados antiguos sin efecto; quien ya abrio la prueba tiene `BosqueNoche` desbloqueado.
- Provisional: arte del jefe, niebla y esporas; musica de jefe reutilizada (Tronco para el Hexaptero, Brote para Flora y Arbol); sin dialogos en el nivel nuevo.

## 2026-12-28 (r67) - Rendimiento, opciones gráficas y volumen general (sin probar en juego ni en móvil)
Estudio hecho sobre el archivo y el código de la vista previa. **No hay medidas de FPS:** falta probar en un móvil de gama baja.
- **Filtro CRT repetido por capa:** 8 pasadas de pantalla completa en Game y 4 en Menu; ahora 1. El HUD recibe el mismo filtro y viñeta que el mundo.
- **Luces:** cada una era un objeto de iluminación con su malla y un bucle por fotograma; ahora sprites movidos en un solo bloque JS.
- **Balas enemigas y enemigos por lotes**, y 44 bucles más que recorrían todo para descartar casi todo.
- **`Combate_DanoPeticion`** se copiaba entero en 31 sitios con las tres ramas; partido por objetivo (unos 8 MB menos de código generado, estimado).
- Nuevo: submenú Gráficos, `Mostrar FPS`, volumen General. Partidas guardadas compatibles: lo que falta toma Calidad Alta y volumen 100.
- Fugas: ninguna de memoria encontrada en los bloques JS; el bucle de balas podía dejar enlaces de balas ya borradas, ya no.
- **Pendiente, no tocado:** texturas en memoria, unos 88 MB en Menu y 148 MB en Game (estimado por tamaño de imagen). Si un móvil de 2 GB sigue mal con Calidad Baja, lo siguiente es reducir los fondos grandes.

## 2026-12-28 (r68) - Orden de jefes del bosque nocturno y Matriarca en tres fases (sin probar en juego)
- **Orden real** (`BosqueNoche` y `TestNoche`): Hexáptero Primigenio 700, Corazón del Bosque 1330, Matriarca de la Naturaleza 2060 con `EsFinal` 1. Nombres visibles nuevos en es/en/pt; identificadores internos iguales, guardados compatibles. Los apuntes anteriores usan los nombres viejos.
- **Matriarca:** ya existían abanico, invocación, órbita de pétalos y nubes de esporas (convertidos). Espinas de carril, pétalos cuchilla, hexápteros fantasma, ráfaga de pétalos y todo lo de fases 2 y 3 son nuevos. Retirados: esporas flotantes y semillas suspendidas.
- **Derrotas únicas** por datos para los tres jefes; el Tronco usa los mismos campos.
- **FPS:** abajo a la derecha, ya no tapa la versión.
- Validación estática: validadores del repositorio y `probar_guiones.py` (26 guiones con salida, jugador al 56 % de su velocidad máxima; no incluye abanicos, órbitas ni enemigos a la vez).
- **Pendiente en juego:** vida (9000 / 14000 / 24000), daño, duración del combate, lectura de avisos, transiciones y las tres derrotas. Arte provisional.

## 2026-12-29 (r69) - Ajustes de combate, HUD y Códice (sin probar en juego)
- **Espina al revés:** `ProyectilesEnemigos_Espina_01.png` apuntaba arriba y el código gira los proyectiles suponiendo que apuntan abajo. Imagen volteada y origen movido a la punta; afecta también a las espinas del Brote.
- **Nombre del jefe sobre la barra:** a 60 px "Matriarca de la Naturaleza" medía 667 px en una caja de 560, pasaba a dos líneas y la primera tapaba la barra. Ahora 40 px, debajo de la barra.
- **Enemigos antes del jefe:** ya no se borran los que están en pantalla. El jefe espera a que caigan.
- **Salva Prismática y Dispersión Nuclear:** proyectiles intercambiados, también en sus fusiones (Aurora Prismática, Fisión en Cadena). El de Dispersión se desvanece durante todo el vuelo.
- **Identificadores:** `Flora` -> `Matriarca_Naturaleza`, `ArbolGuardian` -> `Corazon_Bosque`, `Hexaptero_Vengativo` -> `Hexaptero_Primigenio` (objetos, datos, textos, imágenes). Las partidas viejas pierden el registro de esos tres jefes (decisión de Tenshi).
- **Matriarca más agresiva:** pausa 1,2 -> 0,65 s, escala por fase 0,18 -> 0,28, disparo entre ataques, descansos más cortos y espaciados, ataques encadenados y proyectiles más rápidos.
- **Códice:** visibles los 5 enemigos y 3 jefes del bosque nocturno. `Gravitator` y `Phantasma` siguen ocultos: solo salen en el nivel de prueba.
- Sangrado no lo aplica ninguna mejora todavía; sus partículas están listas.
- Adornos de Habilidades apoyados en la repisa.

## 2026-12-29 (r70) - Prototipo cooperativo P2P (sin probar en juego)
- Decisión de Tenshi: dentro de este proyecto, cada jugador elige su carta, daño de ambos a la mitad.
- Validación: validadores del repositorio, `probar_red.js` (29 comprobaciones, con mensajes desordenados) y el mismo guion, salvo el corte de conexión, con la extensión P2P real entre dos páginas de Chromium y un servidor local. **No** se ha abierto el juego ni probado en teléfonos.
- **Límites conocidos:** hace falta Internet para emparejar; sin servidor TURN, algunas redes móviles no conectarán; más de 30 s sin conexión termina la partida del invitado; el invitado no recibe fragmentos de jefe; las habilidades del compañero no se dibujan (sí sus disparos); la atracción de Gravitator solo afecta al anfitrión; el nivel Tutorial no está adaptado.
- **Pendiente en juego:** consumo de datos y FPS en móvil, vida de enemigos y jefes con dos jugadores, lectura de la pantalla con dos naves, que el individual siga igual.

## 2026-12-29 (r71) - Cooperativo: se ve y se siente lo del compañero (sin probar en juego)
- Tenshi probó r70: jugable, pero faltaba ver bien al compañero. Ahora se ven su nave con luz, animaciones y rastro, sus habilidades (con sonido bajo), sus disparos con luz e impacto, y el destello y los números de sus golpes.
- Flecha de color sobre cada nave (dorado = anfitrión, celeste = invitado). Imagen provisional: `Herramientas/arte/generar_flecha_red.py`.
- Hadas y botín compartidos: misma hada en los dos, efecto para ambos; el imán del invitado atrae.
- Mensajes con reloj y colchón de 0,05 s para quitar tirones. `Protocolo` 2: los dos teléfonos necesitan esta versión.
- El invitado ve los fogonazos y la destrucción de los cañones de jefe y la estela de los jefes que vuelan.
- Objetos `Companero` y `DisparoCompanero` eliminados: los sustituyen los ecos.
- **Corrige r70:** las habilidades del compañero ya se dibujan. **Límites que siguen:** el invitado no recibe fragmentos de jefe; sin TURN; las partículas de quemadura y veneno que aplica el otro no se ven; Tutorial sin adaptar.
- Validación: validadores del repositorio, `probar_red.js` (47 comprobaciones, 40 repeticiones, relojes distintos y mensajes desordenados) y el mismo guion con la extensión P2P real en Chromium (salvo el corte). **No** se ha abierto el juego.
- **Pendiente en juego:** FPS y datos con los dos disparando mucho, lectura de la pantalla, tamaño y altura de la flecha, volumen de lo del compañero, individual sin cambios.

## 2026-12-29 (r72) — cooperativo completo y textos en sus ventanas (prueba en juego pendiente)
- **Caída:** luz que parpadea, 20 s para el rescate, espectador con botón Salir. **Desconexiones** con aviso y cuenta atrás. **Invitado:** solo guarda monedas. **Constelación** la elige el anfitrión; sin Tutorial. Reglas en Arquitectura "Cooperativo P2P".
- **Igual en los dos teléfonos:** partículas de estado (también sobre piezas de jefe), sonidos, temblores, alerta de jefe, borde de jefe y fragmentos (solo dibujo para el invitado).
- **Eliminado:** `Hab_QuemaFuego`, sus recursos `Quema_Llama_*` y los campos `QuemaTam` / `QuemaAngulo` de `FuegoVoraz`. `Hab_QuemaZona` (daño) sigue.
- **Textos:** ajuste general por datos (Arquitectura "Textos dentro de su caja"). Se salían «Matriarca de la Naturaleza» y «Enredadera Acechante» en la ficha y las celdas del Códice; la descripción de Mejoras llegaba al borde. Medidos en es/en/pt con la misma versión mayor de PIXI (v7).
- **`Protocolo` 3:** los dos teléfonos necesitan esta versión.
- **Verificado sin el juego:** `probar_red.js` (dos teléfonos simulados), el mismo guion con WebRTC real en un navegador, `probar_textos.js` y los validadores. **Falta en el juego:** todo lo visual, dos teléfonos con datos móviles y la salida como espectador.
- **Límites:** sin TURN, algunas redes móviles no conectarán. El guardado de un invitado cuya app se cierra a mitad de partida no cambia (no se escribe nada).

## 2026-12-29 (r73) — equilibrio del cooperativo, regreso a la partida y carga por cartas (prueba en juego pendiente)
- **Equilibrio:** XP y daño a la mitad con dos naves; carga de habilidad propia de cada uno. Con una sola nave en juego, valores normales.
- **Habilidad (también en individual):** 5 cartas sobre el botón, tope de carga por segundo, `CargaPorDisparo` 5 → 2. Enfriamiento Ardiente llena 3 de las 5 cartas (antes todas).
- **Regreso:** causa de que no apareciera la partida: al salir el invitado, los dos deshacían la sala y el código dejaba de existir. Ahora el anfitrión la mantiene y el invitado tiene «Volver a la partida» con sus mejoras.
- **Carta Llama amiga** (`RevivirCompanero`), menú cooperativo y sala rehechos, Habilidades desde la sala.
- **Limpieza:** la muerte durante la espera de una carta ya no resta el nivel (la carta queda pendiente). No se encontraron objetos, recursos ni variables sin uso nuevos.
- **`Protocolo` 4:** los dos teléfonos necesitan esta versión.
- **Verificado sin el juego:** `probar_red.js` (dos teléfonos simulados), el guion con WebRTC real hasta la carta de revivir, validadores, y medidas de textos y botones en es/en/pt. **Falta en el juego:** todo lo visual, el ritmo de carga y dos teléfonos con datos móviles.

## 2026-12-29 (r74) — élites en el invitado, PC, 3 fuegos y jefes más duros (prueba en juego pendiente)
- **Invitado:** no llegaban los efectos de élite, los destellos de aviso, las barras de las piezas de jefe ni el estado oculto (veía a la Enredadera y a la Raíz Dragón esperando escondidas). Todo viaja ahora. Sus bajas cuentan en el Códice.
- **Revivir:** la partida espera a quien elige cartas al levantarse. «Llama amiga» cura a quien la elige si el compañero ya está en pie (antes se perdía).
- **Habilidad:** 3 fuegos. Enfriamiento Ardiente llena 2 de 3.
- **PC:** la nave sigue al ratón, cursor oculto, Esc pausa, continúa y vuelve. **Móvil:** sin bandas negras.
- **Jefes de `BosqueNoche`:** Corazón del Bosque 14000 → 26000 de vida, ramas 1500 → 3000, menos pausa, ataques encadenados en fase 3 y `Final` con Eclipse al 15 %. Matriarca 24000 → 46000, más encadenados y `Final` al 18 %.
- **Cartas:** Fuego Voraz +25 % de daño del Lanzallamas desde el nivel 1 (`Niveles[].DanoMult`); Reacción en Cadena encadena siempre (`RetardoCadena`); Infierno Eterno hace retroceder las balas (`Niveles[3].Retroceso`).
- **Menús:** Opciones: Sonido, General, Gráficos, Tutorial, Créditos, Volver. Cooperativo pasa debajo de Comenzar.
- **`Protocolo` 5:** los dos teléfonos necesitan esta versión.
- **Verificado sin el juego:** `probar_red.js`, `probar_guiones.py`, validadores, textos en es/en/pt y franjas de pantalla en un navegador. **Falta en el juego:** tacto del ratón, ritmo de los fuegos, balance de jefes y dos teléfonos.

## 2026-12-29 (r75) — pulido del cooperativo y estudio de LAN (prueba en juego pendiente)
- **Sala:** al entrar o salir alguien se cambiaba entre dos páginas (`RedSala`/`RedLista`) con su transición, y los textos se vaciaban y reescribían en cada fotograma. Ahora es una página y una sola escritura.
- **Disparo en pausa:** el módulo seguía moviendo los disparos del compañero con la partida parada, mientras las luces ya no se actualizaban.
- **XP:** cada orbe va a la nave más cercana. **Balas:** el golpe a uno gasta la misma bala en el otro; el disparo del otro nace ya adelantado lo que tardó el mensaje.
- **Cartas:** 30 s en cooperativo. No hay votación: cada uno elige la suya (decisión r70). Si se acaba, vale la carta enfocada o una al azar.
- **Hadas:** dos por aparición, una por nave, efecto propio. **Caída y resurrección:** animación `Revivir`, inmune y quieto hasta acabar, sin doble rescate; igual con la mejora Revivir (dura unos 3,4 s, antes 1,2 s).
- **Botón de habilidad:** corona de llamas nueva (`generar_fuego_boton.py`), fuegos más altos y separados, toque circular de 84 px (`BotonHabilidad.Toque`), carga en un 20 % menos de tiempo (también en individual).
- **Partículas (análisis estático, sin medir en un móvil):** veneno, quemadura y sangrado son sprites `VFX_Estado`, 60 como mucho (24 y 42 en los niveles bajo y medio de la opción Partículas), 0,8 s de vida, creación cada 0,16 s y un solo evento de movimiento para todos. Coste acotado y ya controlado por esa opción: no se añadió otra.
- **Menús:** Créditos con cielo completo; fragmentos arriba a la izquierda en Habilidades.
- **`Protocolo` 6:** los dos teléfonos necesitan esta versión.
- **LAN con Internet:** funciona con lo que hay; los datos van directos. Con WebRTC real en un navegador y el servidor de señalización cortado a mitad de partida, el juego siguió unos 40 s hasta el fin de la prueba. **LAN sin Internet:** no se puede emparejar, y no se ha implementado. Haría falta: 1) un plugin Cordova que abra un servidor en el teléfono del anfitrión (el conocido, `cordova-plugin-websocket-server`, es de 2020); 2) permitir tráfico local sin cifrar en la app; 3) introducir la IP del anfitrión o descubrirla con otro plugin. Hay que probarlo en un APK con dos teléfonos antes de tocar el juego.
- **Verificado sin el juego:** `probar_red.js` ampliado (hadas, balas, pausa, orbes, rescate), el guion con WebRTC real, `probar_guiones.py`, `probar_textos.js` y validadores. **Falta en el juego:** todo lo visual y dos teléfonos.

## 2026-12-29 (r76) — auditoría de escalabilidad y limpieza (prueba en el teléfono pendiente)
### Borrado (286 elementos, comprobados uno a uno; estado anterior en git, r75)
- **203 variables de objeto y escena** que nadie leía: `Comportamientos.Peligro.Id`, `Stats.Salud.GolpeHabilidad` (enemigos y jefes; `Pieza.Combate.GolpeHabilidad` sigue), `Stats.Salud.GolpeFuente` (jefes), `ObjetivoY`, restos de `Picada` y de ráfagas en los dos Ojos, `VFX_Curacion.VFX.*` salvo `Tiempo`, `Temporal.Combate.Peligros.SiguienteId`, `Resultados.Progresion.MejorasElegidas` y otras del mismo tipo.
- **48 datos sin efecto:** `Capas.*.VelX` (siempre 0), `Mejoras.DB.*.Umbral` (siempre 0, salvo `InstintoSupervivencia`), `Perseguidor.GiroMax`, disparo de los Ojos.
- **28 acciones que solo escribían en esas variables y 2 eventos** sin función.
- **27 comportamientos sin uso:** Tween en 24 objetos; Flash, FlashEffect y Tween en `ProyectilesEnemigos`. **3 efectos apagados** y la extensión `FlashLayer`.
- **Archivos:** `VistaPreviaNivel_Proximamente_01.png` y `Astraflare.json.autosave` (este, solo de git; `.gitignore` nuevo). `Reacción en cadena .png` pasa a `assets/sprites/CartaMejora/CartaMejora_ReaccionCadena_01.png`.
- **Se queda a propósito:** voces `voz_*` (se cargan por nombre), 19 PNG que usan los scripts de `Herramientas/`, las dos plantillas, los campos `Descarga*` a 0 y los niveles ocultos.
### Bugs potenciales nuevos (sin corregir)
Vistos en el código que genera GDevelop; falta reproducirlos en el juego.
- **P-r76-1 (corregido en r77). El tope de invocaciones del jefe no limita.** `Bosses_Ataques` 1.7.12.2 usa la condición de variable con una suma (`Boss.Invocar.Vivos + ...Tamano`) y GDevelop la lee como 0. Impacto: puede haber más enemigos que `MaxVivos`. Arreglo: «Comparar dos números».
- **P-r76-2 (corregido en r77). La capa de efectos no sigue la cámara lenta.** `Sistema_EstadosGame` 2.11 usa `Efectos_VFX` sin comillas y GDevelop recibe un nombre vacío. Arreglo: `"Efectos_VFX"`.
- **P-r76-3 (corregido en r77, salvo la textura sin nombre). Avisos al jugar:** falta la fuente `8BitOperatorPlus8Regular.fnt` en dos variantes de `PanelSpriteContinuousBar`, un Tween recibe la curva `0`, y se pide una textura sin nombre. Origen de los dos últimos sin localizar.
- **Nota:** los atajos D1–D6 de la sección 3 ya no describen el juego. Hoy el menú de prueba se abre con 10 toques (`Escenario.Debug.ToquesMin`) y saldría en la versión publicada.
### Mejoras técnicas recomendadas (sin aplicar, por prioridad)
1. **Memoria:** reducir `Hexaptero_Primigenio`, `Corazon_Bosque` y `CartaMejora`; a la larga, una escena por constelación. Cifras en Arquitectura «Coste de añadir contenido».
2. **Un validador de contenido:** un enemigo, jefe o mejora toca objeto, DB, enlace, grupos, tres idiomas y Códice, y nada avisa si falta algo.
3. **Mejoras y fusiones en un solo sitio:** hoy están en `Mejoras.DB`/`Fusiones` (Game) y en `Datos.Bestiario.Lista` (global).
4. **Ataques de jefe en la DB:** hoy viven en variables del objeto (`Stats.Ataques`); los de enemigos, en la DB.
5. **Niveles que heredan:** Bosque/Tutorial/Abismo y BosqueNoche/TestNoche repiten unos 17 KB de datos.
6. **Helpers de daño como funciones** en lugar de Link, para no copiar eventos.
7. **Partir al tocarlos:** `Bosses_Ataques` (255 eventos), `Jugador_HabilidadesMejoras` (238), `Combate_Generador` (199).
8. **Archivar** las rondas antiguas de estos documentos (133 KB y 103 KB).
### Comprobado
- Los 7 validadores y pruebas de `Herramientas/`: OK. Referencias rotas nuevas: 0. Recursos que faltan: 0.
- Exportado con GDevelop 5.7.290 (r75 y r76, mismos avisos) y jugado de forma automática, con vida del jugador forzada y jefes debilitados: todas las páginas del menú, Bosque y Bosque Hexa hasta la victoria, los dos niveles de prueba, Lanzallamas y Esfera de Fuego. 0 excepciones.
- El coste por fotograma en ese entorno no cambió: la limpieza ordena, no acelera de forma medible.
- **Falta:** teléfono real, aspecto visual y dos teléfonos en cooperativo.

## 2026-12-29 (r77) — cooperativo, mejoras por datos y validador (prueba en dos teléfonos pendiente)
### Cooperativo (`Protocolo` 7: los dos teléfonos necesitan esta versión)
- **Derrota y resurrección:** `Dead` → luz parpadeante (`Caido`, animación nueva del Jugador) → `Dead` al revés, quieto e inmune. El último fotograma original son solo chispas: la luz añade encima la estrella del fotograma 9. Arte por script: `generar_jugador_caido.py`.
- **Congelación temporal:** frena enemigos, jefe y balas en los dos teléfonos, la elija quien la elija.
- **Botón de habilidad:** transparente en los dos teléfonos si cualquiera de las dos naves está encima.
- **Cinemáticas:** entrada y muerte de jefe y salida de victoria con las dos naves lado a lado.
### Corregido (causa vista en el código generado; sin reproducir antes en un teléfono)
- P-r76-1 (tope de invocaciones) y P-r76-2 (capa de efectos).
- **Curva `0`:** `VariableString()` solo lee variables de escena y las curvas están en globales. Ventanas y mapa saltaban sin animarse; ahora usan `GlobalVariableString()`.
- **Jefe pegado al borde izquierdo en ataques de disparo:** `Bosses_Ataques` 1.8.6 usaba el operador `*=`, que no existe; GDevelop lo cambiaba por `=` y la dirección quedaba en -1. Ahora `*`.
- **«O» con ramas sin el objeto:** joystick (`Jugador_Control` 1.7) y `Enemigo_Dorado`.
### Orden
- Daño e inicio de enemigos como funciones: fuera `Combate_DanoPreparar` y `Combate_DanoLimpiar`. Código de `Game`: 18,4 → 11,6 MB.
- Mejoras y fusiones en `Datos.Mejoras`; Códice automático. Con esto quedan hechos los puntos 2, 3 y 6 de la lista de r76.
### Comprobado
- Exportado con GDevelop 5.7.290. Partidas con azar fijo, r76 frente a daño y mejoras nuevos: mismos resultados en cada muestra (Bosque y Bosque Hexa, con y sin mejoras).
- Dos partidas conectadas en navegador (red simulada): derrota, rescate, congelación, botón, jefe y victoria.
- El validador, con un proyecto estropeado a propósito, detecta cada olvido. Pruebas de red, guardado, guiones y textos: OK.
- **Falta:** dos teléfonos reales, cómo se ven la luz y las ventanas animadas, y el balance de los jefes que invocan (ahora con tope) y del que se quedaba en el borde.
### Visto y no tocado
- En individual, `Efectos_Cinematicas` 1.6.7 coloca la nave de golpe en vez de deslizarla.
- Sigue el aviso «textura sin nombre»: viene de objetos vacíos de extensiones y no afecta al juego.

## 2026-12-29 (r78) — cooperativo más claro y memoria de imágenes (prueba en dos teléfonos pendiente)
### Cooperativo (`Protocolo` 8: los dos teléfonos necesitan esta versión)
- **Diálogos para los dos,** con 15 s por frase y espera hasta que ambos lean. Cuenta atrás común con las cartas: `Sistema_Limite`.
- **El invitado sabe qué pasa:** ve entrada, muerte de jefe y fragmento con el mismo encuadre y HUD, y un aviso según la situación.
- **Entrada:** llega un avatar, se divide en dos y hablan (`Bosque_Inicio_Coop`).
- **Caído:** mejoras pequeñas y transparentes, sin efecto de curación, sin recoger ni atacar. Antes, esferas y hojas se volvían a crear y seguían atacando.
- **Recolocación:** solo la nave que está donde va el jefe. En la victoria salen desde donde están. También en individual, donde antes la nave se movía de golpe.
### Otras mejoras
- **Corte breve al caer:** si el anfitrión caía mientras el compañero reconectaba, la partida acababa en derrota (reproducido con dos juegos conectados). Ahora queda caído y lo pueden rescatar.
- **Nave invisible en cinemáticas:** un golpe justo antes dejaba la nave parpadeando toda la escena, y al compañero podía llegarle oculta (reproducido).
- **Memoria de imágenes** en partida: 227 → 106 MB.
- `validar_contenido.py` revisa los diálogos; `probar_red.js` prueba el diálogo común.
### Comprobado
- Exportado con GDevelop 5.7.290. Dos juegos conectados en navegador (red simulada): entrada, diálogo, límite de tiempo, dos jefes, caída y rescate de cada uno, fragmento con el anfitrión caído, corte y victoria.
- Individual, Bosque con azar fijo y sin jefe: mismos resultados que r77. 254 medidas y 6 fotos de los objetos reducidos, y el Códice: idénticos.
- **Falta:** dos teléfonos reales y medir la memoria en uno.
### Mejoras propuestas (sin aplicar)
1. Cargar jefes y fondos solo del nivel elegido: siguiente recorte grande de memoria.
2. Icono propio para `JugadorDoble`.
3. Diálogos cooperativos antes y después de cada jefe (solo datos: campo `Coop`).
4. Quitar el menú de prueba de 10 toques antes de publicar.

## 2026-12-29 (r79) — arreglos de reconexión, música, marcas y sala (prueba en teléfono pendiente)

- **Reconexión:** el anfitrión se detiene con «Reconectando invitado...» mientras el invitado elige sus niveles pendientes. Antes seguía jugando a propósito (`alcanza`, r73). Reproducido y corregido en navegador con 1 y 3 niveles pendientes. `Protocolo` 9: los dos teléfonos necesitan esta versión.
- **Bug potencial (causa no demostrada): música callada al volver al menú.** No se reprodujo en navegador, ni en la r77 ni en la r78. Medida: música por Web Audio y vigilante que comprueba que la pista avanza (4 fallos provocados, los 4 recuperados). Para confirmarlo falta repetir la primera victoria y el primer fragmento en el teléfono.
- **Música del teléfono:** requiere prueba en Android; en navegador no se puede comprobar el foco de audio.
- **Cosecha de Guerra (corregido):** `Combate_Enemigos` creaba `Moneda` sin poner la animación `EsenciaGuerra` (el campo `Animacion` de la DB no se leía): caía, pero con aspecto de moneda. Comprobado: cae y da carga.
- **Marcas:** 6 animaciones pasan de `ProyectilesEnemigos` a `MarcasProyectil`. Comprobado contra la r77: mismas 8 marcas en posición, tamaño y golpe, y combate determinista idéntico en Bosque y BosqueNoche. La memoria de imágenes no cambia: es orden, no ahorro.
- **Lanzallamas (balance pendiente):** Fuego Voraz nv1-3: cono +25 → +30 %, onda 50 → 150 %, quemadura 15 → 30 %; explosión nv3 150 → 250. Infierno Eterno: cono +50 %, onda 60 → 200 %, quemadura 20 → 40 %, explosión 220 → 350. Textos actualizados en es, en y pt.
- **Otros:** bordes con estrellas, ventanas de la sala, mejoras propias al 65 %, barra de vida debajo, 7 diálogos del Bosque con el doble, opción «Mi música».

## 2026-12-30 (r80) — Caverna Prismática, Marca, Quiste y pesos (prueba en teléfono pendiente)
- `Protocolo` 10: los dos teléfonos necesitan esta versión.
- **Corregido:** `' Carril_Marca'` con un espacio delante en la DB de proyectiles rompía la referencia a su animación.
- **Balance:** Semilla Blindada recibe 25 % cerrada y 60 % abriéndose. Onda solar de Fuego Voraz 150 → 100 %. Hojas de Tártaro: sin destruir balas; Sangrado con daño base 5 (cada 3 cortes, la herida revienta).
- **Probabilidades** (calculadas con los datos, hueco de su categoría): al inicio todas las habilidades 10 % y las pasivas 9 %. Con Esferas a nivel 1 / 2: 16 / 21 % (antes 24 / 27 %).
### Comprobado (juego exportado en navegador, con objetivos colocados a mano)
- Seis enemigos: ciclo completo, daño, muerte, botín y nivel de pruebas entero.
- Marca: +25 % exacto; pasa a otro 0,5 s después de morir; 5 s de espera si sale vivo; una sola marca.
- Quiste: ráfaga, muerte por contacto, vuelta a los 10 s y a los 8 s, explosión de nivel 3, las dos fusiones elegidas con toques en la carta. Contra el Tronco Aeronáutico: primero la pieza, luego el jefe.
- Cooperativo con dos juegos y red simulada: Quiste 17,5 → 8,75 y Ojo de Magma 93,8 → 46,9, explosión 50 → 25 (mitad, una sola vez, en los dos papeles); marca, quemadura, muerte y vuelta en los dos.
- Validadores, guardado, textos, guiones y red: OK.
### Falta
- Dos teléfonos reales, rendimiento en Android y balance jugando partidas normales.
- Las balas que perforan pueden golpear varios segmentos del Ciempiés: vigilar el daño.

## 2026-12-30 (r81) — pulido de la r80 (prueba en teléfono pendiente)
- **Corregido (reproducido en vista previa simulada):** el aviso de contenido pedía datos para `Ciempies_Segmento`. Es un tramo del Ciempiés, no un enemigo propio; `validar_contenido.py` hace ahora la misma comprobación.
- **Quiste:** barra de vida por nivel (antes moría al primer contacto) y medio segundo de protección tras cada golpe. Cambia de lado solo si el objetivo está claramente al otro.
- **Munición del Quiste:** cometa más grande, con luz, 95 % de opacidad; se borra al salir de pantalla.
- **Limpieza:** la marca usa un recorrido por clase en vez de dos; fuera el campo `Modo` y el borrado manual de la luz. Sin variables, animaciones ni imágenes nuevas sin uso.
- **Comprobado (navegador):** vida en los niveles 1, 3, 4 y 5 y subida de nivel con el Quiste herido; marca, Ojo de Magma y pieza de jefe; los seis enemigos y el nivel de pruebas hasta el jefe; cooperativo simulado con caída y rescate, barra en los dos lados y explosión a la mitad. La torreta y la marca suman unos 0,4 ms por fotograma en PC, sin contar el dibujo.
- **Falta:** teléfono real y balance de la vida del Quiste.

## 2026-12-30 (r82) — escudo biológico, fusiones únicas, esquiva y ataques cambiados (prueba en teléfono pendiente)
- **Adaptación Biológica:** ya no es resistencia por golpe. Escudo del 15 / 20 / 25 % de la vida máxima; espera 6 / 5 / 4 s y se llena en 6 / 5 / 4 s. Motivo: con 1000 de vida y golpes habituales de 100 a 200, cada nivel para cerca de un golpe (150 / 200 / 250); quien recibe golpes seguidos no lo recarga, así que no equivale a una reducción fija.
- **Ataques:** `Raiz_*` y `Carril_*` intercambian dibujos y tiempos (golpe y marca). El Corazón del Bosque («Árbol Guardián» en las rondas antiguas) usa raíces; el Brote, anillos en los carriles y raíces en el ataque apuntado.
- **Fallo evitado:** al cambiar los dibujos, el muro del Corazón del Bosque habría quedado casi invisible 1,8 s mientras dañaba. Tiene su propia animación.
- **Fusiones:** una carta solo sirve para una fusión, como base o como catalizador. Antes el catalizador compartido permitía Festín de Plaga y Soles Radiactivos a la vez. La carta de fusión lo avisa y, con dos listas, se elige entre ambas.
- **Quiste:** esquiva enemigos y jefes, no disparos. Movimiento con tope de velocidad: de 48 a 13 px por fotograma como máximo. Con unos 30 hexápteros cayendo durante 60 s, de 9 y 11 golpes sin esquiva a 6 y 6 con ella (muestra pequeña).
- **Interpretación:** «debe intentar recibir daño pero no siempre podrá hacerlo» se tomó como «intentar no recibirlo». Deja pasar los disparos hacia él, pero no los busca.
- **Comprobado (navegador):** escudo en los tres niveles, corte de la recarga, sobrante a la vida, curación aparte, subir de nivel, muerte y resurrección; cooperativo simulado con escudos independientes, caída y rescate; fusiones con base y con catalizador compartidos; ataques de los dos jefes; Bosque, Bosque Hexa: Eclipse, Cueva y Test Caverna 80 s con todas las mejoras a la vez, sin excepciones, valores rotos ni objetos acumulados.
- **Solo estático:** recuperar el escudo tras una reconexión.
- **Falta:** teléfono real, dos teléfonos y balance.

## 2026-12-31 (r83) — rebalance del Bosque Hexa: Eclipse, números flotantes y embestidas (prueba en teléfono pendiente)
### Auditoría (partidas de un jugador automático en navegador, semilla fija)
- **Saturación:** la causa principal era `Espora` sin vida útil: cada Hongo mantenía unas 25 en pantalla. Con Semilleros y élites, hasta 61 proyectiles en oleada y 59 s con 20 o más en un solo tier.
- **Economía:** el élite garantizado por tiempo seguía saliendo mientras no se cumplían las bajas del tier: 29 en un tier con jugador débil. Las partidas largas llegaban al tope de 18 mesas de cartas. La probabilidad real es 65 % (× Suerte), no 60 %: no se toca.
- **Curva:** a la vez injusta para un jugador medio y trivial para uno fuerte (2 o 3 enemigos en pantalla desde 1350 m).
- El Bosque normal ya alterna subidas y bajadas; la noche conserva esa forma y sus umbrales.
### Cambios
- `Tiers` de BosqueNoche: resistencia por categoría, presupuesto, élites, proyectiles y mínimo de enemigos. En los picos (7, 9, 11, 12, 14) aparecen más rápido con un tope de enemigos menor. Bajas necesarias: tier 12, 26 → 22; tier 14, 28 → 24. Tiers 0 y 1 igual en vida y daño.
- Semilla Blindada: 3 → 2 ráfagas, cadencia 0,6 → 0,9 s, cerrada recibe 25 → 35 %. Hongo Mortero: anillo de 8 → 6, espora con 1,6 s de vida, espera 1,6 → 2,4 s.
- Hexáptero Primigenio: rutas `Picado`, `PicadoDoble` y `PicadoTriple` (nueva) más rápidas; cada `VueloDepredador` termina en embestida; más peso y menos pausa.
- Marca y Ojo de Magma: pieza de jefe, luego jefe, luego enemigos.
- Números flotantes de daño recibido (jugador y Quiste), del escudo y propios del Quiste. Todos se ven por encima de la oscuridad.
- **Corregido:** el número del daño a una pieza de jefe heredaba el identificador de otra entrada de la cola y podía sumarse al de otro enemigo.
- **Corregido (reproducido):** al recibir un golpe la Enredadera se encogía a la mitad y la raíz quedaba cortada dentro de la pantalla. La RaizDragon se borraba con unos 60 px dentro.
### Comprobado (navegador)
- Partidas completas con jugador medio y fuerte: 14 élites, 9 y 6 mesas; máximo 28 y 15 proyectiles en oleadas, 2 y 0 s con 20 o más.
- Débil hasta el primer jefe; medio y fuerte desde 720, 860 y 1350 m. Bosque normal con jugador medio hasta 774 m.
- Marca contra el Brote: 25 s en piezas y al jefe al romperse, con enemigos en pantalla. Hexáptero, 40 s por fase: 5, 6 y 13 embestidas.
- Sala: casilla oculta durante la transición y código leído al conectar. Cooperativo con dos juegos y red simulada a 1640 m: mismos enemigos y élites en los dos. Coste por fotograma: 1,8 → 1,9 ms de mediana.
- Validadores, guardado, textos, guiones, red y vista previa simulada: OK.
### Falta
- Teléfono real, dos teléfonos y balance con jugadores reales: el jugador automático esquiva mal, no puede morir y sus jefes se acortan.
- **Pendiente:** jefes con muchos proyectiles (hasta 112 un instante en el primero y 47 a 67 en el segundo). No se tocó su balance.
### Mejoras propuestas (sin aplicar)
1. Comprobar el botón Atrás de Android en todas las pantallas (hoy solo se escucha `Escape` en dos sitios); 2. «Qué te derrotó» en resultados; 3. opción de números flotantes y destellos; 4. brillo de proyectiles enemigos; 5. cuenta atrás al reanudar; 6. quitar el menú de prueba; 7. cargar solo el nivel elegido.

## 2026-12-31 (r84) — Carta de amor, «Te derrotó», opciones, objetivos repartidos y orden general (prueba en teléfono pendiente)
### Cambios (`Protocolo` 11: los dos teléfonos necesitan esta versión)
- Carta de amor: colectable de élites (40 % × Suerte, tope 18 por partida) y carta instantánea; ojos rojos, rayo de 7,5 s y canción propia de 8 s. Melodía y letra originales: no usa la de «California».
- Resultados de Derrota: «Te derrotó: <nombre>». Opciones para ocultar números y textos flotantes.
- Marca y Esferas Ígneas: los dos jugadores eligen objetivos distintos mientras se pueda.
- Unas 900 variables sueltas en carpetas; daño recibido, reducción y escudos en una sola tabla. Recetas en Arquitectura "(r84)".
### Comprobado (juego exportado en navegador)
- La canción y el rayo acaban a la vez (8,01 s), también tras una pausa y con la música a 0; dos seguidas esperan turno; morir a mitad corta los dos.
- El rayo daña con fuente `Proyeccion`; un escudo opcional de prueba en un enemigo se gasta antes que la vida.
- Con las opciones apagadas no se crea ningún texto. Sin aviso rojo en la vista previa. Todos los validadores y pruebas en OK.
- Misma semilla que en la r83: partida idéntica antes de añadir la carta. Con ella cambia el azar al morir un élite.
### Falta
- Teléfono: oír la canción (no se ha escuchado, solo medido), rendimiento del rayo, y dos teléfonos reales para los objetivos repartidos.
- Balance del rayo (100 de daño por segundo) y si el 40 % por élite cansa: con muchos élites la canción sonará a menudo. Se baja con `Chance` o `MaxPorPartida`.

## 2026-12-31 (r85) — Carta de amor solo de élites, Primigenio con embestidas seguidas, más vida de noche y cañón del Quiste (prueba en teléfono pendiente)
- **Decisiones de Tenshi:** la Carta de amor no es una mejora; un élite suelta un objeto u otro, nunca los dos; al proyectarse no se dispara. Valores suyos puestos en GDevelop y conservados: carta al 20 %, 20 tableros por partida.
- **Canción:** nueva, balada de rock retro ternaria en Do mayor, 8,4 s, melodía y letra propias. No es una copia de «California». Medida, no escuchada.
- **Bosque Hexa: Eclipse:** `MultiplicadorVida` por tramo 1,3 / 1,8 / 2,3 / 3 / 2,7 y, tras el Primigenio, 4,4 / 5,6 / 7,4 / 5,8 / 8,6 / 7 / 9,4 / 12 / 9 / 13 / 11 (antes 2,8 a 5,8). `KillsRequeridas` baja cerca de un 20 % desde el tramo 5: sin eso, más vida alargaba el tramo en vez de hacerlo más duro. Los jefes conservan su vida.
- **Primigenio:** rutas un 40 % más rápidas, embestidas un 12 %, menos pausa; tras dos ataques encadena `Frenesi` y descansa 2,4 s. Jugador automático: recorre unos 600 px/s (antes 410) y embiste casi el doble; un esquivador simple no recibe más golpes que antes.
- **Problemas de lo añadido, corregidos:** el rayo no crecía con el arma y habría sido peor que disparar en partidas avanzadas; el aviso de carril casi no se veía de noche; el brillo de los cañones del Quiste salía cortado.
- **Comprobado simulando:** 99 élites, 21 % carta y 65 % tablero, nunca dos; 0 disparos del arma durante el rayo; canción y rayo acaban juntos, también tras pausa y sin sonido; con el Lanzallamas activo la carta espera. `Protocolo` 12: los dos teléfonos necesitan esta versión.
- **Falta en el teléfono:** oír la canción, dureza real del nivel y del Primigenio, cooperativo.

## 2027-01-01 (r86) — Botón de habilidad sin carga y continuar partida (prueba en teléfono pendiente)
- **Hecho:** tocar la habilidad sin carga suena, crece, tiembla y se pone roja; «Continuar partida» en el menú tras cerrar el juego. Recetas en Arquitectura "(r86)".
- **Comprobado en el juego exportado, recargando la página:** tramo 0, 1 y 5, carta pendiente con mesa de cartas y jefe nocturno a medias. Distancia, nivel, mejoras, bonos, monedas, vida, energía y arma iguales antes y después. Al morir se borra. Diez guardados rotos o antiguos se ignoran. Validadores, guardado, guiones, red y textos: OK.
- **Límites aceptados:** una sola partida guardada (pausar otra la sustituye); «Salir al menú» desde la pausa también la conserva; cerrar el juego justo antes de morir permite volver a la última pausa.
- **Análisis de contenido (sin cambios):** no pasar sistemas a extensiones; enemigos por comportamientos de datos; paquetes de contenido instalados con script; cargar solo el nivel elegido antes de llenar los `Proximamente`. Imágenes de `Game`, calculadas: 111 MB, unos 60 de niveles y jefes concretos.
- **Falta en el teléfono:** cerrar desde recientes y minimizar, tacto del botón, memoria real.

## 2027-01-01 (r87) — Imágenes por nivel, enemigos por datos y paquetes (prueba en teléfono pendiente)
- **Hecho:** cada nivel carga solo sus imágenes; los comportamientos de enemigo actúan sobre grupos; enemigo sin eventos (`IA_Compuesto`); instalador de paquetes con ejemplo. Recetas en Arquitectura "(r87)" y `Paquetes.md`.
- **Comprobado en el juego exportado:** todos los niveles con tramos y jefes, sin objetos sin imagen; reintentar, volver al menú y continuar partida. Con la misma semilla, posiciones, estados, vida y proyectiles de los enemigos son idénticos antes y después del cambio a grupos (9 casos). Paquete de ejemplo instalado en una copia y jugado; cuatro enemigos copiados de otros se comportan como su base. Validadores, guardado, guiones, red y textos: OK.
- **Decisiones:** el paquete de ejemplo no está instalado en el juego. `Protocolo` sigue en 12 (los mensajes no cambian).
- **Límites:** un comportamiento o ataque nuevo aún necesita eventos. Mods instalados por jugadores: después de publicar.
- **Falta:** teléfono real (memoria, tiempo de entrada a un nivel), vista previa desde GDevelop y cooperativo con dos teléfonos.

## 2027-01-01 (r88) — Jefes por primitivas, calidad automática y mods de jugadores (prueba en teléfono pendiente)
- **Hecho:** ningún jefe tiene ataques con eventos propios; calidad automática; mods que el jugador crea e instala. Recetas en Arquitectura "(r88)" y `Mods.md`.
- **Bug confirmado y corregido:** un enemigo basado en `Enemigo_Plantilla` (r87) no terminaba de morir y bloqueaba la entrada del jefe. Causa: le faltaba `Comportamientos.Animaciones.SufijoMuerte`, que se leía como "0" y `Combate_Enemigos` 1.4.6 pedía la animación "Dead0". Le faltaban otras tres variables comunes. No afectaba al juego normal: ningún nivel lo usaba. El validador ya lo detecta.
- **Comprobado en el juego exportado:** los 5 jefes, misma secuencia y posiciones antes y después de agrupar primitivas (unos 2.400 fotogramas cada uno); calidad automática a 30 y 60 FPS simulados; 14 archivos de mod malos rechazados; mod hecho con el creador (enemigo a medida, enemigo reforzado, jefe y nivel) jugado hasta la victoria; niveles normales intactos después. Validadores, guardado, partida en curso, guiones, red, textos e imágenes: OK.
- **Medido (PC, sin dibujar):** la lógica se reparte entre muchos sistemas, sin un culpable único. En el teléfono el límite probable es el dibujo: unas 36 luces aditivas, desenfoque del fondo y filtro CRT. Sin medir en un teléfono.
- **Límites:** ver `Mods.md`. Compartir mods desde dentro del juego exigiría servidor y moderación.
- **Falta:** teléfono real (elegir archivo, reinicio desde la app, FPS) y cooperativo con mods en dos teléfonos.

## 2027-01-01 (r89) — Expansión de mundos, etapas A y B (prueba en teléfono pendiente)
- **Hecho:** propuesta en `Expansion.md`; botones de prueba por criatura; ajustes de Polilla, Sifón y `Amenaza` de la Caverna.
- **Comprobado (juego exportado en navegador):** los seis enemigos aparecen solos, atacan y mueren; balas vivas de media entre 0,3 y 5,9. Validadores sin errores.
- **Falta:** teléfono; decidir cuándo se publica la Caverna.
- **Etapas C y D (2027-01-01):** Cangrejo de Cuarzo Colosal y Coloso Geódico. Comprobado en navegador: los 12 ataques uno a uno, pelea completa de tres fases y derrota de cada uno (balas vivas: media 17 y 10, máximo 75 y 32). El Primigenio se mueve y dispara igual que antes del cambio (traza idéntica de 2530 fotogramas). Falta: teléfono, cooperativo y equilibrio real de vida.
- **Etapa E (2027-01-01):** Mundo Elemental en `TestElemental`. Comprobado en navegador: seis enemigos uno a uno (normal y élite, atacan y mueren), 12 ataques de jefe uno a uno, dos peleas completas con derrota (balas vivas: media 22 y 11, máximo 73 y 35), erupciones y corrientes en partida. Coste por fotograma 9 % mayor que el Bosque en la misma medición. Falta: teléfono, cooperativo y equilibrio real de vida.
- **Etapa F (2027-01-01):** Mundo Psíquico en `TestPsiquico`. Comprobado en navegador: seis enemigos uno a uno (normal y élite), copias y nodos, 12 ataques de jefe y dos peleas completas con derrota (balas vivas: media 16 y 16, máximo 54 y 44), anclas y portales en partida. Coste por fotograma en el tramo de élites con todo al máximo: 20 % más que el Bosque en la misma medición; vigilar en teléfono. Corregido antes de publicar: proyectiles de las etapas C, D y E que perseguían al jugador por un `Giro` mal puesto. Falta: teléfono, cooperativo y equilibrio.
- **Etapa G (2027-01-01):** Cielo I en `TestCielo1` y Cielo II en `TestCielo2`. Comprobado en navegador: doce enemigos uno a uno (normal y élite, atacan y mueren), 24 ataques de jefe y cuatro peleas completas con derrota (balas vivas: media 9, 7, 6 y 23; máximo 43, 26, 61 y 79), los cinco peligros en partida. Coste por fotograma en élites con todo al máximo: Cielo I 8 % más que el Bosque; Cielo II 48 % más (sobre todo partículas de estado sobre el dragón y luces): vigilar en teléfono antes de publicarlo. Falta: teléfono, cooperativo y equilibrio.
- **Repaso final (2027-01-01):** guardado, guiones de jefe, red simulada, textos, mods, partida completa y carga de imágenes sin errores. Los enemigos y jefes elementales se repitieron tras corregir `Giro`. El aviso de contenido de la vista previa ya no señala copias, piezas ni moldes de mods.

## 2027-01-01 (r90) — Rework de jefes de la Caverna, fuego y Mods (prueba en teléfono pendiente)
- **Hecho:** primitiva `Coreografia`, `Tramos`, nodos y `Marcha`; Cangrejo (9 ataques) y Coloso (7) rehechos; `Elemento`/`Fisico` en balas; pantalla de Mods nueva; `validar_coreografias.py`. Detalle: `ReworkJefes.md` y `Arquitectura.md` «(r90)».
- **Mods:** la pantalla ocupa el mismo rectángulo que el juego, la letra crece con él, y el título y los botones quedan fijos mientras la lista se desplaza. El texto fuera de pantalla que vio Tenshi **no se pudo reproducir** en navegador con la versión anterior: falta confirmar en su equipo.
- **Jugado en navegador de PC (exportado):** los 16 ataques, las dos peleas enteras con muerte, Cangrejo sin pinzas, los dos jefes con dos partidas reales conectadas por una red simulada, daño de 10 tipos de bala, Mods en 320, 360, 412 y 1280 px en español y portugués, y las pruebas del repositorio.
- **Sin probar:** teléfono, red real entre dos teléfonos, y dificultad con una persona.
- **Pendiente:** arte definitivo (`ReworkJefes.md`, 6); los ocho jefes de Elemental, Psíquico y Cielos repiten el vaivén común y pueden pasar a `Coreografia`.

## 2027-01-02 (r91) — Mundo Elemental rediseñado y herramientas ordenadas (prueba en teléfono pendiente)
- **Hecho:** Salamandra y Medusa Magmática pasan de enemigos a ayudas; seis enemigos nuevos con élite; cinco sinergias por datos; Titán y Arconte rehechos por coreografías; `Herramientas/` por carpetas. Recetas en Arquitectura «(r91)», fichas en `Expansion.md` y `ReworkJefes.md` 7.
- **Bug confirmado y corregido:** toda bala enemiga se dibujaba un fotograma con la primera animación de su objeto. Lugar: `Combate_ProyectilesEnemigos`, creación desde la cola (la animación se ponía en el fotograma siguiente, con `Listo`). Reproducido en el juego exportado: 63 casos en 30 s; 0 tras el cambio.
- **Jugado en navegador de PC (exportado):** tramos del nivel, las cinco sinergias (y que no saltan antes de su tramo), las dos ayudas, cada ataque de los jefes por fase, dos peleas completas con muerte, los dos jefes con dos partidas y red simulada, guardado, mods, carga de imágenes y partida entera hasta Victoria. Prueba nueva: `probar_elemental.js`.
- **Medido:** balas vivas de media 6,5 (Titán) y 9,8 (Arconte), máximo 41; lógica del fotograma entre 2,4 y 3,3 ms de media en PC.
- **Cambio de contenido:** el nivel elemental ya no tiene daño de fuego ni erupciones; la inmunidad al fuego del protagonista sigue funcionando, pero ninguna bala la usa ahora en este mundo.
- **Sin probar:** teléfono, red real, ayudas en cooperativo con dos personas y dificultad con una persona. El piloto automático recibe entre 1,5 y 10,5 golpes por minuto según jefe y fase.
- **Ya fallaban antes de ordenar las carpetas:** `generar_brote_muerte_sin_piezas.py`, `generar_sprites_ambiente.py` y `generar_vista_bosque.py` buscan dibujos originales que se movieron o borraron en rondas anteriores.
