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
- **Notas antiguas aún abiertas (r92: movidas, no revisadas):** bugs potenciales y mejoras sin aplicar de r76, y mejoras propuestas de r78 y r83, en `Historial/2026-12.md`.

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
- **Ya fallaban antes de ordenar las carpetas (retirados en r93):** `generar_brote_muerte_sin_piezas.py`, `generar_sprites_ambiente.py` y `generar_vista_bosque.py` buscan dibujos originales que se movieron o borraron en rondas anteriores.
## 2027-01-02 (r92) — Todo el proyecto ordenado y sistema de Espíritus (prueba en GDevelop y teléfono pendiente)
- **Espíritus:** el sistema de hadas pasa a `Espiritu` (objeto, datos, nivel, red). Cada nivel elige su criatura con `Espiritus {variante: peso}`. Las variantes `Cadencia` y `Regeneracion` ahora son `HadaCadencia` y `HadaRegeneracion`. `Protocolo` 13.
- **Carpetas:** objetos, eventos externos, `assets/sprites`, `assets/sfx` y documentos; 1290 archivos cambian de sitio, ninguno borrado. Los nombres de recurso no cambian.
- **Eventos:** sin eventos sueltos en la raíz de las hojas, numeración corrida y cuatro módulos JS en hojas propias (`Modulo_*`).
- **Comprobado:** el código generado antes y después es el mismo línea a línea, salvo los nombres nuevos y el orden alfabético dentro de los grupos. Pasan los validadores, guardado, guiones, red simulada, partida, mods, imágenes por nivel, proyección, sinergias, criatura por nivel (`probar_espiritus.js`) y vista previa; ningún recurso apunta a un archivo que falte.
- **Generadores de arte:** ejecutados en una copia con las rutas nuevas; los cuatro que ya fallaban antes de r92 siguen igual (`generar_brote_muerte_sin_piezas`, `generar_fuego_ondas` sin argumento, `generar_sprites_ambiente`, `generar_vista_bosque`).
- **Falta:** abrirlo en GDevelop y jugar en teléfono; cooperativo con red real.

## 2027-01-02 (r93) — Rework de calidad del Mundo Elemental y mods (prueba en GDevelop y teléfono pendiente)
- **Decisión de Tenshi:** propuesta aprobada entera (`ReworkJefes.md` 7). El nivel `TestElemental` sigue oculto.
- **Hecho:** seis enemigos, Titán y Arconte rehechos; tres maniobras en lugar de las cinco reglas entre balas; Espíritus con entrada, nado, permanencia y salida por datos; una sola lista de campos para juego, creador y validadores; mods con balas, coreografías, enemigos por pasos, maniobras y jefe a medida; creador con editor de pasos, vista previa y tres ejemplos. Detalle en Arquitectura «(r93)», `Expansion.md` y `Mods.md`. `Protocolo` 14.
- **Retirado (lista aprobada):** siete generadores de arte sin uso o que ya no funcionaban (`generar_hada`, `generar_hada_regen`, `generar_dorado`, `generar_sprites_ambiente`, `generar_vista_bosque`, `generar_brote_muerte_sin_piezas`, `generar_placeholders_bosque`), `mover_variables.py`, las cinco reglas de sinergia y los ataques y balas que solo usaban las versiones anteriores. Todo sigue en git. El mapa de variables de r84 está en `Historial/`.
- **Jugado en navegador de PC (exportado):** las tres maniobras, las cuatro variantes de Espíritu, los dos jefes en sus tres fases, los dos jefes con dos partidas y red simulada, los tres ejemplos de mod, doce archivos de mod que deben rechazarse, mods anteriores, partida en curso, proyección, carga de imágenes por nivel y vista previa. También pasan red, textos, guardado y guiones, que se prueban sin abrir el juego.
- **Medido:** los dos jefes cuestan menos por fotograma que los de la Caverna (tabla en `ReworkJefes.md` 7).
- **Corregido en las pruebas del repositorio:** `probar_red.js` cargaba los módulos en orden alfabético y fallaba con los nuevos; ahora sigue el orden del juego.
- **Límite conocido:** en cooperativo, el invitado ve los saltos más rápidos del jefe con una fracción de segundo de retraso (visto en la red simulada).
- **Sin probar:** abrirlo en GDevelop, teléfono, red real y dificultad con una persona. Instalar un mod desde el selector de archivos de Android.
- **Pendiente:** arte definitivo y música propia de los dos jefes.

## 2027-01-02 (r94) — Nivel Cueva Cristalina publicado (prueba en GDevelop y teléfono pendiente)
- Nivel de 12 tramos, mapa recolocado (Cueva a la izquierda, Eclipse a la derecha) y fondos propios. Detalle en Arquitectura y Expansion.
- Probado con piloto automático en navegador: sin mejoras llega más lejos que en el Bosque y recibe menos golpes; muy mejorado derrota a los dos jefes. El piloto es torpe: sirve para comparar, no para fijar la dificultad.
- Sin probar: dificultad con una persona, rendimiento en teléfono, cooperativo jugando la Cueva (la prueba de red simulada pasa, pero usa el Bosque).
- Decidido por Tenshi (2027-01-02): los jefes son Cangrejo y luego Coloso; Vespera no existe en el proyecto.
