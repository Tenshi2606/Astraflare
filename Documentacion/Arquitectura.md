# Astraflare — Arquitectura técnica

Revisado: 2026-12-11, con una inspección de solo lectura de `Astraflare.json` (volcado de eventos a texto).
Leyenda: sin marca = verificado en el archivo; **[NV]** = no verificado o deducido.
Comprueba el archivo antes de confiar en esta página: si no coinciden, manda el archivo.

## Proyecto
- `Astraflare.json` (~8 MB), versión 0.0.1, paquete `com.prototipe.AstraFlare`, orientación vertical. Resolución de referencia 720x1280 [NV: deducida de `Escenario.Mapa.Vista.Ancho/Alto`].
- Hay un repositorio git local en la carpeta del proyecto (un solo commit, "Initial commit").
- Extensiones: PanelSpriteSlider, PanelSpriteContinuousBar, CameraShake y Flash (`FlashLayer` se quitó el 2026-12-29, sin uso). Comportamiento Tween solo en los objetos que lo usan.

## Escenas
| Escena | Capas | Rol |
|---|---|---|
| `Menu Principal` | (base), Mapa, UI, Transicion | Intro y logo, carga del guardado, menús (habilidades, mapa de escenarios, mejoras permanentes, idioma, opciones). |
| `Game` | Fondo_Lejano, Fondo_Medio, Fondo_Cercano, (base), Luces, Efectos_VFX, UI, Transicion | Partida: combate, generador, jefes, HUD, fin de partida. |

La escena solo contiene grupos de orquestación. La lógica vive en los eventos externos, enlazados por Link (carpetas en "Organización del proyecto (r92)").

### Orden de enlaces en `Game` (r92)
- **1)** `Sistema_Mods`, `Red_Conexion`. **2) Base:** `Sistema_Idioma`, `Sistema_Contenido`, `Sistema_Guardado`.
- **3) Inicio de escena:** inicialización, puentes y Stats finales. **4) Ambiente:** `Efectos_Parallax` e iluminación.
- **5) Sistemas:**
  - 5.1: `Sistema_ReferenciasJs` (enlaza los `Modulo_*`), `Sistema_Pantalla`, `Combate_Generador`, `Nivel_Peligros`, `Sistema_DebugJuego`.
  - 5.2: `Jugador_Control`, `Jugador_Disparos`, `Recompensas_Colectables`, `Combate_Enemigos`, `Combate_Marcas`, `Combate_Bosses`, `Combate_ProyectilesEnemigos`.
  - 5.3: `Efectos_Luces`, `Jugador_HabilidadesMejoras`, `Efectos_NumerosFlotantes`, `Efectos_ComboMonedas`.
  - 5.4: `Sistema_Rendimiento`, `Sistema_Opciones`, `Sistema_Tutorial`, `Sistema_EstadosGame`, `Sistema_Dialogos`, `Sistema_Limite`, `Efectos_Cinematicas`, `Interfaz_MotorMenus`, `Sistema_Anuncios`, `Red_Juego`, `Interfaz_DerrotaVictoria`, `Sistema_Transiciones`, `Sistema_MusicaJuego`, `Sistema_Musica`.
  - 5.5: `Interfaz_HUD`, `Efectos_Feedback`, `Interfaz_Ventanas`, `Interfaz_MesaCartas`, `Efectos_RecompensasFin`.

### Orden de enlaces en `Menu Principal` (r92)
- **1)** `Sistema_Mods`, `Red_Conexion`. **2) Inicio, datos y fondo:** `Sistema_Idioma`, `Sistema_Contenido`, intro, `Sistema_Guardado` (2.4), `Menu_FondosVivos` (2.6).
- **3) Menús:** `Menu_SelectorHabilidades`, `Menu_SelectorMapa`, `Menu_SelectorMejoras`, `Menu_SelectorIdioma`, `Menu_Creditos`, `Menu_Bestiario`.
- **4) Flujo:** `Sistema_Anuncios`, `Sistema_Pantalla`, `Sistema_Rendimiento`, `Sistema_Opciones`, `Sistema_DebugMenu`, `Menu_Cooperativo` y transiciones.
- **5)** `Sistema_Dialogos` (con su puente, 5.1), `Interfaz_MotorMenus`, `Sistema_Transiciones`, `Interfaz_Indicadores`, `Sistema_Musica`.

Regla documentada: los selectores se enlazan **antes** que `Interfaz_MotorMenus`.

### Eventos externos que actúan como helpers (solo vía Link, no desde la escena)
| Helper | Lo llaman | Contrato |
|---|---|---|
| `Combate_DanoEnemigo` / `Combate_DanoJefe` / `Combate_DanoPieza` | Jugador_Disparos, Jugador_Control, Combate_Dano, Combate_Bosses, Habilidad_* | Fijar `Temporal.Combate.PeticionDano.*` (Cantidad, Mult, Fuente, Habilidad, Tipo; opcional `Estado` + `EstadoDano` para aplicar un DoT) con los objetivos ya seleccionados. Se enlaza el del tipo de objetivo (r67: antes era uno solo, `Combate_DanoPeticion`, con `Objetivo`). Cada uno es una línea que llama a `gdjs.projectFireRefs.golpear` (`Sistema_ReferenciasJs`, r77); lo que cambia entre objetivos está en su tabla `dianas`. Son los únicos escritores de `Stats.Salud.DanoPendiente`. |
| `Combate_Dano` | Jugador_Control | Estados del objetivo (DoT de `ConfigGame.Combate.Estados.DB` por instancia, Debilitamiento), aplicación del daño, números, atribución de muerte. |
| `Combate_EnemigosInit` | Combate_Generador, Combate_Enemigos, Combate_SpawnPatron | Copia `ConfigGame.Combate.Enemigos.DB[<objeto>]` al enemigo nuevo (`DBAplicada`). |
| `Combate_SpawnLibre` / `Combate_SpawnPatron` | Combate_Generador, Combate_Bosses | Busca una X libre y crea la formación de un patrón. |
| `Combate_EncolarExplosion` | Jugador_Disparos, Jugador_Control, Combate_Enemigos, Habilidad_EsferaFuego | Encola una explosión. Se procesa en Jugador_Disparos y respeta `MaxExplosiones`. |
| `Combate_TiradaCritico` | Jugador_Disparos 2.1 (impactos del disparo a Enemigo y Boss; las piezas no critan) | Llamar justo antes del Link a `Combate_Dano<Enemigo/Jefe/Pieza>`. Si `ConfigGame.Combate.Critico.Fuentes[Habilidad] = 1` y `RandomFloatInRange(0,1) < Jugador.StatsFinales.Stats.ProbCritico`: `Cantidad *= Critico.Mult` y `PeticionDano.Critico = 1`. Fuente nueva = una entrada en `Fuentes` + una llamada. (2026-12-12) |
| `Combate_MarcasCrear` | Combate_Marcas, Combate_Bosses | Crea una marca de aviso desde `ConfigGame.Combate.Marcas.DB`. |
| `Recompensas_Drops` | Combate_Enemigos, Combate_Generador | Aplica Suerte, tira el dado y crea el drop. |
| `Habilidad_Lanzallamas` / `Habilidad_EsferaFuego` / `Habilidad_EsferasIgneas` / `Habilidades_Limpieza` | Jugador_Control | Habilidades activas y su limpieza común (`Grp_HabilidadesEntidades`). |

## Variables
### Globales
- `Datos`: configuración persistente de solo lectura.
  - `Escenarios.DB`: Bosque, Cueva, Test, Tutorial (los dos últimos con `OcultoBase` 1). Cada escenario tiene Tiers, Bosses, Ambiente, Musica y Mapa.
  - `MejorasPermanentes.DB`: Dano, Iman, Regeneracion, Revivir, Suerte, VidaMax, XP.
  - `HabilidadesDB`, `Fragmentos`, `Idiomas`, `Musica`, `UI`.
- `Perfil`: **lo único que se guarda**. Contiene Audio, Economia (MonedasTotales, FragmentosTotales), Idioma, Progreso (Bosses, Escenarios, Habilidades, Mejoras) y Version.
- `Guardado`: estado del sistema de guardado.
  - `Config.GuardadoActivo=1`, `Config.VersionActual=3`, `Config.AutoguardadoSegundos=5`.
  - También: Estado, Carga, Iter, JSONTexto, SolicitudGuardado.
- `Escenario`: Mapa, Transiciones, Intro y EscenarioSeleccionado.
- `Idioma`: Actual, Solicitud y Reconstruir.
- `Textos`: `es`, `en` y `Activo`. Activo es la base `es` más el overlay del idioma activo, lo que da fallback automático.

### De escena (las dos escenas usan el mismo esquema de nombres)
- `ConfigGame` (configuración).
  - En Game: `Combate.{Enemigos, Bosses, Colectables, Disparos, Habilidades, Jugador, Marcas, Mejoras, Proyectiles, Tiempo, Zona}`, `Generador.{Patrones, Limites, Progreso}`, `AudioCamara`, `UI`.
- `Temporal`: estado de ejecución. Incluye `Partida.Flujo.MenuEstado`, `Combate.*` y `UI.*`.
- `MenuData`: definición de menús por estado.

### Bases de datos (en Game)
| DB | Entradas |
|---|---|
| `ConfigGame.Combate.Enemigos.DB` | Abrojo_Alfa, Abrojo_Beta, Enemigo_Plantilla, Flor_Explosiva, Gravitator, Hexaptero_Esmeralda, Meteoro, Phantasma, Polilla_Espiral, Tronco |
| `ConfigGame.Combate.Enemigos.DropsPerfiles` | Basico, Avanzado |
| `Datos.Mejoras` (global, r77) | `Plantilla`, `DB` (mejoras de partida, con `Niveles[n-1]`) y `Fusiones` (recetas) |
| `ConfigGame.Combate.Colectables.DB` | Moneda, OrbeXP Verde/Rojo/Morado, EnergiaGuerra, FragmentosBosses |
| `ConfigGame.Combate.Proyectiles.DB` | 12 tipos de proyectil enemigo |
| `ConfigGame.Combate.Marcas.DB` | 10 tipos de marca de aviso |
| `ConfigGame.Generador.Patrones.DB` | 8 formaciones |
| `ConfigGame.Combate.Habilidades.DB` | EsferaFuego, Lanzallamas |

Notas:
- Los jefes (objetos `TroncoAeronautico` y `BroteGuardian`, grupo `Grp_Bosses`) se definen por escenario en `Datos.Escenarios.DB[esc].Bosses`. Ataques, piezas, muerte y recompensa comunes están en `ConfigGame.Combate.Bosses`.
- **[NV]** `Datos.HabilidadesDB` y `ConfigGame.Combate.Habilidades.DB` tienen las mismas claves. No está verificado si duplican datos o cumplen roles distintos (menú frente a combate).

## Flujos principales
- **Estados de partida:** `Temporal.Partida.Flujo.MenuEstado`. Casi todos los sistemas filtran por "Jugando" y `Jugador.Movimiento.Estado != 3` (caído). Las transiciones se piden por solicitud a `Sistema_EstadosGame` (SubidaNivel, Cinematica, Reanudar).
- **Progresión:**
  - `Combate_Generador` recorre `Datos.Escenarios.DB[esc].Tiers`. Un tier avanza por distancia y `KillsRequeridas`.
  - La subida de nivel por XP sigue `ConfigGame.Combate.Mejoras.XP.Base/XPPorNivel/XPCuadratico` y pasa por Espera > Menu > Confirmando > Cierre > Reanudar.
- **Stats del jugador:**
  - Las mejoras permanentes se suman a `Jugador.MejorasPermanentes.Bonos[Stat]` como `ValorPorNivel * NivelActual`, al iniciar la escena.
  - "3.1) Stats Finales" combina base + permanentes + run en `Jugador.StatsFinales.Stats.*`.
- **Daño:** atacante → fija `PeticionDano` → Link `Combate_Dano<Enemigo/Jefe/Pieza>` → `DanoPendiente` → `Combate_Dano` (estados, aplicación, muerte) → drops vía `Recompensas_Drops`.
- **HUD:** "Ley de interfaces". El modo se calcula desde MenuEstado y `ConfigGame.UI.Modos` define la visibilidad de cada grupo. Solo `Interfaz_HUD` hace Show/Hide.
- **Hitstop:** `Efectos_Feedback` es el único que cambia la escala de tiempo de la escena.

## Guardado (`Sistema_Guardado`, enlazado en las dos escenas)
- **Carga:** una vez por ejecución (`CargaHecha`).
  1. Lee "PartidaGuardada"/"MiProgreso".
  2. Parsea a `Guardado.Carga`, nunca sobre `Datos`.
  3. Detecta la versión. Un archivo sin Version se trata como v1.
  4. Clasifica: Nuevo / Danado / Downgrade / Cargado / Migrado.
  5. Escribe un backup (`MiProgreso_Backup_<Resultado>_v<N>`).
  6. Aplica migraciones encadenadas v1→v2 y v2→v3, condicionadas a `Config.VersionActual`.
  7. Hace merge hacia `Perfil`, solo con campos permitidos.
  8. Vuelve a guardar si el resultado fue Nuevo, Danado o Migrado.
- **Inicialización:** después crea en `Perfil.Progreso` los campos que falten, con los valores `*Inicial` de `Datos`, y valida la habilidad equipada.
- **Escritura:** `Guardado.SolicitudGuardado=1` → `ToJSON(Perfil)` → "PartidaGuardada"/"MiProgreso". Requiere `GuardadoActivo`, que no haya bloqueo y que la carga esté hecha.
- **Cuándo pedirlo (2026-12-22):** compras, desbloqueos, opciones y descubrimientos → `Guardado.SolicitudGuardado = 1` (se escribe en el siguiente fotograma). Cambios frecuentes, como las bajas → `Guardado.Pendiente = 1` (se escriben juntos cada `AutoguardadoSegundos`; cualquier otro guardado los incluye).
- **Campo nuevo en `Perfil`:** declararlo, cargarlo en el paso 7 de `Sistema_Guardado` y pedir guardado al cambiarlo. Después, `python3 Herramientas/probar/probar_guardado.py`: ejecuta los eventos reales de guardado y falla si un campo no sobrevive a guardar y cargar.
- **Desbloqueo de escenarios:** `Escenario.Mapa.Progreso.Completado` desbloquea las rutas de `SiguienteDesbloqueo`.  Flags `Oculto`/`SoloAviso` en cada entrada de `Escenarios.DB` (2026-12-11): ocultar nodo y aviso sin entrar a Game.

## Idioma
- Para cambiar de idioma: `Idioma.Solicitud = <codigo>`. `Sistema_Idioma` valida que exista `Textos.<codigo>`, reconstruye `Textos.Activo` y guarda el perfil.
- Una clave nueva va en `Textos.es` y `Textos.en`.

## JavaScript
- `Sistema_ReferenciasJs` es el registro central de las rutas de variables que usan los bloques JsCode. Para renombrar una variable usada desde JS, edita solo ese bloque.
- `Combate_EnemigosInit` es una línea que llama a `gdjs.projectFireRefs.enemigosIniciar` (r77).

## Pendiente de documentar [NV]
Se registran como auditorías pendientes en `EstadoProyecto.md` (sección 4):
- Enemigos: rol, IA y ataques (A1).
- Jefes por escenario (A2).
- Contenido de los tiers (A3).
- Posible duplicado de la base de habilidades (A4).
- `Efectos_Luces` y sus topes (A6).
- Lógica interna de `Jugador_HabilidadesMejoras` (A7).

## Estados DoT (Fase 2, 2026-12-11)
- **Datos:** `ConfigGame.Combate.Estados.DB.<Tipo>` = `Duracion`, `Intervalo`, `MaxAcum`, `DanoBase`, `DetonaEn` (0 = no detona), `DetonacionMult`. Color en `ConfigGame.UI.NumerosFlotantes.Tipos.<Tipo>`; sufijo en `Textos.es/en.Flotante_<Tipo>_Sufijo`.
- **Aplicar:** fijar `PeticionDano.Estado = "<Tipo>"` (y opcional `EstadoDano` = daño por tick y acumulación; 0 → `DanoBase * Mult`) en cualquier petición → Link `Combate_Dano<Enemigo/Jefe/Pieza>`. Solo Enemigo/Boss (Pieza lo ignora).
- **Regla común:** cada aplicación suma 1 acumulación (tope `MaxAcum`), refresca `Duracion` y reemplaza el daño; tick = `Dano × Acum` cada `Intervalo`. Si `Acum >= DetonaEn` → daño extra `Dano × DetonacionMult` y se consumen las acumulaciones.
- **Estado por objetivo:** `Stats.Estados.DoT.<Tipo>.{T, Tick, Dano, Acum, Habilidad}` (dinámico). Números: `Stats.Salud.DanoEstadoPendiente/DanoEstadoTipo` (cualquier petición con `Tipo` = clave DoT sale con su color, p. ej. la quemadura de Fuego Voraz).
- **Tipo nuevo:** entrada en la DB + entrada en `Tipos` de flotantes + 2 textos. Sin eventos nuevos.

## Carga de habilidad (Fase 3, 2026-12-11)
- **Regla:** la energía (`Jugador.Barra.Energia`) se gana por daño efectivo, no por impactos. Se calcula en `Combate_Dano<Enemigo/Jefe/Pieza>`, una vez por petición y objetivo (Para cada objeto).
- **Fórmula:** `min(Total, vida restante del objetivo) × PorHabilidad[Habilidad] × Jugador.Barra.CargaPorDisparo / Jugador.StatsFinales.Stats.Dano`. Un disparo completo = `CargaPorDisparo` (2 desde r73). El sobrante (overkill), los objetivos muriendo o intangibles y las piezas indestructibles no cargan. Jefes y piezas: `× ConfigGame.Combate.Carga.MultBoss`.
- **Datos:** `ConfigGame.Combate.Carga.PorHabilidad.<Habilidad>` (clave = `PeticionDano.Habilidad`). Sin entrada = no carga (EsferaFuego y Lanzallamas no se recargan a sí mismas). Los DoT cargan según la habilidad que los aplicó.
- **Ritmo tipo Cuphead (r73):** todo entra en `Temporal.Jugador.Carga.Pendiente`; `Jugador_Control` 4 lo pasa a la barra con tope `ConfigGame.Combate.Carga.MaxPorSegundo` (6,25 por segundo: mínimo 16 s con cualquier mejora; r75: 20 % menos de tiempo, tope y `Barra.CargaPorDisparo` ×1,25). Guarda como mucho 1 s de sobra y nada mientras la habilidad está en uso. Fuente nueva de carga = sumar a `Pendiente`, nunca a `Barra.Energia`.
- **Fuegos del botón (r74):** objeto `FuegoCarga` (3 instancias, `Interfaz_HUD` 4; medidas en `ConfigGame.UI.BotonHabilidad.Fuegos`). `Carga.Estado`: 0 se llena (animación `Carga`, 13 cuadros), 1 `Encender`, 2 `Arde`. Solo es dibujo: la energía sigue siendo 0-100. Arte provisional: `Herramientas/arte/generar_fuego_carga.py`.
- **Otras fuentes:** Reacción en Cadena nv2 (`Combate_Enemigos` 1) y carta Enfriamiento Ardiente (`Jugador_HabilidadesMejoras` 7.3).

## Desbloqueo, alerta de jefe y economía de menú (Fases 4-6, 2026-12-11)
- **Desbloqueo:** `Sistema_Guardado` 1.2 → `Escenario.Mapa.Progreso.NuevoDesbloqueo` (global) → `Menu Principal` 1.3 entra en "Jugar" → `Menu_SelectorMapa` 1.3.2 lo consume y anima con `Temporal.UI.Mapa.Desbloqueo` (cámara en 1.6, aspecto bloqueado en 1.8, pop con `Estados.Escala`). Durante la animación no se puede arrastrar.
- **Alerta de jefe:** `Combate_Generador` 4, Fase 2: `Temporal.Generador.Boss.Alerta.Fase` 0→1 (crea `TextoAlertaBoss` en "UI") →2 (borra y deja pedir la entrada). Cubre la cinemática y la entrada directa.
- **Economía de menú:** posiciones en `ConfigGame.UI.Economia.Menus.<Menu>` (Menu Principal), aplicadas en 7.5 una vez por cambio de menú.

## Control del jugador (2026-12-11)
- **Modo:** `Jugador.Movimiento.Config.Modo` = `"Arrastre"` (por defecto) o `"Joystick"`. Lo leerá el futuro menú de Ajustes.
  - Arrastre 1:1: velocidad = desplazamiento del dedo desde el fotograma anterior × `SensibilidadArrastre` × `FactorHabilidad` / delta (`Joystick.AnchorX/Y` guarda la posición previa del dedo). Al soltar se detiene en seco. `MultiplicadorVelocidad` no aplica en este modo.
  - Joystick flotante: `VelocidadMax` 750, `Saturacion` 0.6, `Aceleracion` 24, `Frenado` 30.
- **Delta del jugador:** `Temporal.Partida.Tiempo.DeltaJugador` = `TimeDelta() × Escala.Estado` (sin hitstop), calculado en `Sistema_EstadosGame` 1.5. Lo usa solo `Jugador_Control` 1 (movimiento y empuje). El resto del gameplay sigue con `Delta`.
- **Suavizado:** `lerp(v, objetivo, 1 - exp(-k × DeltaJugador))`, igual a cualquier FPS.
- **Gracia al reanudar:** solo al volver de SubidaNivel (mejora de nivel o mesa de cartas; desde 2026-12-24, ni pausa ni cinemática) `Sistema_EstadosGame` 3 da inmunidad de `ConfigGame.Combate.Jugador.GraciaReanudar` s (Estado 1, con parpadeo), si el jugador estaba en Estado 0.
- **Pausa automática:** listener `visibilitychange` en `Sistema_ReferenciasJs` (`pausaAutoPaso`) → `Temporal.Partida.Flujo.PausaAuto = 1` → entra en la condición Or de la entrada física a Pausa (`Sistema_EstadosGame` 4) y se pone a 0 en el evento siguiente.

## Patrón para crear un jefe (2026-12-11)
Todo lo específico de un jefe vive en `Combate_Bosses`; generador, HUD, cinemáticas y recompensas son genéricos (`CreateByName` sobre `Grp_Bosses`).
1. **Objeto:** duplicar `Boss_Plantilla` (variables completas, incluidos `Stats.Estados` y `Stats.Salud.DanoEstado*`) y añadirlo a `Grp_Bosses`.
2. **Escenario:** entrada en `Datos.Escenarios.DB[esc].Bosses` (`NombreBoss` = nombre del objeto, Vida, umbrales, fragmentos, música).
3. **Datos de combate:** `ConfigGame.Combate.Bosses.Bocas[<Nombre>]`, `.Piezas[<Nombre>]` y `.PoolAtaques[<Nombre>]`; VFX opcionales en `.VFX.Disparos[<Nombre>]`.
4. **Ataques:** `Stats.Ataques[id]` con `Peso`, `FaseMin`, `SlotsReq`. Si el ataque encaja en una primitiva, `Primitiva` = `Marcas` | `Invocacion` | `Disparo` | `Lluvia` | `LluviaEnemigos` | `Rafagas` | `Barrido` | `Circulos` | `Abanico` | `Embestida` | `Orbita` | `Vuelo` | `Guion` y no necesita eventos.
   - `LluviaEnemigos`: crea `Objeto` (de `Grp_Enemigos`) arriba cada `Intervalo`, `Cantidad` veces; `SesgoJugador`/`DispersionJugador`, `SpawnXMin/Max`, `SpawnY`, `VelocidadMin/Max`, tope `MaxActivos` de ese objeto; `TiempoCarga`, `FlashInicio`; dispara `Slot` con `Modo`/`Angulo`/`Tipo`.
   - `Rafagas`: sigue al jugador en X (`VelocidadSeguir`, `AlineacionTolerancia`, `AlineacionTimeout`) y dispara `Rafagas` × `Disparos` cada `Intervalo` (pausa `Pausa`) por cada slot de `SlotsDisparo` (bits 2^slot) con `Modo`/`Angulo`/`Tipo`.
   - `Barrido` (2026-12-22): cruza la pantalla, sale y vuelve al centro (`Velocidad`, `MargenFuera`, `TiempoFuera`); dispara recto por cada bit de `SlotsDisparo` y un abanico predictivo por `Slot`. No se corta si se rompe la pieza de `Slot`.
   - `Circulos`: se acerca a `CentroX` y gira la pieza de `Slot` disparando `Arco` de cada `Periodo` grados, `Vueltas` vueltas.
   - `Abanico`: apunta (`Apuntar`), bloquea el ángulo (`Bloqueo`) y suelta `Ondas` por `Slot`.
   - `Embestida`: marca de carril y aterrizaje, caída hasta `YImpacto`, onda radial y regreso; `Repeticiones` desde `FaseCombo`.
   - `Orbita` (2026-12-28): `Ondas` de `Cantidad` proyectiles que giran alrededor del jefe con radio `Radio` + `RadioAmplitud` (respira cada `RadioPeriodo` s) y tras `OrbitaDuracion` salen por la tangente. Con `RadioB` y `TipoB`, segunda corona. Ejemplo: `BailePrimavera` de `Matriarca_Naturaleza`.
   - Todas terminan con `FinPrimitiva` y `Recuperacion`; `Circulos` y `Abanico` se cortan si se destruye la pieza de su `Slot`. Ejemplo de datos: `TroncoAeronautico`.
   - Opcionales de cualquier jefe, por datos: disparo pasivo (`Stats.Danos.Disparo.Pasivo` 1 + `Slot`; `PausaPasivo` 1 en el ataque que lo calla), reposición lateral (`Stats.Movimiento.LateralPaso` > 0), agotamiento (`Stats.Ataques.Agotamiento`; `FaseMin` 99 = nunca) y pesos contextuales (`DistanciaCercania`/`BonusCercania`, `FaseCombo`/`PesoFase3`).
5. **Ataque realmente nuevo:** una primitiva más en `Bosses_Ataques`, con sus números en `Stats.Ataques[id]`, para que sirva a cualquier jefe. Desde r88 ningún jefe tiene eventos de ataque propios.
- **Clave antigua:** el jefe se llamaba `Nave` hasta 2026-12-22. `Sistema_Guardado` traduce esa clave al cargar (Bosses, Dialogos, Bestiario, BestiarioVisto): no borrar esas acciones ni crear otra clave que contenga "Nave".

## Habilidades nuevas y receta (2026-12-11, prueba en juego pendiente)
- **Receta para una habilidad:** entrada `Datos.Mejoras.DB.<Id>` (Config + `Niveles[]` sin `name`); Textos es/en `Mejora_<Id>_{Nombre,Descripcion,Nivel1..3}`; `Temporal.Jugador.Mejoras.NivelPorMejora.<Id>`; `Jugador.MejorasRun.Bonos.<Stat>`; `Disparos.Limites.Max*`; `Carga.PorHabilidad.<Id>`; animación en `CartaMejora` con el nombre de `Icono`; objetos + `Grp_HabilidadesEntidades`; evento externo `Habilidad_<Id>` en carpeta `Jugador/Habilidades` y Link en `Jugador_Control` 7.3.x.
- **EsferasIgneas:** cada esfera tiene `Esfera.AnguloOrbita` (sentido alterno por `Indice` par/impar, desfase 360/Cantidad), ForEach en formación y órbita. Antes leía `Esfera.Indice` fuera de ForEach (primera instancia).
- **HojasHades** (`Habilidad_HojasHades`, Link 7.2.5): 2/3/3 hojas orbitando a `OrbitaRadio` 150; Nv3 desprende hojas que persiguen; golpe compartido con `Golpe.ID` renovado por `Reimpacto/Cadencia` (sinergia con Cadencia). Objeto `HojaHades` (textura: Espina).
- **PlagaInfernal** (`Habilidad_PlagaInfernal`, Link 7.2.6): Nv1 en `Jugador_Disparos` 2.1 (subevento antes del Link a `Combate_Dano<Enemigo/Jefe/Pieza>`, Enemigo y Boss) pone `PeticionDano.Estado="Veneno"`; contagio al morir y por proximidad con sensores `PlagaZona` (Tipo "Contagio", viven un fotograma); Nv3 nube (`Tipo "Nube"`, textura: Circulo de `MarcasEnemigo`) cuando el enemigo llega a `NubeAcum` acumulaciones. Solo contagia a enemigos sin veneno. Tope `Limites.MaxPlagaZonas`.

## Idiomas y balance (2026-12-11)
- **Idiomas:** añadir uno = `Textos.<codigo>` (mismas claves que `es`; vacío = usa `es`) + `Datos.Idiomas.DB.<codigo>.Icono` (animación de `LenguajeIcon`) + un bloque de overlay en `Sistema_Idioma` (copia del de `en`). Activos: es, en, pt.
- **Balance Bosque:** dificultad en `Datos.Escenarios.DB.Bosque.Tiers[i].MultiplicadorVida/MultiplicadorDano` (+ spawns). Curva en dientes de sierra: sube hasta T4 (575-650, crescendo antes del Tronco Aeronáutico), alivio en T5 tras el jefe, picos T7/T9 y crescendo T11 antes de BroteGuardian. `Resonancia.Niveles[n].DanoMult` es el total del nivel (no acumulativo): 0.1/0.2/0.3.

## Fusión de pasivas, coste de entrada y audio (2026-12-11)
- **Resonancia absorbe Cadencia:** 4 niveles con `DanoMult`, `Cadencia`, `DanoBasePct`, `Valor` (explosiones). La cadencia se suma en `Jugador_HabilidadesMejoras` 7.2 (`Mods.Cadencia`). `Mejoras.DB.Cadencia` conserva sus datos con `Peso 0` (no sale en cartas). Para desactivar una mejora sin borrarla: `Peso 0`.
- **Pasivas con niveles:** Adaptación (escudo, r82), Atracción, Cosecha y Perforación tienen 3 niveles; sus eventos leen `Niveles[max(0, NivelPorMejora.X - 1)]`.
- **Coste de entrada:** `Datos.Escenarios.DB[Id].CostoFragmentos` (0 = libre). `Menu_SelectorMapa` 7 solo acepta si `Perfil.Economia.FragmentosTotales` alcanza, lo descuenta y guarda; si no, `sfx_error`. El panel muestra el coste. Ejemplo: `Abismo` (copia de Bosque ×1.5 vida, ×1.3 daño, jefes `Abismo_*` con más fragmentos, coste 2).
- **Audio nuevo** (`assets/sfx/*.ogg`, generados): disparo (3.1 y salvas), impacto (sustituye Golpe.mp3 en impactos), muerte de enemigo (tope 1 cada 0,06 s, `Temporal.Sonido`), explosión (`Explosion 10.aac`, tope 0,08 s), daño al jugador, subida de nivel, alerta de jefe, error. Vibración (`DeviceVibration`) en daño, subida de nivel y alerta, configurable en `ConfigGame.UI.Vibracion`.

## Órbitas, opciones y salida al mapa (2026-12-11, prueba pendiente)
- **Órbitas** (`Habilidad_EsferasIgneas` 2, `Habilidad_HojasHades` 2): cada fotograma un ForEach renumera las instancias vivas con un contador (`Temporal.Combate.<X>.Orden` → `Esfera.Indice`); ya no se depende del índice guardado al crear. Esferas: pares/impares giran en sentidos contrarios y en radios distintos (`Config.OrbitaSepar`). Hojas: reparto uniforme. Nueva variable de objeto `Esfera.Radio`.
- **Opciones con acción propia:** `Sistema_Opciones` (Link al inicio de `C)` en Menu Principal y en 7.4 de Game, antes del router/EstadosGame). Desde r67 son datos: ver "Rendimiento y opciones".
- **Derrota/Victoria → Volver al menú:** `Sistema_EstadosGame` pone `Escenario.Mapa.Progreso.VolverAMapa = 1`; el Menu Principal abre el estado `Jugar` (mapa) en `Escenario.EscenarioSeleccionado`. Pausa sigue yendo al menú principal.
- **Música** (revisión): `Datos.Musica` (Defecto/Estados/Contextos/Opciones) + JS `gdjs.projectFireMusic` (sin errores a la vista). Solo `MenuAmbiente` tiene `Recurso`; Nivel_*, Boss_*, MenuHabilidades y MenuMejoras están vacíos = silencio (entrar a Habilidades/Mejoras corta la música y al volver reinicia).

- Opciones: sustituido en r67, ver "Rendimiento y opciones". El modo de control no está en Opciones (`Jugador.Movimiento.Config.Modo` = "Arrastre" por defecto).
- SFX (2026-12-11): sonidos generados en `assets/sfx/` por script; se reproducen con `PlaySound` × `Perfil.Audio.SFX`. Los que pueden repetirse muchas veces por fotograma (impacto, muerte, XP, explosión) llevan límite de frecuencia con `Temporal.Sonido.Ultimo*` (patrón: `Reloj - Ultimo >= intervalo`).
- Sonido data-driven (2026-12-11): intervalos mínimos entre repeticiones en `ConfigGame.AudioCamara.Sonido.Intervalos.<Nombre>`; el evento compara `Reloj - Temporal.Sonido.Ultimo<Nombre>`. Sonido nuevo repetible = 1 intervalo + 1 variable `Ultimo*` + un evento. Música por estado: `Datos.Musica.Estados[MenuEstado]` → contexto → `Recurso` (loops en `assets/musica/`). Texto arcoíris: `Tipos[t].Arcoiris` (flotantes) o el bloque del grupo 3 de `Recompensas_Colectables` (fragmento de jefe).

## Críticos, Detonador Abisal y fusiones (2026-12-12, prueba en juego pendiente)
- **Críticos:** `ConfigGame.Combate.Critico.{ProbBase 0.02, Mult 2, Fuentes.Disparo 1}`; stat `Jugador.StatsFinales.Stats.ProbCritico = ProbBase + MejorasRun.Bonos.CriticoBonus` (Game 3.1). Tirada por impacto en `Combate_TiradaCritico`. `Combate_Dano<Enemigo/Jefe/Pieza>`: con `Critico = 1` suma `Total` también a `Stats.Salud.DanoCriticoPendiente` (declarado en todos los objetos de `Grp_Enemigos` y `Grp_Bosses`); guarda `PeticionDano.UltimoTotal` (no se resetea; el golpe de gracia de 2.2.1.2 lo usa en vez de `Stats.Dano`); resetea `Critico` en 1.12. `Combate_Dano` encola un número `Tipo "Critico"` (estilo en `ConfigGame.UI.NumerosFlotantes.Tipos.Critico`: sin fusión, prioridad 1) y lo resta del número "Dano". Mejora `InstintoLetal` (Pasiva, Stat `CriticoBonus`, +5/10/15%).
- **Detonador Abisal:** `Mejoras.DB.DetonadorAbisal` (Config: Intervalo, DuracionCaida, AlturaCaida, GiroCaida, AdelanteMin/Max, Escala, Z; Niveles: MaxMinas 1/2/3, Radio, MultDano). Objeto `MinaAbisal` (placeholder: imagen `PerseguidorMM`; miembro de `Grp_HabilidadesEntidades`, NO de `ProyectilesJugador`). Módulo `Habilidad_DetonadorAbisal` (Link en `Jugador_Control` 7.3.7): estados Cayendo (solo visual) > Armada > Detonar > Detonada; daño vía `Combate_EncolarExplosion` con `Habilidad = DetonadorAbisal`; tope `Disparos.Limites.MaxMinasAbisales`; con el máximo activo el temporizador se detiene.
- **Fusiones:** registro `Datos.Mejoras.Fusiones.<IdResultado> = {Base, NivelBase, Catalizador, NivelCatalizador}`. El resultado es una entrada normal de `Mejoras.DB` con `Categoria "Fusion"`, `Peso 0`, `MaxNivel 1`. `Jugador_HabilidadesMejoras` 4.5 la mete en `Pools.PoolFusion` si se cumple la receta; tras 4.8 sustituye la carta del hueco `ConfigGame.UI.SubidaNivel.FusionSlot`. UI (5.2.4.4): sello `UI_Fusion` en nombre y texto inferior; las bases con receta muestran `UI_Fusionable`. El efecto vive en el consumidor: la fusión suma +1 al Stat de la base y el módulo lee un nivel extra de `Niveles[]` (por eso `MaxNivel` de la base no cambia). Primera receta: `HojasTartaro` = HojasHades Nv3 + PerforacionInfernal Nv1 → `HojasHades.Niveles[3]` (4 hojas, 90%, desprende); `MaxHojasHades` 3 → 4.
- **Receta para una fusión:** ver «Añadir una mejora o una fusión (r77)». "Evolución" sigue significando "siguiente nivel" en la carta.
- **Sonido de la ronda 2026-12-12:** SFX nuevos en `assets/sfx/*.wav`, generados por `Herramientas/audio/generar_sfx_mejoras.js`. Conexiones: crítico en `Combate_TiradaCritico` (throttle `Intervalos.Critico`), mina en `Habilidad_DetonadorAbisal` (2.2.2 lanzar, 3.2.1 armar, 4.3 detonar), `Habilidad_HojasHades` 2.2.7.1 (desprende), `Habilidad_PlagaInfernal` 2.1.8 (nube, throttle), fusión en `Jugador_HabilidadesMejoras` (oferta al colocar la carta; confirmar tras 4.12), intro en `Menu Principal` 1.4.3. UI: `sfx_ui_toque` (antes switch8), `sfx_ui_mapa` (mouseclick1), `sfx_ui_alterna` (switch1).
- **Audio 2026-12-12 (2):** música de menú por defecto = `MusicaMenuRelax.ogg` (contexto `MenuAmbiente`). Derrota: `sfx_derrota_letras.wav` se lanza al crear `TituloFin` (`Interfaz_DerrotaVictoria` 7) Secuencia de Fin; sus golpes siguen los tiempos de `Datos.UI.FinPresentacion.Titulo` (0.45/0.28/0.20 s). La gracia de reanudar (`Sistema_EstadosGame` 1.10.1) exige `Tiempo.Reloj > 1`.

## Mejoras en pausa y slots (2026-12-12)

- Estado: `Temporal.Jugador.Mejoras.Slots.{Lista,Usados}` = mejoras con nivel en orden de obtención (se llena en `Jugador_HabilidadesMejoras` antes de subir nivel; los instantáneos no ocupan; una fusión reemplaza el slot de su base).
- Límite: `ConfigGame.Combate.Mejoras.Slots.Max` (0 = sin límite). Con límite lleno, el pool solo ofrece mejoras ya obtenidas e instantáneas.
- Vista: evento externo `Interfaz_PausaMejoras` (enlazado desde `Sistema_EstadosGame`), diseño en `ConfigGame.UI.PausaMejoras`. La habilidad equipada va primero y no ocupa slot.
- Mejora nueva: añadir en `IconoMejora` una animación con el valor de `DB[Id].Icono` (si falta, se ve `Generico`).
- Sonidos de aviso: `Herramientas/audio/generar_sfx_avisos.js`.

## Créditos y ajustes de mejoras (2026-12-12)

- Fondo (r75): animación `Creditos` de `Fondo` y capas `Estrellas`, `Brillos` y `Fugaz` en `FondosVivos.Estados.Creditos`. Arte provisional: `Herramientas/arte/generar_fondo_creditos.py`.
- Créditos: evento externo `Menu_Creditos` (Menu Principal, grupo B "6.6) Creditos"). Bloques en `MenuData.Creditos.Crawl.Bloques` (Clave de `Textos`, Color, Escala, Espacio); objeto `TextoCreditos`. Perspectiva: K = Focal / (Focal + distancia) da escala y altura. Un bloque nuevo = una entrada + su texto en es/en/pt.
- Temporales con dos efectos: `Mejoras.DB[Id].StatExtra` + `ValorExtra` (misma Duracion).
- Atracción Gravitatoria: canal `Temporal.Combate.Eventos.MonedasRecogidas` (solo Tipo Moneda) → `Efectos.AtraccionGravitatoria` (cargas) → DanoMult en 5.2.
- Bloqueo de balas: `Proyectiles.DB[Tipo].Bloqueable` → `ProyectilesEnemigos.Extra.Combate.Bloqueable` al crear; desde r80 ninguna habilidad lo usa (Hojas de Tártaro ya no destruye balas).
- Élites: efectos `Elites` (Outline) y `ElitesBrillo` (Glow) en cada enemigo, activados juntos en `Combate_Generador`.

## Ataques del Brote y música de créditos (2026-12-12)

- Arte provisional en `assets/sprites/Efectos/MarcasProyectil/` (generador `Herramientas/generar_brote_ataques.js`): animaciones `Carril_Marca`, `Carril_Golpe`, `Raiz_Marca`, `Raiz_Golpe` de `ProyectilesEnemigos`. Dibujan dentro de la máscara (x16..48, y13..49). La duración de la animación debe igualar `Ruptura.Edad` (marca) o `VidaUtil` (golpe).
- Créditos: `Datos.Musica.Estados.Creditos` → contexto `Creditos` (`MusicaCreditos.ogg`, `Herramientas/audio/generar_musica_creditos.js`). Mantener el dedo multiplica la velocidad por `Crawl.Acelerar`.

## Páginas de escenarios, versión y efectos de fuego (2026-12-13)
- **Páginas:** `Datos.Paginas.DB.<Id> = {Fondo, Niveles[]}` + `Datos.Paginas.Orden`. Cada `Datos.Escenarios.DB[X]` tiene `Pagina` y `OcultoBase` (`Oculto` es calculado al abrir el mapa). Página nueva = entrada en `DB` y `Orden`, animación con el mismo nombre en el objeto `FondoPagina`, y `Pagina` en sus escenarios. `Niveles` va en orden de progresión: el último desbloqueado, visible y sin `SoloAviso` es el destino al abrir el mapa (Abismo, especial, va primero). Falta UI de cambio de página (`Escenario.Mapa.Pagina` es el punto de entrada).
- **Versión:** `TextoVersion` ← `runtimeScene.getGame().getGameData().properties.version`.
- **Música:** `gdjs.projectFireMusic.vigilar` (Sistema_Musica M5/M6) reinicia la pista objetivo si deja de sonar; solo se invoca en Créditos.
- **VFX de habilidad:** `Hab_OndaFuego`=`Onda_Solar_*`, `FuegoBoton` (HUD 2.6) sigue al centro de `IconoHabilidadBoton`.

### Vista previa de nivel y SFX por patrón (2026-12-13)
`VistaPreviaNivel` se crea/destruye con el panel de ventana de escenario (`Menu_SelectorMapa` g.9); su animación es el nombre del escenario. Para un nivel nuevo: añadir animación al objeto + imagen. Los SFX de patrón de disparo se eligen por `Temporal.Jugador.Disparos.Salva.Patron`; los ticks de DoT por `Temporal.Combate.Estados.Clave` con throttle `Intervalos.*Tick`.

## Pulido 2026-12-15 (hilo de pulido; prueba en juego pendiente)
- Enemigo dorado (actualizado 2026-12-15): objeto propio `EnemigoDorado` (en `Grp_Enemigos`, entrada `Enemigos.DB.EnemigoDorado`, TipoIA "Dorado"), lógica en `Combate_Enemigos` grupo "4) Enemigo dorado", datos en `Enemigos.DB.EnemigoDorado.Dorado` (ronda 3). Brillos en el canal de sonido `Dorado.CanalBrillo`, solo en estado "Dorado". `Combate_Dano` 1.3.7.1 no le quita vida: cuenta el golpe en `Comportamientos.ContadorAccion` y restaura `VidaBase = VidaMax`.
- Espíritus (antes Hadas): grupo 5 de `Recompensas_Colectables`; objeto `Espiritu`, datos `ConfigGame.Combate.Colectables.DB.Espiritu`; luz por perfil `Luces.Colectables.<LuzPerfil de la variante>`. El buff `Temporal.Jugador.Efectos.CadenciaHada` se suma a `Mods.Cadencia` en `Jugador_HabilidadesMejoras` grupo 7.
- Cartas: `Grp_CartaTitulo` = `CartaNombre` + `CartaNivel` (nivel, "Nueva", "Fusión", "Fusionable"); comparten posición, opacidad y color. Solo los textos se fijan por separado (`Jugador_HabilidadesMejoras` 5.2.4.4.10–16).
- `RaizDragon` (antes Tronco): gira hacia su velocidad (`atan2(vy, vx) - 90`; la cabeza está abajo en el sprite).
- VFX de piezas de jefe: presets con `Restos` (1 = queda colgado del punto `Punto` del jefe, `Duracion -1`, se borra sin jefe) y `Acompanante` (preset extra encolado a la vez en la muerte de la pieza). Tronco Aeronáutico: `MuerteCanonGrandeTroncoAeronautico` → `VFX_DestruccionCanonGrandeTroncoAeronautico` + `MuertePieza`.
- Cartas: `Interfaz_Ventanas` 1.8.3 captura `OffX/OffY` de los textos desde el layout `Ability/Skill` la primera vez (Y del texto = centro, porque su alineación vertical es "center").
- Música: `gdjs.projectFireMusic` guarda la pista propia (`P.ref`) y para la huérfana tras `clearAll`; no reproduce a volumen 0 y arranca al subirlo (`volumen`).
- Ronda 3 (2026-12-16): patrones con `Lateral` = 1 (`VelocidadX`, `YMin`/`YMax`): `Combate_SpawnPatron` calcula `Temporal.Generador.Patron.Base.X/BaseY/SignoX/Lado`; `OffsetX` lateral = distancia hacia atrás, reflejada en el lado derecho; los miembros reciben `Stats.Movimiento.VelocidadX` (stat común de todos los `Grp_Enemigos`). Marcas: `AltoMult` × ancho del emisor. Muerte: animación `"Dead" + Comportamientos.Animaciones.SufijoMuerte` (Flor: "SinPetalos" tras atacar).
- Ronda 4 (2026-12-16): `Lateral` es por miembro del patrón (0/1/−1) y `Combate_SpawnPatron` lo resuelve con `MiembroLado = Lado × Lateral`; patrones mixtos arriba+laterales. HojasHades: `Niveles[].Estado` = estado que aplica cada corte (r80; `Bloquea` ya no existe). Orbes de habilidad: Glow `EstadoBrillo` + `Estados.EscalaEstado`. `Polilla_Espiral` → `OjoDelBosque` (proyectil `Semilla`).
- Ronda 5 (2026-12-16): IA del Ojo sobre `Grp_OjoDelBosque` (OjoDelBosque + OjoDelBosqueEspiral; variante = entrada DB con `Disparo.Espiral*` > 0). Raíz por patrón: `VelocidadX` ±1 al nacer = lado fijo (patrón `RaizEnX`). Calidad de luces: `Datos.Graficos.Luces.Calidades[Perfil.Opciones.Luces].MaxLuces` sustituye a `Luces.Limites.MaxLucesActivas`. Fondo de fin: `OverlayFin` + `Datos.UI.FinPresentacion.Fondo`. Parallax: `Temporal.Ambiente.VelFondo` suavizada. Recursos ordenados en `assets/` (la raíz solo tiene el proyecto, docs y herramientas).
- Ronda 6 (2026-12-17): luces con tope real (`Limitable` 0/1/2, `MaxLuces` 0 = sin luces, purga al cambiar la opción, `CosmeticoFraccion`) y perfil `Luces.Habilidades.<Id>`; espíritus por `Colectables.DB.Espiritu.Variantes` (efecto en `Temporal.Jugador.Efectos[Efecto]`); `Stats.Regen` = permanente + run + `Efectos.RegenHada`; patrón `TrioLateral`; `DistanciaSpawn` en la DB de RaizDragon.
- Invocación de jefes (2026-12-17): `Stats.Ataques[id].Pool` apunta a `ConfigGame.Generador.Patrones.Pools[Pool]` (lista de nombres de patrón); una oleada = un patrón aleatorio del pool.
- Universos (2026-12-18): `Datos.Paginas` es la DB de universos (ver EstadoProyecto "Selector de escenarios: universos"). Añadir uno: entrada en `Datos.Paginas.DB.<Id>` + id en `Paginas.Orden` + animación `<Id>` en `TarjetaUniverso` y `FondoPagina` + textos `Universo_<Id>_Nombre/_Descripcion`; niveles con `Pagina = <Id>`. Sin eventos nuevos.
- Patrones (2026-12-18): `ConfigGame.Generador.Patrones.DB.<Familia>.<Patron>` + índice `Temporal.Generador.Patron.Familias` (Combate_Generador, inicio). Leer siempre `DB[Temporal.Generador.Patron.Familia][Temporal.Generador.Patron.PatronElegido]`.

- (2026-12-18) `Combate_PatronPreparar`: helper vía Link que carga familia y datos del patrón elegido (`PatronesDB.*`) antes de `Combate_SpawnPatron`; lo usan `Combate_Generador` y `Combate_Bosses`. Ataques del Brote: `BarridoBrazos` usa la primitiva `Brazos` (r88) y `CanonRoca`, `Disparo`.
- (2026-12-18) Ambiente: emisores por datos en `Efectos_Parallax` 1.7 (`Ambiente.Emisores` → `Grp_AmbienteParticulas`, objetos `Amb_*` con variable `Amb`). Objeto nuevo de ambiente = añadir al grupo y declarar la estructura `Amb`. `Rafagas` acepta `Aviso`, `Cantidad`, `Cono`, `DesvioPorRafaga`.
- (2026-12-18) `Combate_Generador` 4.2.6.2: grupos 2.2.1-2.2.4 (reintento por `Patrones.Reintento`). Mapa de niveles: zoom por pellizco (`Zoom`, `Escenario.Mapa.Zoom.Min/ZoomMax`). Emisores ambientales: `Patrones`/`PatronEscala` para manadas.
- (2026-12-19) Fusiones: `Mejoras.Fusiones[Id].NivelBase/NivelCatalizador` = umbral exacto (usar el `MaxNivel`). Hojas de Hades: `Config.DistBusquedaJefe`. Onda de Fuego Voraz: `Niveles[].OndaPuntaRel`.
- (2026-12-20) Hadas: `Variantes[Id].Mod` indica el mod de `Jugador.StatsFinales.Mods` al que suma el efecto (bucle único en `Jugador_HabilidadesMejoras` 6.3). Textos de carta: `ConfigGame.UI.SubidaNivel.AjusteTexto` + JS de ajuste en `Jugador_HabilidadesMejoras` 5.2.4. Mapa: un toque abre la confirmación; arrastre en unidades de mundo (÷ zoom).
- (2026-12-22) Muerte de jefe: `Bosses.Muerte.Jefes.<Clave>.Pre` (antes de la animación de muerte) y `.Post` (después: `Combate_Generador` 5.11, estado en `Temporal.Combate.Boss.Muerte.Post`). Con `Post`, la recompensa espera a la etapa 4 y el jefe se elimina al salir (etapa 5); la cinemática no se cierra hasta entonces.
- (2026-12-22) Luces: ninguna calidad queda a 0 (40/80/140/220). `Limitable` 0 siempre, 1 amenaza o disparo del jugador, 2 cosmética (`CosmeticoFraccion`).
- (2026-12-22) Manadas: `Temporal.Combate.Manadas.DB[Id]` guarda el rumbo compartido (`Combate_Enemigos` grupo 3, fuera del bucle `Grp_Enemigos`; ajustes en `Enemigos.DB.Hexaptero_Zafiro.Vuelo`). `Combate_SpawnPatron` pone el Id (uno por patrón y lado). Patrón nuevo de zafiros = mismo formato que los de `Hexaptero_Esmeralda`.

## Diálogos de personajes (2026-12-22, prueba en juego pendiente)
- **Pedir uno desde cualquier evento:** `Temporal.UI.Dialogo.Solicitud = "<Id>"` (Menu o Game). Espera su turno; se descarta si el Id no existe o ya se vio (`UnaVez`).
- **Datos (`Datos.Dialogos`):** `DB.<Id>` {UnaVez, Lineas[{Personaje, Texto}]}, `Personajes.<Id>` {Anim, Color, Nombre}, `Config` (posiciones, fundido, `EsperaToque`). `Texto` y `Nombre` son claves de `Textos` (es/en/pt).
- **Ganchos (vacío = sin diálogo):** `Datos.Escenarios.DB.<Esc>.DialogoInicio` (antes de la cuenta atrás), `.Bosses[i].DialogoAntes` (jefe ya colocado) y `.DialogoDespues` (al cerrar su muerte, antes de la victoria), `Datos.Paginas.DB.<Universo>.Dialogo` (al entrar en su mapa).
- **Lógica:** `Sistema_Dialogos` (validar, abrir, mostrar línea, tocar, dibujar/cerrar) es común. Cada escena tiene su puente, que fija `Permiso` y congela el juego:
  - Game: `Efectos_Cinematicas` > Dialogo. Dentro de InicioPartida/BossEntrada se abre encima y para sus relojes; desde Jugando pide la cinemática `Dialogo`. Escala de tiempo 0 en `Sistema_EstadosGame` 1.5.
  - Menu: grupo 5.1. `MenuEstado = "Dialogo"` mientras se lee; el mapa sigue dibujado y vuelve al estado `MenuRetorno`.
- **Diálogo solo para cooperativo (r78):** `DB.<Id>.Coop = "<OtroId>"`. En individual sale `<Id>`; jugando dos, `<OtroId>`. Sirve para cualquier gancho. La otra versión del avatar es el personaje `JugadorDoble` (animación propia en `DialogoIcono`, hoy con la misma imagen: basta cambiarla ahí). Primer caso: `Bosque_Inicio_Coop`. `validar_contenido.py` avisa si falta el diálogo, el personaje, la voz o un texto.
- **Personaje nuevo:** PNG redondo de 192 px, animación con su nombre en `DialogoIcono` y entrada en `Personajes`.
- **Objetos** (globales, carpeta 06_UI_y_HUD > Dialogos): DialogoFondo, DialogoPanel, DialogoIcono, DialogoNombre, DialogoTexto, DialogoContinuar.
- **Límite:** no pedir diálogos durante BossMuerte: la coreografía `Post` usa reloj propio y no se congela.
- **Escritura y voz (2026-12-22):** `Config.Escritura` {LetrasPorSegundo, PausaCorta, PausaLarga, SubidaPregunta}; `Voces.<Id>` {Sonido (prefijo), Tono, Variacion, CadaLetras, Volumen, LetrasPorSegundo (0 = el general)}; `Personajes.<Id>.Voz`. Un bloque JS en `Sistema_Dialogos` 5 parte la frase en renglones antes de escribirla y suena `<Sonido><vocal>.wav`. Primer toque completa la frase; el segundo avanza. Voz nueva: `Herramientas/audio/generar_voces_dialogo.py` (o 5 WAV propios a/e/i/o/u).
- **Saltar (2026-12-22):** `Config.Saltar` {Habilitado, Alto, Margen, Separacion}; objetos `DialogoSaltar` y `DialogoSaltarTexto`. Pone `Linea` = total de líneas y usa el cierre normal (también marca `UnaVez`). No sale en la última línea.
- **Arte:** DialogoPanel y DialogoPlaca en `assets/sprites/Interfaz/DialogoUI`.

## Bestiario (2026-12-22, prueba en juego pendiente)
- **Lógica:** `Menu_Bestiario` (enlazado en Menu Principal B > 6.7, antes del motor de menús); estado `Bestiario` en `MenuData`. Crea sus objetos al entrar y los borra al salir; estado en `Temporal.UI.Bestiario`.
- **Códice (2026-12-23):** este menú es ahora el Códice, con pestañas. Ver "Códice: mejoras y fusiones". `Silueta` pasó a `Secciones.<Pestaña>`.
- **Datos (`Datos.Bestiario`):** `Lista[]` {Clave, Tipo (Enemigo/Jefe), Nombre (clave de `Textos`), Requeridas, Oculto, Escala}, `Rejilla` (columnas, posición, paso, caja de la previa, texto; las filas se calculan solas), `Desliz` (Arriba/Abajo = zona visible, Fundido, Suavizado, Inercia), `Detalle` y `Silueta` (tinte de lo no descubierto). Es una lista y no una estructura para conservar el orden.
- **Criatura nueva:** 1) entrada en `Lista` con `Clave` = nombre del objeto en Game (o `Stats.General.Clave` si es jefe); 2) animación con ese nombre en `BestiarioPrevia` (sus fotogramas Idle); 3) textos `Bestiario_<Clave>_Nombre` y `_Descripcion` en es/en/pt. La celda nueva sale sola en la siguiente posición.
- **Progreso:** `Perfil.Progreso.Bestiario.<Clave>` = bajas. Suman `Combate_Enemigos` 1.2.14 (todos los enemigos, estén o no en la lista), `Combate_Generador` 5.10.7 (jefes) y la huida del dorado si recibió golpes (no puede morir). Descubierto = bajas >= `Requeridas`.
- **Deslizar (2026-12-22):** rejilla sin páginas que baja. Cada pieza de una celda lleva `Fila` (0, 1, 2…; -1 = no es de la rejilla; la celda también `Col`) y pertenece a `Grp_BestiarioFila`; el grupo 5 las mueve y las funde en los bordes. Con la ficha abierta la zona visible termina en `Ficha.Y`. Usa el `Escenario.Mapa.UmbralArrastre` del mapa.
- **Vistas:** `Perfil.Progreso.BestiarioVisto.<Clave>` = 1 al abrir una ficha descubierta. Ver "Marca de nuevo".
- **Ocultos ahora:** Gravitator, Phantasma y Hexaptero_Zafiro (solo salen en `Test`). Al usarlos en un nivel, `Oculto` = 0.

## Muerte de jefe con piezas rotas (2026-12-22)
- `Bosses.Muerte.Jefes.<Clave>.SufijoPiezaRota`: si `PiezasDestruidas` > 0, las animaciones de muerte usan `<nombre><sufijo>` (Tronco Aeronáutico: `PreDead_SinCanon`, `Dead_SinCanon`). Los `Restos` colgantes se borran al empezar a morir. Es un único sufijo por jefe: no distingue qué pieza falta si hay varias.

## Menú de Habilidades (2026-12-22)
- Los orbes se crean desde `Datos.HabilidadesDB.<Id>` {PosX, PosY = centro sobre la balda, Icono}; ya no están en el layout. Habilidad nueva = entrada + animación en `IconoHabilidad`.
- La ventana ocupa 16,864 688×400, el frente del mostrador (igual que Mejoras).

## Avisos de esquina (2026-12-22, prueba en juego pendiente)
- **Lógica:** `Interfaz_HUD` grupo 10. Cola `Temporal.UI.Avisos.Cola[N]`; se muestran de uno en uno con `AvisoIcono` (una animación por tipo). Lugar y tiempos en `ConfigGame.UI.Avisos`.
- **Lanzar uno desde otro sistema:** `Avisos.Cola[Avisos.N] = "<Tipo>"` y `Avisos.N + 1`. Tipo nuevo = una animación con ese nombre en `AvisoIcono`.
- **Bestiario:** cada `Intervalo` compara `Perfil.Progreso.Bestiario` con `Requeridas`. La primera pasada solo anota lo ya descubierto, sin avisar. Las entradas con `Oculto` 1 no avisan.

## Mesa de cartas (2026-12-22, prueba en juego pendiente)
- **Botín:** `TableroCartas` lo suelta cualquier élite (`Combate_Enemigos` 1.2.14, subevento de élite). Config en `ConfigGame.Combate.Colectables.DB.TableroCartas`: `Chance` (%, se multiplica por Suerte) y `MaxPorPartida`. Recogerlo suma `Temporal.UI.Mesa.Pendientes`.
- **Mesa (`Interfaz_MesaCartas`):** fases Abrir > Reparto > Barajar > Elegir > Girar > Revelar > Cierre. Tiempos, cambios, arco y posiciones en `ConfigGame.UI.MesaCartas`.
- **Sin lista propia de mejoras:** usa el generador, `CartaMejora`, el efecto y el cierre de la subida de nivel (`Temporal.UI.SubidaNivel.Fase` = "Mesa" y después "Confirmando"). Una mejora nueva añadida a la DB de mejoras sale también aquí. El número de cartas sale de `ConfigGame.UI.SubidaNivel.Tarjetas`.
- **Orden al azar (solo aquí):** con `Mesa.Fase` = "Abrir", `Jugador_HabilidadesMejoras` 5.11-4.13 mezcla `Slots.Lista` antes de rellenar las cartas (incluida la de fusión). La subida de nivel normal mantiene habilidad, pasiva, instantánea.
- **Prueba rápida:** `Chance` = 100.

## Anuncios con recompensa (2026-12-22, DESACTIVADO)
- **Interruptor:** `Datos.Anuncios.Habilitado` (0 ahora). Con 0 no se crean los botones ni se ofrece revivir.
- **Lugares (`Datos.Anuncios.Lugares.<Id>`):** `Habilitado`, `MaxPorDia`, `MaxPorPartida` (0 = sin tope), `EsperaSegundos`, `Economia` + `Cantidad` (premio en `Perfil.Economia.<Economia>`; vacío = el premio lo da otro sistema). Hoy: `MenuMonedas` y `Revivir`.
- **Lugar nuevo:** 1) entrada en `Lugares`; 2) botón en `MenuData` con campo `Anuncio` = Id y `Accion` = el propio menú, o `Temporal.Anuncios.Solicitud` = Id desde eventos; 3) si el premio no es economía, leer `Temporal.Anuncios.Estado` = "Completado" con `Temporal.Anuncios.Lugar` = Id (dura un fotograma).
- **Proveedor:** `Datos.Anuncios.Proveedor` = "Simulado" (pantalla de prueba de `DuracionSimulada` s). Para anuncios reales: instalar la extensión AdMob, poner el App ID, y añadir en `Sistema_Anuncios` grupo 3 un evento hermano para "AdMob" que cargue y muestre el vídeo y ponga `Estado` en "Completado" solo al recibir la recompensa, o en "Fallido".
- **Revivir:** `Interfaz_DerrotaVictoria` 3, estado `RevivirAnuncio`. Se ofrece cuando ya no quedan resurrecciones de la mejora Revivir y usa su misma reaparición.
- **Guardado:** `Perfil.Anuncios.<Id>` {Dia, Usos, Ultimo}. Usa el reloj del dispositivo.

## Campos opcionales en datos (2026-12-22)
- En GDevelop un hijo de variable que no existe se lee como `0` (texto `"0"`), no como `""`. `Campo != ""` sobre un campo que falta sale VERDADERO.
- Regla: antes de comparar un campo opcional, condición `VariableChildExists2(<entrada>, "Campo")`.
- Comprobación: `python3 Herramientas/validar/validar_campos_opcionales.py` (desde la raíz; debe decir `OK`).

## Marca de "nuevo" (2026-12-22, prueba en juego pendiente)
- **En un botón:** se publica `Temporal.UI.Novedades.Cuenta.<Accion del botón>` (> 0 = marca). `Interfaz_Indicadores` grupo 3 la dibuja en cualquier botón del menú principal con esa `Accion`; no hay que tocarlo para añadir otro menú. Hoy publican Bestiario (fichas sin ver), Mejoras (compras posibles) y Habilidades (desbloqueos posibles). Los tres se cuentan en `Interfaz_Indicadores` 3.1 y se dibujan en 3.2, después de las transiciones, cuando `Temporal.UI.Novedades.Menu` difiere del menú actual. Menú nuevo con marca = un evento más en 3.1. No contar desde los selectores (grupo B): corren antes del cambio de menú y la marca se queda puesta.
- **En una celda:** la crea su propio menú (`MarcaNuevo` con `Clave` rellena) y la borra al salir o al ver la ficha. `Menu_Bestiario` grupos 2, 4 y 7 son el ejemplo.
- **Ajustes:** `Datos.UI.Indicadores.Novedad` (posición en botón y celda, pulso). Arte: `Herramientas/arte/generar_marca_nuevo.py`.

## Aviso de poca vida y sacudida (2026-12-22, prueba en juego pendiente)
- **Borde rojo:** `Efectos_Feedback` 5.5, ajustes en `ConfigGame.AudioCamara.Feedback.VidaBaja` (Ancho, Bandas, Color, OpacidadMax, Reposo, Fundido, Habilitado). Dibuja en `VFX_Vignette`. Umbral y ritmo son los del sonido de latido: `Sonido.VidaBaja.Umbral` e `Intervalos.Latido`.
- **Sacudida:** `Perfil.Opciones.Sacudida` (1/0), botón en Opciones > General. Con 0 no arranca ninguna sacudida (todas pasan por el gestor de `Efectos_Feedback` 2).

## Elegir enlazados sin origen (2026-12-22)
- `Elegir los objetos enlazados a X` no filtra nada si no hay ningún X en escena, y un `Borrar` detrás borra TODAS las instancias. Antes hay que tener X elegido (Para cada objeto, colisión, Crear o una condición sobre X). Lo comprueba también `validar_campos_opcionales.py`.
- `VFX_LuzUniversal`: no hace falta borrar la luz al borrar su dueño; `Efectos_Luces` limpia las huérfanas.

## Sprites que se pueden cambiar sin descolocar (2026-12-23, prueba en juego pendiente)
- **Selector:** `TarjetaUniverso`, `SpriteEscenario` y `FlechaNivel` se colocan por su centro (`SetCenter`). Deben tener el centro automático; el origen no importa. Tamaño del nodo: `Escenario.Mapa.Nodo.Alto`.
- **Partida:** el origen sí importa en proyectiles y zonas: ponlo en el centro del dibujo. Una animación nueva de `ProyectilesJugador` necesita máscara de colisión (vacía = no golpea).

## Efectos de curación y crítico (2026-12-23, prueba en juego pendiente)
- **Curación:** `Temporal.Combate.Curacion.VFX = 1` pide el efecto; lo pide `Jugador_HabilidadesMejoras` 7.4 junto al número verde, así que toda fuente que sume a `Curacion.Pendiente` lo tiene. Ajustes en `ConfigGame.AudioCamara.Feedback.Curacion` (`Activo, Duracion, Escala, Fundido, Opacidad, Z`). Una sola instancia.
- **Crítico:** `Combate_Dano<Enemigo/Jefe/Pieza>` publica `PeticionDano.UltimoCritico` (0/1) como `UltimoTotal`; quien crea el impacto lo lee después del Link. Animación en `ConfigGame.Combate.Critico.AnimImpacto`.
- **HojaHades:** animación por nivel en `Mejoras.DB.HojasHades.Niveles[].Animacion`.

## Líneas de constelación (2026-12-23)
- Las líneas salen de `Datos.Escenarios.DB.<Id>.SiguienteDesbloqueo` (también deciden qué se desbloquea). Se dibujan activas si el destino está desbloqueado.
- Aspecto en `Escenario.Mapa.Ruta` (`Grosor*`, `Color*`, `Opacidad*`, `GrosorHalo`, `OpacidadHalo`, `Margen` = hueco alrededor de cada estrella). Niveles apagados: `Escenario.Mapa.Escalas.Bloqueado`, `Nodo.OpacidadBloqueado`, `Escalas.EtiquetaAviso`.
- Nivel nuevo en la constelación: entrada en la DB, textos `Escenario_<Id>_Nombre/_Descripcion` (es/en/pt) y añadir su Id al `SiguienteDesbloqueo` de la estrella anterior.

## Fusiones y luces de habilidades (2026-12-23, prueba en juego pendiente)
- Once fusiones en `Mejoras.Fusiones` (r80: Quiste de Magma tiene dos); `NivelCatalizador` = `MaxNivel` del catalizador. Al elegir una, `Jugador_HabilidadesMejoras` 4.18 suma 1 también a `NivelPorMejora[Base]`: así los disparos (que leen ese nivel) usan `Patrones[P].Niveles[3]` sin eventos propios.
- **Fusión nueva:** ver «Añadir una mejora o una fusión (r77)». Si cambia de aspecto, una línea en `Herramientas/arte/generar_variantes_fusion.py`.
- Campos nuevos en `Niveles[]`: disparos `Animaciones` (lista; cada bala del abanico usa la siguiente; vacía = la del patrón); Esferas `Animacion`, `Estado`; Plaga `Animacion`, `NubeEscala`, `NubePotencia`, `NubeCura`; Detonador `Animacion`, `AtraccionRadio`, `Mecha`.
- **Luz de habilidades** (`Efectos_Luces` 4b): la habilidad escribe `Luz.Perfil` desde `Niveles[].LuzPerfil`, clave de `Luces.Habilidades`. Cambiar de perfil rehace la luz. Objeto nuevo: variable `Luz`, grupos `Grp_ConLuz` y `Grp_PerfilLuzHabilidad`. Las balas usan el perfil con el nombre de su animación si existe en `Luces.Proyectiles.Jugador`; si no, el de `Patron.Tipo`.

## Códice: mejoras y fusiones (2026-12-23, prueba en juego pendiente)
- El menú `Bestiario` (nombre interno sin cambiar, por el guardado) se muestra como "Códice". Sus pestañas son `Datos.Bestiario.Secciones`: `CodiceCriaturas`, `CodiceMejoras`, `CodiceFusiones`, cada una con {Conteo y Pista (claves de `Textos`), Progreso (1 = enseña "x/y" en la celda), Silueta (tinte de lo no descubierto), tamaños de texto}.
- **Una sola lista:** `Datos.Bestiario.Lista[]` lleva también {Seccion, Descripcion, Detalle, Base, Catalizador}. Todas las entradas tienen todos los campos (vacíos si no aplican).
- **Mejora o fusión nueva:** el Códice se rellena solo desde `Datos.Mejoras`; ver «Añadir una mejora o una fusión (r77)». En la lista guardada solo hay criaturas y jefes.
- **Pestañas con icono:** objeto `CodicePestana` (animaciones `<Clave>` y `<Clave>Sel`), colocado con `Datos.Bestiario.Pestanas` {X, Y, PasoX, Escala, MarcaX, MarcaY} y `Secciones.<Clave>.Orden`. El título dice la pestaña abierta.
- **Pestaña nueva:** entrada en `Secciones` (con `Orden`) + línea en `Herramientas/arte/generar_codice_pestanas.py` y sus 2 animaciones + texto `Btn_<Clave>` + una línea a 0 en `Interfaz_Indicadores` 3.2.7. Con 4 o más hay que bajar `PasoX` y la escala.
- **Progreso:** `Perfil.Progreso.Bestiario.<Id>` suma 1 cada vez que se elige (`Jugador_HabilidadesMejoras`, ApplyMejora). Mismo campo que las bajas: una mejora no puede llamarse igual que una criatura.
- Una fusión sin descubrir enseña su receta; cada ingrediente sale como "???" hasta haberlo elegido alguna vez.

## Tutorial (2026-12-23, prueba en juego pendiente)
- Nivel `Datos.Escenarios.DB.Tutorial` (fondo del Bosque, sin jefes). Es un **nivel guiado**: campo `Guiado` = 1. Cada paso es un tier: `Tiers[i].Dialogo` (texto) y `Tiers[i].Meta` {Tipo: Mover/Derrotar/Mejora/Habilidad/Fin, Cantidad, Espera}. `Espera` = segundos de juego entre cumplir el objetivo y el paso siguiente (Habilidad 4, para ver volar y explotar la esfera). Lógica en `Sistema_Tutorial` (antes de `Sistema_EstadosGame`).
- Paso nuevo = un tier con `Meta` y `KillsRequeridas` 9999. Objetivo nuevo = una rama que ponga `Temporal.UI.Tutorial.Meta` = "Cumplida". Otro nivel guiado = `Guiado` 1 y sus tiers, sin tocar eventos; `validar_fusiones.py` lo comprueba.
- Saltar pone `MenuEstado` = "Saliendo" (`Combate.Tiempo.Escalas.Saliendo` 0, HUD como en Jugando): la partida queda congelada durante la transición.
- `MenuData.Jugando.Botones` son botones durante la partida: solo se arman si el toque empieza encima. `Sistema_EstadosGame` 1.6 los borra al pasar a Victoria o Derrota.
- `Datos.Tutorial.Nivel` = nivel que abren "Comenzar" y Opciones > Tutorial. Se abre con "Comenzar" mientras no exista `Perfil.Progreso.Dialogos.Tutorial`; siempre desde Opciones > Tutorial (`Menu_SelectorMapa` 1.3). Terminar, saltar o salir lo marca como visto.
- **Nada antes de tiempo:** el objetivo (`Meta`) se carga cuando ya ha salido el diálogo del paso. Hasta el paso Mejora la XP se queda a `Datos.Tutorial.XPReserva` de subir de nivel (`Temporal.Jugador.Mejoras.XPTope`, 0 = sin tope, se aplica en `Recompensas_Colectables` al sumar XP); hasta el paso Habilidad la energía se queda en 0. Al cumplir un objetivo dejan de salir enemigos hasta el paso siguiente. En niveles guiados no salen hadas ni el enemigo dorado.
- **Objetivo en pantalla:** `TextoObjetivo` con `Textos.Tutorial_Meta_<Tipo>` y el progreso. Posición en `ConfigGame.UI.Objetivo`.
- **`Tiers[i].Dialogo`** es un campo opcional para cualquier nivel (`Combate_Generador` 3.2.6). El Bosque lo usa en los tiers 2, 3 y 6.
- **Primero el enemigo, luego el diálogo:** si `Datos.Dialogos.DB.<Id>` tiene `Enemigo` (nombre del objeto), el diálogo del tier espera en `Temporal.Generador.Dialogo` a que ese enemigo sume `Datos.Dialogos.Config.Enemigo.Visible` (1,5 s) dentro de la pantalla, a más de `EnemigoMargen` px del borde (`Combate_Generador` 3.2.8). Sin `Enemigo` sale al momento.
- Un nivel sin jefes acaba su barra de progreso en el último tier (`Interfaz_HUD` 8.2.2).

## Menú de prueba (2026-12-23, TEMPORAL)
- Se activa y se apaga solo con 10 toques en el título del juego (Inicio o Principal; `Escenario.Debug.ToquesMin`). No se guarda. Opciones: "XP rápida" (`MultXP`) y "Ver niveles" (enseña y desbloquea solo los niveles con `Prueba` = 1, hoy `Test`; **el desbloqueo sí queda en el guardado**). Pausa: "+1 nivel", "+1 oleada", "Al jefe".
- **Quitar:** `Sistema_DebugMenu` y `Sistema_DebugJuego` con sus enlaces, `Escenario.Debug`, los botones con `SiDebug` en `MenuData`, sus textos `Btn_Debug*`, el evento `SiDebug` de `Interfaz_MotorMenus` y el de `Escenario.Debug.Niveles` en `Menu_SelectorMapa`.

## Racha de experiencia (2026-12-23, prueba en juego pendiente)
- `ConfigGame.AudioCamara.Sonido.RachaXP` {PasosMax, Semitonos, Ventana}: cada orbe seguido suena un paso más agudo; tras `Ventana` segundos sin orbes vuelve al tono base.

## Orden de capas en `Game` (2026-12-23, prueba en juego pendiente)
- **Capa "UI":** avisos sobre la partida 8 (alerta de jefe, cuenta atrás, aviso de esquina, objetivo del tutorial; campo `Z` de cada config), botones y fondo de pausa 9-10, mejoras en pausa 12-13, cartas 25-26, diálogos 2000. Regla: algo que se ve durante la partida va por debajo de 9.
- **Ley de Interfaces:** esos avisos están en el grupo `UI_HUD_Avisos` y se ven según `ConfigGame.UI.Modos.<Modo>.Avisos`. En Pausa, cartas, Opciones, Victoria y Derrota están ocultos. Aviso nuevo = añadirlo al grupo y darle Z 8.
- **Capa base:** enemigos y jefes 0, colectables 3, marcas 5, habilidades 4-8, disparos del jugador 8, impactos 11, números 13, efectos de jefe 14, jugador 15, curación 16, disparos enemigos 17, hadas 40, barras de pieza 120. Colectables, números y disparos enemigos salen de `ConfigGame.Combate.Capas`.

## Variables por carpetas (2026-12-23, ronda 37)
- **Regla:** una estructura con muchos valores sueltos se parte en subestructuras por tema (`Escenario.Mapa.Zoom.Max`, no `ZoomMax`). Las entradas de las DB (`Tiers[]`, `Mejoras.DB`, `Emisores`, presets de VFX...) no se parten: su esquema es plano a propósito.
- Carpetas actuales:
  - `Escenario.Mapa`: Vista, Zoom, Escalas, Nodo, Limites, Progreso (`Completado`, `NuevoDesbloqueo`, `Destino`, `VolverAMapa`), Panel, Ruta, Desbloqueo.
  - `ConfigGame.UI.Combo`: Nacimiento, Hito, Shake, Giro, Onda, Escala, Impulso, Ascenso, Color, Pos, Mostrar, Dorado, Hitos, Sonido. `Temporal.UI.Combo`: Pos, Escalas, Tiempos, Movimiento, Texto, Estado.
  - `ConfigGame.UI.Confeti`: Canon, Fisica, Pieza, Emision. `ConfigGame.UI.RecompensasFin`: Origen, Destino, Vuelo, Monedas, Pulso.
  - `ConfigGame.Combate.Zona`: Carril, Lluvia, Marca, Prediccion, Margen. `ConfigGame.Combate.Bosses.Recompensa`: Absorcion, Flotar, Fragmento, Texto.
  - `Temporal.Combate.Boss.Estado`: Ataque, Apuntado, Marcas, Pieza.
  - `Temporal.UI.Bestiario`: Lista, Toque, Receta, Iter, Conteo. `Temporal.UI.Dialogo.Escritura` (la usa el bloque JS de `Sistema_Dialogos`). `Temporal.UI.HUD`: Reloj, XP, Boss. `Temporal.UI.RecompensasFin`: Destino, Monedas, Sonido.
  - `Temporal.Sonido.Ultimo.<Nombre>`: último instante de cada sonido con intervalo; el mismo `<Nombre>` va en `AudioCamara.Sonido.Intervalos`.

## Cinta FUSIÓN / FUSIONABLE y flechas del mapa (2026-12-23, prueba en juego pendiente)
- **Cinta:** `Jugador_HabilidadesMejoras` 5.2.4 escribe `Temporal.UI.Tarjetas.Fusion.Sello` ("Fusion", "Fusionable" o vacío) y crea `CartaSello` + `CartaSelloTexto`; `Interfaz_Ventanas` 3.9 los pega al borde de arriba de su carta. Ajustes: `ConfigGame.UI.SubidaNivel.Sello`. Cinta nueva = animación en `CartaSello`, texto `UI_<Id>` y PNG `Sello_<Id>.png` en `assets/sprites/Interfaz/CartaMejora`.
- **Flechas:** `Menu_SelectorMapa` 1.11.4 crea una `FlechaNivel` (variable `Nodo`) en cada nivel visible y desbloqueado que no tenga ya abierto ninguno de sus `SiguienteDesbloqueo`. No hay que configurar nada al añadir niveles.
- **Música del Bosque:** `Herramientas/audio/generar_musica_5.py` (sustituye a la v4). Sonidos de esta ronda: `Herramientas/audio/generar_sfx_6.py`.

## Ventana de pausa y resultados (2026-12-23, prueba en juego pendiente)
- **Pausa:** `Interfaz_Ventanas` 1 ajusta alto y centro de `PausaFondo` a los botones sin `PosManual` del estado (Pausa, Opciones, General, Sonidos o uno nuevo). `ConfigGame.UI.PanelPausa` {Margen, Suavizado}; `MenuData.<Estado>.Layout.PanelArriba` = contenido por encima del primer botón (Sonidos: 458). Límite: no hay desplazamiento; caben unos 8 botones con separación 120.
- `PausaFondo` usa `Marco_Panel.png` en nueve partes (esquinas fijas).
- **Resultados:** fondo `Panel_Resultados.png` (720x1280, cajas pintadas, sin texto). Centros de cada texto en `ConfigGame.UI.Resultados`; si se mueve una caja, cambiar también `Herramientas/arte/generar_paneles.py`. El título sale de `Datos.UI.FinPresentacion.Resultados[Tipo]`.
- **Ventana nueva** (`Temporal.UI.Ventanas.<Id>`): necesita `Preset` = `Datos.UI.Ventanas.Config.<Id>.Preset`. Sin él, GDevelop escribe "Unknown easing identifier: 0".

## Fondos por capas de los menús (2026-12-24, prueba en juego pendiente)
- `Menu_FondosVivos` + objeto `FondoObjeto` (Menu Principal). Datos: `ConfigGame.UI.FondosVivos.Estados.<MenuEstado>.<Id>`; se crean al entrar en el menú y se borran al salir. Hoy: Habilidades (12) y Mejoras (7).
- Objeto nuevo = una entrada con todos los campos + animación `<Anim>`; opcionales `<Anim>_Gesto` (al azar cada `EsperaMin`-`EsperaMax` s) y `<Anim>_Toque`. `Bucle` > 0 = capa que se desplaza sin fin (con `Copias` 2). `Sonido`: Objeto, Maquina, Arbol o Gato.
- Las capas y su posición salen de `Herramientas/arte/generar_fondos_vivos.py`, que lee `Fondo/Tienda.png` y `Fondo/A-Menu de mejoras.png`: ya no se cargan en el juego, pero son el original. No borrarlos.

## Portales de invocación (2026-12-24, prueba en juego pendiente)
- Primitiva `Invocacion`: S2a elige patrón (sin repetir familia seguida), fija X/lado/altura en `Temporal.Combate.Boss.Invocar` y llama a `Combate_SpawnPatron` con `EsInvocacion` = 2 (solo abre portales); S2b, tras `AvisoPortal` s, lo llama con 1 y la formación sale por esos mismos sitios.
- `PortalInvocacion`: semilla que sale del jefe, portal en el borde y cierre. Son de todos los jefes: eventos en `Combate_Portales`, config en `ConfigGame.Combate.Portales` (r66; antes `Bosses.PortalInvocacion`). Un jefe nuevo con `Invocacion` lo usa sin más; necesita el campo `AvisoPortal`.

## Cielo y fondos en movimiento (2026-12-24, prueba en juego pendiente)
- `FondosVivos.Estados` se elige ahora por `MenuData.<Estado>.AnimacionFondo` (antes por estado): `Tienda`, `Mejoras`, `Opciones` (vale para Opciones, General y Sonidos), `Universos`, `Creditos`.
- Mapa: `Datos.Paginas.Config.Movimiento` (deriva de estrellas, órbitas por animación, luna de cada `Planeta`, latido de niveles, anillo de bloqueados). `DecoUniverso.Deco.Tipo`: 1 estrella, 2 órbita, 3 anillo, 4 luna.

## Pistas de fusión en las cartas (2026-12-24, prueba en juego pendiente)
- "Descubierta" = `Perfil.Progreso.Bestiario[IdFusion] >= 1` (se suma al elegirla; ya se guardaba). No hay variable nueva de guardado.
- `Jugador_HabilidadesMejoras` 5.1.2.5: sin descubrir, las cartas de los ingredientes no dicen nada; descubierta (y no obtenida en esta partida), ambas muestran cinta "Fusionable", icono de la pareja (apagado si no la llevas) y "Se fusiona con: X (Nv a/b)". La carta de fusión enseña los dos iconos y, si es la primera vez, la cinta `UI_FusionNueva`.
- Iconos: objeto `CartaFusionIcono` (animación = `Mejoras.DB[Id].Icono`), colocados por `Interfaz_Ventanas` 3.9 según `ConfigGame.UI.SubidaNivel.IconoFusion` {X, Y, Tam, Sep, Z}. Fusión nueva: no requiere nada más.

## Mapa: estrellas, fusiones insinuadas y ancho de botones (2026-12-24, prueba en juego pendiente)
- Arte del mapa: `Herramientas/arte/generar_mapa_estrellas.py` (nodos animados `Nivel_Estrella_*`, `Nivel_Bloqueado_*` y capas `Deco_Brillo_0..2`, sacadas de las estrellas pintadas de `FondoPagina/Fondo.png`; volver a ejecutarlo si cambia el fondo).
- Capas: `Datos.Paginas.DB.<Universo>.CapasBrillo` (0 = ninguna) → `DecoUniverso` Tipo 5; ritmo en `Paginas.Config.Movimiento.Brillo`.
- Fusión sin descubrir: la carta muestra cinta, icono "?" y `UI_FusionPista` (sin nombrar la pareja) en la base si `Fusiones[Id].Pista` = 1, o si ya llevas el otro ingrediente. Fusión nueva: poner `Pista` 0 o 1.
- Botones: los apilados (sin `PosManual`) miden al menos `Datos.UI.Boton.AnchoColumna`; `Botones[i].AnchoMin` opcional para los colocados a mano.
- 2026-12-24: estado `Principal` (vale para Principal, Inicio e Intro). Capas generadas por `Herramientas/arte/generar_menu_principal.py`; si cambia el dibujo del menú, volver a ejecutarlo (las cajas de los personajes y el centro de la luna están al principio del script).

## Peso de fusiones y campos de ataque nuevos (2026-12-24, prueba en juego pendiente)
- `ConfigGame.Combate.Mejoras.AyudaFusion` {PorNivel, PorEspera, EsperaMax, PremioCura}: `Jugador_HabilidadesMejoras` 4.4.12 suma al peso de Base y Catalizador (niveles de la pareja × PorNivel + `Temporal.Jugador.Mejoras.Espera[Id]` × PorEspera). El catalizador solo recibe ayuda si ya llevas la base sin fusionar. Fusión nueva: nada que añadir.
- Primitiva `Disparo`: `AnguloBase` obligatorio (0 con Modo "Apuntado"/"Predictivo"; con "Fijo", el ángulo central: 90 = abajo, y el brazo se queda ahí).
- `Barrido`: `Aviso`, `Retroceso`. `Rafagas`: `AvisoRafaga`, `Fijado` (s que se planta antes de disparar). `Abanico`: `DesvioOnda` (grados entre ondas). `BarridoBrazos`: `RetardoRoca`.
- `Disparo` con Modo "Fijo": `BarridoBrazo` (grados, 0 = quieto) y `BarridoVel` mueven el brazo; el disparo usa el ángulo real de la pieza.

## Menú con diálogo al volver, y pestañas del Códice (2026-12-26)
- **Volver a un menú con diálogo:** `Sistema_EstadosGame` (al Salir, fuera del tutorial) escribe `Escenario.Mapa.Progreso.VolverAMenu`: "Mejoras" en la primera derrota, "Habilidades" con el primer fragmento (manda este). El Menu Principal abre ese menú y pide `Datos.Dialogos.AlVolver.<Menu>` (`UnaVez`, queda en `Perfil.Progreso.Dialogos`). Sus iconos siguen visibles detrás (selector de Mejoras 1.8 y de Habilidades 1.7). Otro caso = un valor nuevo, su entrada en `AlVolver` y su visibilidad.
- **Fuente del slider:** `NotoSansJP-Thin.ttf` está recortada a latín y símbolos; para japonés habría que volver a poner la completa.
- **Fusion.Pareja:** la carta de fusión copia la receta aquí. `Fusion.Receta` es el valor de los bucles sobre `Mejoras.Fusiones` y solo se lee.
- **Pestañas del Códice:** `Herramientas/arte/generar_codice_pestanas.py` pone el arte dibujado (64 px) sobre un fondo de 76 px como el de las celdas; "Sel" con borde dorado, normal azul y apagada.

## Dónde ajustar (2026-12-27)
Contenido nuevo = una entrada de datos; los ajustes viven en estas carpetas de variables.
| Qué | Variable (escena Game salvo indicación) |
|---|---|
| Mejoras y niveles (el 4.º nivel de una base es su fusión) | `Datos.Mejoras.DB`, recetas en `.Fusiones` |
| Disparos fusionados o no | `ConfigGame.Combate.Disparos.Patrones.<P>.Niveles` |
| Habilidades | `ConfigGame.Combate.Habilidades.DB` y global `Datos.HabilidadesDB` |
| Botón de habilidad | `ConfigGame.UI.BotonHabilidad` (`FuegoEscala`, `Tapado`, `Indicador`); tamaño y sitio en la instancia `IconoHabilidadBoton` (capa UI) |
| Música | global `Datos.Musica` (`Contextos` = pistas, `Estados` = qué menú usa cuál) |
| Diálogos | global `Datos.Dialogos` (`DB`, `AlVolver`) y `Textos` |
| Fases, núcleo y ataques alternos de un jefe | `ConfigGame.Combate.Bosses.Fases.<Jefe>.F1..F3` |
| Enemigos, patrones, jefes | `ConfigGame.Combate.Enemigos`, `.Bosses`, `ConfigGame.Generador.Patrones` |

- **Música:** con un diálogo encima manda el menú de fondo (`Temporal.Musica.Menu`). `vigilar()` reinicia cualquier pista en bucle que lleve 1 s callada.
- **Trampa:** lo que capture posiciones base de textos al empezar la escena va antes que cualquier evento que los mueva.

## Jefes por fases, enemigos del bosque nocturno y final de ataques (2026-12-28, prueba en juego pendiente)
- **Ataques al morir el jefe:** `Temporal.Combate.Tiempo.Resto` = 1 durante la cinemática de muerte. Proyectiles, marcas, portales y objetos que caen siguen su curso sin hacer daño; lo que no caduca solo recibe `Bosses.Muerte.RestoAtaque` s y se desvanece en `Desvanecer` s. Los enemigos invocados se marchitan.
- **Fases por datos:** `ConfigGame.Combate.Bosses.Fases.<TipoIA>.F1..F3` {Sufijo, NucleoCerrado, Alternar}. Animaciones del jefe: `Idle`, `Ataque`, `Invocacion` + sufijo (`_F2`, `_F3`) y `Dead`. `NucleoCerrado` 1 = solo recibe daño en Descanso y usa `<sufijo>_Abierto`. `Alternar` 1 = no repite la `Clase` ("Area" / "Dirigido") del ataque anterior.
- **Opcionales de cualquier ataque:** `Eco` {Tipo, Zona "Jugador"/"Jefe", Cadencia, Cantidad, Cono, FaseMin} suma un segundo ataque; `Oscurecer` 1 usa la viñeta `JefeOscuro`. `Disparo`: `ConoPorRafaga`, `CantidadPorRafaga`.
- **Proyectiles** (`Proyectiles.DB`): `Desvanecer` (s finales sin daño), `Crecimiento` (escala/s) hasta `EscalaMax`.
- **Enemigos:** `TipoIA` "Zigzag" (Zafiro; `ProbPicado`), "Semillero", "Mortero", "Enredadera", "Enjambre". Datos en `Enemigos.DB.<Objeto>`; lógica en `Enemigo_<Nombre>`, enlazado desde `Combate_Enemigos` 3.
- **Ajustes de los nocturnos (r62):** Polilla: `RadioOrbital` ± `RadioVar`, nunca menos de `RadioMin` del jugador mientras orbita; se acerca a `VelAcercar`, vuela como mucho a `VelVuelo` y `TiempoOrbita` cuenta al llegar a la órbita. Hongo: `CaidaXMin/XMax/YMin/YMax` limitan dónde caen las esporas. Son campos sueltos porque `Combate_EnemigosInit` solo copia números directos de cada grupo, no subcarpetas.
- **Sprites largos que giran (Enredadera):** GDevelop gira sobre el punto *Centro*, no sobre el *Origen*. Origen y Centro deben estar los dos en la punta (32,314), también en los fotogramas que la sustituyan; la imagen debe medir más que `Alcance` / 2,5.
- **Piezas con `EscudoJefe`:** mientras vivan, las balas atraviesan el cuerpo del jefe y llegan a la pieza. Con `NucleoCerrado` el cuerpo sí las para.
- **Entrada de jefe (r69):** espera a que caigan los enemigos; los que están en pantalla nunca se borran. A los `Generador.Limites.EsperaJefe` s (6) se retiran solo los que quedaron fuera de cámara y, ya sin enemigos, se desvanecen las balas y los colectables van al jugador. Vale para todos los jefes.
- **Anadir un jefe o cambiar un umbral:** ejecutar `python3 Herramientas/validar/validar_niveles.py`. En cada nivel los jefes van en orden de `PuntuacionUmbral` y solo el ultimo lleva `EsFinal` = 1; el umbral del final debe quedar por encima del ultimo `Tiers[].DistanciaUmbral` para que se jueguen todos los tramos. Si se cruzan dos umbrales a la vez sale primero el que va antes en la lista.
- **Carpetas:** ver "Orden del contenido" (r66).
- **Luz por objeto:** `AudioCamara.Luces.Enemigos.<Objeto>` + grupo `Grp_PerfilLuzEnemigo` + variable `Luz`.
- **Cambiar el arte provisional:** sustituir `<Objeto>_<Anim>_<nn>.png` en la carpeta del objeto (ver "Orden del contenido") sin renombrar las animaciones. Puntos que usan los eventos: `Nucleo`, `Rama1`, `Rama2` (jefes), `Boca` (`RamaGuardian`).
- **Nivel de prueba:** `TestNoche` (oculto; "Ver niveles" del menú de prueba). Un enemigo por tramo y los tres jefes seguidos (620, 700, 800), en el mismo orden que `BosqueNoche`.

## Orden del contenido (2026-12-28, r66)
| Qué | Eventos externos | Objetos (`Game`) | Imágenes (`assets/sprites/`) |
|---|---|---|---|
| Enemigo | `03_Enemigos/Constelacion1/<nivel>` con hoja `Enemigo_<Nombre>` solo si los datos no bastan (`03_Enemigos/Por datos`) | `03_Enemigos/Constelacion1/<nivel>` | `Enemigos/Constelacion1/<nivel>/<Objeto>` |
| Jefe | `04_Bosses`: `Combate_Bosses` (núcleo, decisión, estados), `Bosses_Ataques` (primitivas), `Bosses_Piezas`; ningún jefe necesita hoja propia desde r88 | `03_Enemigos/Constelacion1/<nivel>/Bosses` | `Jefes/Constelacion1/<nivel>/<Objeto>`; compartido en `Jefes/Comunes` |
| Ambiente | `05_Nivel/Fondo`: `Efectos_Parallax` | `04_.../Parallax/Constelacion1/<nivel>` | `Escenarios/Ambiente/Constelacion1/<nivel>` y `Escenarios/Fondos` |
| Portales y formaciones | `05_Nivel/Aparicion` | `05_VFX_y_Feedback/Bosses/Comunes` | `Jefes/Comunes/PortalInvocacion` |
| Mejora / habilidad | `01_Jugador/Mejoras`, `01_Jugador/Habilidades` | `02_Armas_y_Proyectiles/Mejoras` o `Habilidades` | `Mejoras/<Objeto>` o `Habilidades/<Objeto>` |
- **Enemigo nuevo (r87):** sin eventos. Copia de un enemigo parecido en sus mismos grupos, o paquete (`Paquetes.md`). Solo un comportamiento nuevo necesita hoja `Enemigo_<Nombre>`, grupo `IA_<Nombre>` y enlace en `Combate_Enemigos` 3.
- **Las DB (`Enemigos.DB`, `Escenarios.DB`, `Mejoras.DB`...) siguen planas:** los eventos las leen por clave (`DB[Nombre]`); meter subcarpetas rompería esas lecturas.
- **Índice de "Repetir":** declararlo como variable local del propio evento. Sin declarar, la expresión entera vale 0 (así caían las esporas del Hongo en el borde). Lo comprueba `validar_campos_opcionales.py`.

## Hexáptero Primigenio (`Hexaptero_Primigenio`) y primitiva Vuelo (2026-12-28, r66, prueba en juego pendiente)
- **`Vuelo`** (`Bosses_Ataques`): el ataque lleva `Rutas` = pool de `ConfigGame.Combate.Bosses.Rutas.Pools.<Pool>.F1..F3`; cada nombre es una lista de pasos en `Rutas.DB`. Paso {Tipo, X, Y, Velocidad, Preparacion, Aviso, Golpe}: `Punto` (X desde el centro, espejo al azar), `Salto` (reaparece fuera), `Jugador` / `Lateral` (embestida: mira durante `Preparacion`, fija la dirección, marca el carril durante `Aviso` y sale). Giro, tolerancia, rampa y estela en `Rutas.Ajustes` y `Rutas.Estela`.
- **Jefe volador:** `Stats.Movimiento.Vuelo.Activo` = 1 → vaivén entre ataques (AmpX/Y, FrecX/Y), inclinación y `Stats.IA.Flags.SinContacto` = 1 salvo en el golpe (`Jugador_Control` 5.3.1 lo respeta). Si muere fuera de pantalla vuelve dentro.
- **Campos opcionales nuevos (si faltan, todo sigue igual):** cualquier ataque: `Encadena` {Ataque, FaseMin}. `Disparo`: `ConoAlterno`, `CantidadAlterna` (se suman en las ráfagas pares), `RafagasPorFase`. `Invocacion`: `OleadasPorFase`. `Circulos`: `Aceleracion` (cadencia creciente) y `GiroCuerpo` (animación `Vortice`).
- **Ataques:** VueloDepredador, PicadoPrimigenio (F3 = `PicadoDoble`), TormentaAlas, LlamadoColonia (F2+, encadena picado), VorticeHexaptero (F2+, encadena `SalidaVortice`). Fases por `Bosses[].UmbralFase2/3` del nivel (65 / 30).
- **Animaciones que debe tener el arte definitivo:** `Idle, Vuelo, Aviso, Picado, Ataque, Invocacion, Vortice` + sufijo `''`, `_F2`, `_F3`, y `Dead`. Origen y Centro (165,156), punto `Nucleo` (165,180), 330x276, cabeza hacia abajo. `EstelaJefe`: `<TipoIA><sufijo>`.

## Bosque Hexa: Eclipse y ambiente nocturno (2026-12-28, r66, prueba en juego pendiente)
- Nivel `BosqueNoche` (sustituye a `Proximamente` en el mapa; lo abre `Bosque`). 16 tramos con picos en 430, 1000, 1220, 1620 y 1840; jefes (r68): Hexáptero Primigenio 700, Corazón del Bosque 1330, Matriarca de la Naturaleza 2060 (final).
- Perfiles: Noche, Calma, Esporas, Acecho, Eclipse y uno por jefe (la Matriarca cambia a `JefeMatriarcaEclipse` en su fase 3). Niebla y Esporas son emisores normales (`DensNiebla`, `DensEsporas`).
- **Esporas de peligro** (`Efectos_Parallax` 5.7): con `DensPeligro` > 0 en el perfil, cada marca de ataque suelta esporas mientras avisa. Config: `AudioCamara.Ambiente.Peligro`. Otro nivel las usa añadiendo `DensPeligro` a sus perfiles.

## Matriarca de la Naturaleza, guiones y derrotas por datos (2026-12-28, r68, prueba en juego pendiente)
**Nombre visible e identificador** (renombrados en r69; los apuntes anteriores a esa fecha usan `Flora`, `ArbolGuardian` y `Hexaptero_Vengativo`)
| Visible (es) | Interno |
|---|---|
| Hexáptero Primigenio | `Hexaptero_Primigenio` |
| Corazón del Bosque | `Corazon_Bosque` |
| Matriarca de la Naturaleza | `Matriarca_Naturaleza` |

- **Primitiva `Guion`** (`Bosses_Ataques`): el ataque lleva `Guiones` = pool de `ConfigGame.Combate.Bosses.Guiones.Pools.<Pool>.F1..F3`; cada nombre es una lista de pasos en `Guiones.DB`. Paso {Tipo, Base "Pantalla"/"Jefe", X, Y, Angulo, Apuntar, Cantidad, Cono, Fila, Separacion, Hueco, Espera}. X se mide desde el centro y se refleja al azar; `Fila` > 1 pone una hilera y `Hueco` deja un paso libre. Ataque nuevo = guion nuevo, sin eventos. Comprobar con `Herramientas/probar/probar_guiones.py` (busca un camino seguro) y `validar_niveles.py`.
- **Aviso de cada ataque:** es el propio proyectil. Un tipo `...Marca`/`...Aviso`/`...Entra` inofensivo se convierte en el peligroso con `Ruptura`.
- **`Proyectiles.DB.<Tipo>.Emite`** {Cadencia, Tipo}: el proyectil dispara mientras vive (`FocoGirasol`). Cadencia 0 = no.
- **Opcionales en `Bosses.Fases.<TipoIA>`:** `F2/F3.Transicion` {Ataque, Duracion} (el jefe no recibe daño, se borran sus balas y marcas y los invocados se marchitan), `Final` {Ataque, Duracion, Vida %} (una vez, al bajar de esa vida), `Golpe` {Umbral, Duracion}, `Posturas` {Primitiva: animación}, `Preparar` 1. Si faltan, el jefe funciona como antes.
- **Animaciones de la Matriarca:** `Idle, Preparar, Ataque, Giro, Invocacion, Golpe, Cambio` + sufijo `''`, `_F2`, `_F3`; `Cerrar` y `Florecer` (derrota) y `Dead`. Fotograma 96x96, Origen, Centro y `Nucleo` en (48,44); tamaño en pantalla con `Visual.Escala`.
- **Cinemática de derrota por jefe:** `Bosses.Muerte.Jefes.<Jefe>.Pre.Etapas[]` {Y, Duracion, Caida, Anim, Angulo, Escala, Temblor, Estallido, Cantidad}; `Estallido` = un proyectil inofensivo. Jefe nuevo = sus etapas.
- **Formaciones fantasma:** `Fantasma` {Opacidad, Tinte} en un patrón de `PatronesDB`.

## Partículas de estado, nombre del jefe y proyectiles (2026-12-29, r69, prueba en juego pendiente)
- **`VFX_Estado`** (`Efectos_Feedback` 9): cada enemigo o jefe con Quemadura (también la del Lanzallamas), Veneno o Sangrado suelta partículas que suben. Una animación por clave de `Combate.Estados.DB`. Ajustes en `AudioCamara.Feedback.Estados`; el tope baja con la opción Partículas. Arte provisional: `generar_particulas_estado.py`.
- **`TextoNombreBoss`:** una línea a 40 px debajo de la barra (560 px de ancho). Un nombre más largo pasaría a dos líneas: medirlo antes.
- **Animaciones que se desvanecen** (`Nuclear`, `FisionCadena`): duran 1 s sin bucle y `Jugador_Disparos` 4.1 ajusta su velocidad a la `VidaUtil` del proyectil.
- **Proyectiles enemigos:** la imagen apunta hacia abajo.

## Rendimiento y opciones (2026-12-28, r67, prueba en juego y en móvil pendiente)
**Reglas para que no vuelvan los tirones**
- **Filtrar antes del "Para cada objeto".** Las condiciones van en un evento padre normal y el bucle solo recorre lo que cumple. Si las acciones solo usan variables del propio objeto, no hace falta bucle: GDevelop ya las aplica a cada instancia con su valor.
- **Excepción:** `Comparar dos números` y las variables de escena con una expresión `Objeto.X` leen solo la primera instancia. Ahí el bucle es obligatorio.
- **Enlaces dentro de bucles:** cada Link copia todo el código del externo. Por eso el daño está partido por tipo de objetivo.
- **Efectos de capa:** cada efecto activo cuesta una pasada de pantalla completa. El CRT vive solo en la capa `Transicion` y `Sistema_Rendimiento` 1 lo aplica una vez a toda la escena (antes 8 capas en Game y 4 en Menu). No ponerlo en más capas.
- **Contar:** `Count(Objeto)`, no un bucle que suma.

**Luces:** `VFX_LuzUniversal` es un sprite aditivo con un degradado (`Herramientas/arte/generar_luz_radial.py`), en la capa `Luces`. `Efectos_Luces` 7 las crea y `lucesSeguir` (`Sistema_ReferenciasJs`) las mueve todas de una vez leyendo `Luz` del dueño. Los perfiles y `Grp_ConLuz` no cambian.

**Opciones por datos** (global `Datos`):
- `Datos.Opciones.DB.<Accion>` {Grafica, Preset, Texto, Valores}. Opción nueva = una entrada, su valor inicial en `Perfil.Opciones.<Accion>`, textos `<Texto><valor>` en es/en/pt y un botón con esa `Accion`. Cambio, texto, guardado y carga salen solos.
- `Datos.Graficos.Calidades` = Baja, Media, Alta y Ultra, con el valor de cada opción de `Grafica` 1; `Preset` 1 es la propia Calidad. Tocar una suelta que no coincide con ninguna muestra "Propia".
- `Datos.Graficos.Particulas.Calidades` {Ambiente, Impacto}: multiplican topes y densidad. No tocan balas ni avisos de ataque.
- Los topes de balas (150 / 250 / 24) no dependen de la calidad.

**Menús:** Opciones = Gráficos, Sonidos, General (y Tutorial, Créditos en el menú principal), Volver. Gráficos = Calidad, Luces, Partículas, Desenfoque, Filtro CRT, Mostrar FPS. General = Vibración, Sacudida. En Game un submenú nuevo lleva `MenuData.<Estado>.Padre` = "Opciones" y el router hace el resto.

**Sonido:** cada `SliderVolumen` y `TextoAudio` lleva `Config.Tipo` (General, Musica, SFX) = campo de `Perfil.Audio`. General manda en el volumen global del motor y se multiplica por los otros dos.

**FPS:** `Sistema_Rendimiento` 2, objeto global `TextoFPS`, posición en `Datos.UI.FPS` (X = borde derecho; abajo a la derecha desde r68). Tiempo real, dos lecturas por segundo.

## Variables movidas a carpetas (2026-12-28)
Los apuntes anteriores a esta fecha pueden citar la ruta vieja.
- `Datos.UI.FinPresentacion.Titulo`: AlturaIni → Caida.Altura, Caida → Caida.Duracion, Rebote1Alt → Rebotes.Alto1, Rebote1Dur → Rebotes.Dur1, Rebote2Alt → Rebotes.Alto2, Rebote2Dur → Rebotes.Dur2, Salida → Salida.Duracion, SalidaEscala → Salida.Escala, Squash → Squash.Fuerza, SquashDur → Squash.Duracion, BaseY → Posicion.BaseY, CentroX → Posicion.CentroX, ZOrder → Posicion.Z.
- `Datos.Paginas.Config`: FlechaAmplitud → Flecha.Amplitud, FlechaOffset → Flecha.Offset, TarjetaY → Tarjeta.Y, TextoY → Tarjeta.TextoY, Separacion → Tarjeta.Separacion, EscalaLateral → Tarjeta.EscalaLateral, OpacidadLateral → Tarjeta.OpacidadLateral, ColorBloqueado → Tarjeta.ColorBloqueado, SesgoSwipe → Gesto.Sesgo, Suavizado → Gesto.Suavizado.
- `Datos.Paginas.Config.Movimiento`: CaidaMax → Caida.Max, CaidaMin → Caida.Min.
- `Datos.Dialogos.Config`: EnemigoMargen → Enemigo.Margen, EnemigoVisible → Enemigo.Visible.
- `Escenario.Mapa.Panel`: VistaAlto → Vista.Alto, VistaAncho → Vista.Ancho, VistaY → Vista.Y, DescripcionY → Texto.DescripcionY, MargenTexto → Texto.Margen, TituloY → Texto.TituloY.
- `Escenario.Mapa.Ruta`: ColorActiva → Color.Activa, ColorBloqueada → Color.Bloqueada, GrosorActiva → Grosor.Activa, GrosorBloqueada → Grosor.Bloqueada, GrosorHalo → Grosor.Halo, OpacidadActiva → Opacidad.Activa, OpacidadBloqueada → Opacidad.Bloqueada, OpacidadHalo → Opacidad.Halo.
- `Temporal.UI.Mapa.Desbloqueo`: DesdeX → Trazo.DesdeX, HastaX → Trazo.HastaX, X1 → Trazo.X1, X2 → Trazo.X2, Y1 → Trazo.Y1, Y2 → Trazo.Y2.
- `Temporal.UI.Menu`: FondoActual → Fondo.Actual, FondoAlto → Fondo.Alto, FondoAncho → Fondo.Ancho, BotonPulsado → Boton.Pulsado, EscalaBase → Boton.EscalaBase, PosX → Boton.PosX, PosY → Boton.PosY, PulsoKey → Boton.PulsoKey.
- `Temporal.UI.Universos`: Arrastrando → Arrastre.Activo, InicioX → Arrastre.InicioX, PresionX → Arrastre.PresionX, Presionado → Arrastre.Presionado, Tocado → Arrastre.Tocado.
- `MenuData.Creditos.Crawl`: EscalaMax → Escala.Max, EscalaMin → Escala.Min, Focal → Perspectiva.Focal, HorizonteY → Perspectiva.HorizonteY, CentroX → Perspectiva.CentroX, BaseY → Perspectiva.BaseY, Velocidad → Ritmo.Velocidad, Acelerar → Ritmo.Acelerar, Entrada → Ritmo.Entrada, Fade → Ritmo.Fade.
- `ConfigGame.AudioCamara.Ambiente.Carga`: PesoEnemigos → Peso.Enemigos, PesoProyectiles → Peso.Proyectiles, EnemigosRef → Referencia.Enemigos, ProyectilesRef → Referencia.Proyectiles.
- `ConfigGame.AudioCamara.Feedback.RastroFuego`: FlujoMax → Flujo.Max, FlujoMin → Flujo.Min, PesoAceleracion → Peso.Aceleracion, PesoVelocidad → Peso.Velocidad, AceleracionRef → Referencia.Aceleracion, VelocidadRef → Referencia.Velocidad, SuavizadoBajada → Suavizado.Bajada, SuavizadoSubida → Suavizado.Subida.
- `ConfigGame.Combate.Bosses`: PiezasColaMax → Limites.ColaPiezas, SlotsMax → Limites.Slots.
- `ConfigGame.Combate.Proyectiles`: ColaMax → Limites.Cola, Max → Limites.Activos.
- `ConfigGame.Combate.Mejoras`: XPBase → XP.Base, XPCuadratico → XP.Cuadratico, XPPorNivel → XP.PorNivel.
- `ConfigGame.Combate.Zona`: FranjaSuperiorY → Superior.FranjaY, SpawnY → Superior.SpawnY.
- `ConfigGame.Combate.Disparos.Limites`: MargenAbajo → Margen.Abajo, MargenArriba → Margen.Arriba, MargenLateral → Margen.Lateral.
- `ConfigGame.UI.MesaCartas`: Cambios → Mezcla.Cambios, DuracionCambio → Mezcla.Duracion, Arco → Mezcla.Arco, Reparto → Reparto.Duracion, RetardoReparto → Reparto.Retardo, YInicio → Reparto.YInicio, ZMesa → Z.Mesa, ZReverso → Z.Reverso.
- `ConfigGame.UI.PausaMejoras`: Celda → Rejilla.Celda, Columnas → Rejilla.Columnas, CentroX → Rejilla.CentroX, Tamano → Rejilla.Tamano, FinYBase → Fin.YBase, FinYMax → Fin.YMax, YBase → Pausa.YBase, YMax → Pausa.YMax.
- `ConfigGame.UI.SubidaNivel`: ColorBase → Seleccion.ColorBase, ColorSel → Seleccion.ColorSel, EscalaSeleccion → Seleccion.Escala, EscalaVecina → Vecinas.Escala, OpacidadVecina → Vecinas.Opacidad, Empuje → Vecinas.Empuje, EasingEmpuje → Vecinas.Easing, FlashDuracion → Flash.Duracion, FlashEfecto → Flash.Efecto.
- `Temporal.Combate.Boss`: DanoPiezaTemp → Piezas.DanoTemp, EscudoVivo → Piezas.EscudoVivo, PiezasDestruidas → Piezas.Destruidas, ColaPiezasN → Piezas.ColaN, ColaPiezas → Piezas.Cola.
- `Temporal.Combate.Boss.Invocar`: DestX → Destino.X, DestY → Destino.Y, OrigenX → Origen.X, OrigenY → Origen.Y.
- `Temporal.Combate.Boss.Muerte.Pre`: JugadorY0, JugadorY1 y ProgJ ya no existen (r78, sustituidos por `Cinematicas.Zona`).
- `Temporal.Combate.Feedback.Hitstop`: MejorNombre → Mejor.Nombre, MejorPrioridad → Mejor.Prioridad, NombreIter → Iter.Nombre, ValorIter → Iter.Valor, EscalaObjetivo → Escalas.Objetivo, EscalaVigente → Escalas.Vigente.
- `Temporal.Combate.Feedback.Vignette`: Mejor → Mejor.Intensidad, MejorPreset → Mejor.Preset, NombreIter → Iter.Nombre, ValorIter → Iter.Valor.
- `Temporal.Combate.Recompensas.Iman`: SpawnX → Spawn.X, SpawnY → Spawn.Y.
- `Temporal.Generador.Patron`: IterFamilia → Iter.Familia, IterFamiliaV → Iter.FamiliaValor, IterNombre → Iter.Nombre, IterValor → Iter.Valor, BaseX → Base.X, BaseY → Base.Y.
- `Temporal.Jugador.Disparos.Salva`: CentralMultDano → Central.MultDano, CentralVidaUtil → Central.VidaUtil, Centrales → Central.Cantidad, DivAlcance → Hijos.Alcance, DivAngulo → Hijos.Angulo, DivBusca → Hijos.Busca, DivCant → Hijos.Cantidad, DivEscala → Hijos.Escala, DivGen → Hijos.Gen, DivMult → Hijos.Mult.
- `Temporal.UI.Ventanas.Mejoras`: CostoY → Texto.CostoY, DescX → Texto.DescX, DescY → Texto.DescY, NivelX → Texto.NivelX, NivelY → Texto.NivelY, NombreX → Texto.NombreX, NombreY → Texto.NombreY.
- `Temporal.UI.Ventanas.Habilidades`: CostoY → Texto.CostoY, DescX → Texto.DescX, DescY → Texto.DescY, NombreX → Texto.NombreX, NombreY → Texto.NombreY.

## Cooperativo P2P (2026-12-29, r73, prueba en juego pendiente)
Dos jugadores con la extensión P2P de GDevelop. Cada teléfono juega su propia nave (movimiento, disparos, mejoras, golpes que recibe); el **anfitrión** manda en enemigos, vida, jefes, oleadas, botín, XP, rescates y final. Las cartas las sortea y elige cada uno en su teléfono.
- **Externos:** `Red_Conexion` (primero en las dos escenas, tras `Sistema_Mods`; contiene el módulo `gdjs.astraRed` y la acción real de P2P), `Red_Juego` (antes de `Interfaz_DerrotaVictoria`), `Menu_Cooperativo` (junto a `Sistema_DebugMenu`).
- **Estado para los eventos:** `Temporal.Red` (`Rol` Solo/Anfitrion/Invitado, `Esperar`, `Caido`, `Orden`, `MultDano`, `Objetivo`, `Companero`). Con `Rol` = Solo todas las guardas dejan pasar y `MultDano` vale 1.
- **Más estado (r72):** `Caido` 0 en pie / 1 esperando rescate / 2 espectador, `Plazo`, `Cuenta` (segundos para reconectar), `Boton`, `Pagina`, `SinGuardar`.
- **Ajustes:** `Datos.Red` (daño `MultDano` 0.5, `Hz`, `Tiempos`, `Limites.DanoPorSegundo`, `Revivir`, aspecto del compañero). Si cambia el formato de los mensajes, subir `Protocolo`.
- **Añadir contenido:** un enemigo o jefe viaja solo con estar en `Grp_Enemigos` / `Grp_Bosses`. Una variable de objeto que el invitado necesite: añadir su ruta a `Datos.Red.Clases.<Clase>.Vars`. Una de escena (número o texto): a `Datos.Red.Espejo`. Un objeto decorativo de ataque: al grupo `Grp_RedDecorado`. Un objeto de una clase nueva o suelto: a la lista blanca `Clases.<Clase>.Objetos` o `Eco.Objetos` (admiten nombres de objeto o de grupo); lo que no esté ahí no se crea. Una habilidad: solo a `Grp_HabilidadesEntidades`. Otro efecto pegado a la nave: a `Grp_RedEco`. Su sonido en el otro teléfono (opcional): `Datos.Red.Eco.Sonidos.<Objeto>`.
- **Réplica y eco:** la réplica (enemigos, jefes, botín, hadas) es el objeto normal con sus eventos. El eco (nave, rastro, fogonazo, habilidades del otro) es un objeto `Red_<nombre>` que el módulo crea en marcha a partir del original: solo dibujo y luz, sin eventos que lo toquen; no aparece en el editor. Solo sirve para sprites y emisores de partículas.
- **Luz del compañero:** cada eco con `Luz.Radio` > 0 recibe su `VFX_LuzUniversal`, dentro del tope `MaxLuces` de la opción Luces.
- **Disparos del compañero:** viaja el nacimiento (posición, dirección, velocidad, giro, impactos, luz) y cada teléfono calcula el recorrido. No hacen daño: es dibujo. Tope `Datos.Red.Disparos.Max`.
- **Golpes del compañero:** entran por `Stats.Salud.DanoPendiente` (`Clases.<Clase>.DanoRecibe`), así `Combate_Dano` da destello y números. `DanoCausado` solo suma lo propio.
- **Fluidez:** cada mensaje lleva la hora de salida y se aplica en orden, `Datos.Red.Colchon` (0,05 s) después del que llegó más rápido. Subirlo suaviza redes malas a cambio de retraso.
- **Espíritus:** los crea solo el anfitrión (`Clases.Espiritu`, `Libre` = se mueve con sus eventos en cada teléfono). Con dos naves salen dos por aparición, a lados y alturas distintas y cada una con su variante al azar. Cada nave coge una de la pareja (`Espiritu.Pareja` contra `Combate.Espiritus.Tomada`) y el efecto es solo suyo; la que ya no puede coger se ve atenuada. Si la coge el invitado avisa una vez (`hd`) y el anfitrión la quita.
- **Botín:** el toque marca `Colectable.Red` = 1 y la recogida mira esa marca. Cada orbe va hacia la nave en pie más cercana, con 40 px de margen para que no dude (`repartirBotin`; `Iman.Red` = 1: lo mueve el módulo y no los eventos).
- **Colores:** `Datos.Red.Jugadores.<Rol>.Color` tiñe la flecha (`FlechaRed`) y la vida del compañero.
- **Proyectiles enemigos:** viajan las emisiones de `Proyectiles.Cola`, no las balas. Las que orbitan se copian (estado `Red`). El golpe se resuelve en el teléfono de quien lo recibe, que avisa una vez (`choque`) para gastar la bala más cercana del mismo tipo en el otro (`Disparos.RadioChoque`). Quien destruya balas por otro motivo y quiera que se vea en los dos: llamar a `choque`. Un ataque que cree balas sin pasar por la cola ni orbitar no se verá en el invitado.
- **Daño al jugador:** todo debe pasar por colisión local o por `Danio.Pendiente`. Un ataque por distancia, como Phantasma, necesita su variante con `Temporal.Red.GolpeCompanero`.
- **Daño del invitado:** llega acumulado por enemigo; el anfitrión ignora muertos e intangibles y limita el total por segundo. Es un tope, no una comprobación de cada golpe.
- **Reparto del reto (r73):** con las dos naves en juego, `MultDano` 0.5 (armas, habilidades, mejoras y estados, en `golpear` y las detonaciones) y `MultXP` 0.5 (`Recompensas_Colectables`). La carga de la habilidad es de cada uno y sigue a su daño: mitad de carga y mitad de tope. Si el otro está ausente o de espectador, todo vuelve a 1. El daño de una pieza rota a su jefe no se reduce.
- **Subir de nivel y elegir carta van por separado (r73):** el nivel suma 1 a `Mejoras.CartasPendientes` y la carta se abre cuando se puede. Así un espectador revivido o un invitado que vuelve elige seguidas las que le faltan. `Red.Adelantar` = 1 sube niveles de golpe sin abrir nada; mientras elige esas cartas, el anfitrión no espera.
- **Carta `RevivirCompanero` (r73):** instantánea, `Peso` 0 (nunca al azar). Con el compañero caído o espectador ocupa siempre el hueco `SubidaNivel.RevivirSlot` de las tres cartas, también en la mesa. Aplica `Red.Pedido` = "Levantar"; el invitado solo lo pide y el anfitrión comprueba que haga falta. Vida al volver: `Datos.Red.Revivir`. Arte provisional: `Herramientas/arte/generar_carta_revivir.py`; se sustituye la imagen `CartaMejora_RevivirCompanero_01.png`.
- **Volver a la partida (r73):** el teléfono del invitado guarda cada `Datos.Red.Regreso.Cada` s el código, una ficha y una copia de sus mejoras (rutas en `Regreso.Jugador` y `Regreso.Escena`; estado nuevo de la partida que deba conservarse = una ruta más). Al salir, por voluntad o por un corte, la sala del anfitrión sigue abierta con el mismo código y el menú Cooperativo muestra «Volver a la partida» durante `Regreso.Minutos`. Salir caído y volver no revive. Se olvida al terminar la partida o si el anfitrión la cierra. La copia vive en el teléfono del invitado: un cliente modificado podría alterarla. **Desde la r79** el anfitrión se detiene (`volviendo` en el módulo, aviso `Red_SocioVuelve`) desde que el invitado carga la partida hasta que elige todas sus cartas pendientes. Un invitado caído no lo detiene.
- **Menú (r73):** `Menu_Cooperativo`; medidas en `ConfigGame.UI.Sala` y botones en columna derecha (`MenuData`). Las tres páginas (`Cooperativo`, `RedUnirse`, `RedSala`) usan la animación `SalaEspera` del objeto `Fondo`: para poner el fondo definitivo, cambiar solo esa imagen (720x1280; ahora repite la de Opciones). El centro izquierdo (x 15-315, y 600-1060) lo ocupan las dos naves. Un fondo animado: `ConfigGame.UI.FondosVivos.Estados.SalaEspera`. **Ventanas (r79):** `ConfigGame.UI.Sala.Ventanas.<Uso>` {X,Y,W,H,Z,Margen}: una entrada = un `PanelRed` con ese `Uso`; los textos se centran dentro.
- **Habilidades desde la sala (r73):** cada uno usa su propio perfil y equipa cualquier habilidad desbloqueada; `Red.MenuVuelta` hace que Volver regrese a la sala.
- **Espera:** `MenuEstado` = `EsperaRed` congela a quien espera (cartas, pausa, cinemática, diálogo o corte del otro). `EsperaRed` nunca cuenta como ocupado: así no se bloquean los dos.
- **Caída y espectador:** 1 de vida, `Movimiento.Estado` 2. Acaba la animación `Dead`, y queda la animación `Caido` del propio Jugador: una luz pequeña que parpadea (`CaidoRapido` en los últimos `Datos.Red.Revivir.Aviso` s; r77, antes era el objeto `LuzCaida`). Levantarse es `Caido` = 3: animación `Revivir` (`Dead` al revés), quieto e inmune; al acabar, 0. Para la red el 3 cuenta como en pie, y `S.alza` impide dos rescates. La mejora Revivir hace lo mismo sola: `Revive.Activo` 1 (caído, con luz) y 2 (levantándose). El otro cerca 3 s lo levanta; el plazo (`Datos.Red.Revivir.Plazo`, 20 s) se detiene mientras lo rescatan. Sin rescate: espectador, con botón para salir; su nivel avanza y sus cartas quedan pendientes, sin detener a nadie. Si se gana, vuelve. Los dos caídos = Derrota. Lo decide siempre el anfitrión (`rescate`).
- **Qué guarda el invitado:** solo las monedas del equipo. Al empezar se copian las ramas de `Datos.Red.Guardado.Protege`; mientras haya copia, `SinGuardar` = 1 bloquea `Sistema_Guardado`. Al terminar (o al salir como espectador) se restaura la copia y se suman las monedas a `Guardado.Suma`. Una rama nueva del perfil que el invitado no deba ganar: añadirla a `Protege`. Salir a mitad de partida o perder al anfitrión = nada.
- **Efectos y ocultos (r74):** `Clases.<Clase>.Efectos` = efectos de imagen que el anfitrión enciende y el invitado debe ver (élites, destello de aviso); un objeto oculto viaja con opacidad 0. `Bosses_MiniBarras` se enlaza en los dos lados.
- **Al levantarse (r74):** quien revive elige las cartas que subió caído y el otro espera; el que entra a mitad de partida no detiene a nadie. Con el nivel ganado, las cartas pendientes se descartan.
- **Lo que guarda el invitado (r74):** monedas y bajas del Códice (`Guardado.Conserva`: `Tipos` Enemigo y Jefe). Si se pierde el anfitrión, nada.
- **Sala estable (r75):** que entre o salga alguien ya no cambia de página: solo cambian textos y el botón «Elegir constelación» (`SiRed` = "Lista"). Los textos se calculan en `Temporal.Red.Texto` y se escriben una vez; no volver a vaciar y rellenar un `TextoRed` en el mismo fotograma.
- **Pausa (r75):** con `EsperaRed` la escala de tiempo es 0, salvo si se sigue la cinemática del otro (`Red.Camara` = 1). Los dibujos del compañero solo avanzan en los estados de `SE_MUEVE` del módulo y con la escala de la partida.
- **Límite para elegir carta (r75; común desde r78):** `Sistema_Limite`, ver "Límite de tiempo común". Cada teléfono cuenta lo suyo; no viaja nada. En solitario no hay límite.
- **Entrada (r75):** `DB.InicioPartida.Entrada.Separacion` (105 px a cada lado; anfitrión a la izquierda).
- **LAN (r75):** en la misma Wi-Fi los datos ya van directos entre teléfonos. Internet solo hace falta para emparejar (servidor de señalización de PeerJS): si cae después, la partida sigue, pero no se puede volver a entrar. Emparejar sin Internet exige que un teléfono haga de servidor de señalización con un plugin nativo; una página web no puede escuchar conexiones, y la app corre en `https://localhost`, desde donde el navegador bloquea `ws://` a otra IP. Ver `EstadoProyecto.md` r75.
- **Desconexiones:** a los `Tiempos.Inestable` s sin noticias, el otro está ausente y tiene `Tiempos.Caida` s (40) para volver. Invitado ausente: el anfitrión sigue con daño normal, su nave queda quieta y apagada, sin apuntarle ni esperarlo. Anfitrión ausente: el invitado espera con cuenta atrás y, si no vuelve, regresa a la sala con el aviso. Si sale el invitado, la sala sigue abierta; si sale el anfitrión, se cierra.
- **Estados:** `Clases.<Clase>.Estados` dice dónde leer quemadura, veneno y sangrado; viajan como un bit por clave de `Combate.Estados.DB` y se escriben en `Estados.Red.<Clave>`, que solo dibuja partículas. Un estado nuevo en la DB viaja solo.
- **Sonido y temblor:** `gdjs.astraRed.oir(runtimeScene, true/false)` rodea los eventos que solo corren en el anfitrión (generador, marcas, jefes, IA de enemigos). Un bloque nuevo de ese tipo: rodearlo igual.
- **Alerta de jefe:** `Combate_Generador` lleva fase y tiempo (en `Espejo`); `Interfaz_HUD` 11 la dibuja en los dos.
- **Quién manda:** el anfitrión elige constelación y nivel (botón «Elegir constelación»); el Tutorial nunca se abre en cooperativo.
- **Seguridad:** tope de mensajes por segundo, tamaño y entidades (`Datos.Red.Limites`), tipos comprobados, lista blanca de objetos y sonidos. El invitado no decide XP, cartas, botín ni final. Un cliente modificado aún puede mentir sobre su propia vida o su propio perfil: evitarlo exige un servidor.
- **Conexión:** `Datos.Red.Servidores` = lista `{Url, Usuario, Clave}`. Trae tres STUN públicos. Algunas redes móviles bloquean la conexión directa: para ellas hace falta un TURN (con cuenta), que se añade como una entrada más, sin tocar eventos. Las claves quedan dentro del APK: usar una cuenta con límite de tráfico.
- **Botones por contexto:** en `MenuData.<Menu>.Botones[]`, `SiRed` = solo existe si coincide con `Temporal.Red.Boton`; `SiNivel` = solo en ese nivel (Saltar tutorial).
- **Plan a futuro:** 1) TURN con cuenta de Tenshi; 2) emojis o avisos rápidos entre los dos; 3) recompensa propia para el invitado (una rama nueva en `Guardado`, no abrir `Protege`). Más de dos jugadores exige rehacer `S.socio` / `S.comp` como lista: no está preparado.
- **Prueba:** `node Herramientas/probar/probar_red.js` (dos teléfonos simulados con este proyecto). Ejecutarla al tocar el módulo o `Datos.Red`.

## PC y pantalla (2026-12-29, r74, prueba en juego pendiente)
- **`Sistema_Pantalla`** (las dos escenas): publica `Temporal.Jugador.Movimiento.Raton.PC` y, solo en móvil, rellena lo que sobra de la pantalla con un cielo de estrellas (r79; colores, cantidad y tamaño de píxel en `Datos.UI.Pantalla`). Se dibuja una vez por tamaño de pantalla, sin copiar el juego. El área de juego sigue siendo 720x1280; en PC, bordes negros.
- **Ratón:** `Jugador_Control` 1.4; ajustes en `ConfigGame.Combate.Jugador.Raton`. El cursor se oculta en 1.6 mientras se juega y aparece sobre los botones.
- **Esc:** `MenuData.<Página>.Atras` = acción de volver; lo aplica `Interfaz_MotorMenus`. Página nueva con botón de volver = añadir `Atras`. La sala (`RedSala`) no lo lleva a propósito: salir deshace la sala.

## Textos dentro de su caja (2026-12-29, r72)
`Datos.UI.AjusteTexto.<Objeto> = {Ancho, Alto, Min}` (px sin escala, 0 = sin límite). `Interfaz_MotorMenus` 5 baja la letra de ese texto hasta que cabe, solo cuando cambia. `Ancho` es para textos sin ajuste de línea. Un texto nuevo de una ventana = una entrada. Sustituye a `ConfigGame.UI.SubidaNivel.AjusteTexto`. No incluye `DialogoTexto` (su panel ya crece). Prueba: `node Herramientas/probar/probar_textos.js`.

## Exportar y jugar sin abrir GDevelop (2026-12-29, r76)
Sirve para comprobar un cambio en el juego real antes de probarlo a mano.
- **Exportar:** GDevelop 5.7.290 portátil para Linux y `xvfb-run -a ./gdevelop --no-sandbox --disable-gpu --disable-update-check --run-command EXPORT_HTML5_EXTERNAL <copia>/Astraflare.json`. Tarda unos segundos y deja el juego en `<copia>/build`. Usar una copia del proyecto.
- **Comprobar siempre** que no haya archivos vacíos: `find build -size 0`. Una exportación terminó «con éxito» con dos archivos del slider a 0 bytes y el menú Sonidos fallaba; al repetirla salió bien.
- **Jugar:** Chromium con Playwright, avanzando fotogramas con `scene.renderAndStep(33)`.
- No sustituye la prueba en un teléfono: no mide FPS reales ni juzga cómo se ve.

## Coste de añadir contenido (medido el 2026-12-29, r76)
- **Memoria de texturas (cifras de r76; desde r87 cada nivel carga solo lo suyo, ver "Imágenes por nivel"):** `Game` carga todos los niveles y jefes juntos: unos 145 MB (893 imágenes); `Menu Principal`, unos 89 MB. `Hexaptero_Primigenio` 26,2 MB, `Corazon_Bosque` 16,6, `CartaMejora` 16,9, `BroteGuardian` 7,7, `TroncoAeronautico` 7,6. Son cálculos por tamaño de imagen, no medidas en un teléfono.
- **Regla para un jefe nuevo:** dibujarlo pequeño y ampliarlo en el juego, como la Matriarca (96×96).
- **Enlaces:** cada Link copia sus eventos en el código. Lo que se enlaza en muchos sitios va como función en `Sistema_ReferenciasJs` y el evento externo queda en una línea (r77: daño e inicio de enemigos; el código de `Game` bajó de 18,4 a 11,6 MB).

## Añadir una mejora o una fusión (r77)
Todo vive en `Datos.Mejoras`. `Sistema_Contenido` (enlazado en las dos escenas) completa los datos una vez al abrir el juego.
- **Mejora:** una entrada en `DB` solo con lo que la distingue: `Categoria`, `Peso`, `MaxNivel`, `Stat`, `Valor`, `Niveles[]`. Lo que falta sale de `Plantilla`; `Icono` vacío = el mismo Id.
- **Fusión:** una línea en `Fusiones`: `{Base, Catalizador}`, más un nivel extra en `Niveles[]` de la base (o en su patrón de disparo). `Stat`, `HabilidadReq`, `TipoEfecto` y `Valor` se copian de la base. Opcionales: `NivelBase` y `NivelCatalizador` (si faltan, el máximo) y `Pista`. Un campo puesto a mano en `DB.<Id>` manda.
- **En las dos:** textos `Mejora_<Id>_Nombre`, `_Descripcion` y `_Nivel1..n` en cada idioma, e imagen con ese nombre en `CartaMejora`, `IconoMejora` y `BestiarioPrevia`. El Códice se rellena solo: por categoría y nombre; las fusiones, en el orden de su base.
- **Límite:** sin programar nada solo sirve para subir un Stat que ya exista. Un efecto con reglas propias se programa donde se lea ese Stat.
- Los datos son globales: en expresiones se leen directos o con `GlobalVariable()`, nunca con `Variable()`.

## Aviso de contenido incompleto (r77)
- **En la vista previa:** `Sistema_Contenido` 2 revisa mejoras, fusiones, enemigos, jefes, habilidades, niveles y sus textos, y muestra en rojo lo que falta. En el juego exportado no hace nada.
- **Completo:** `python3 Herramientas/validar/validar_contenido.py`. Ejecuta los otros tres validadores y añade enlaces, archivos, animaciones y textos citados, operadores, `Variable()` sobre globales, variables sin declarar y condiciones «O» que dejan una acción sin objeto.
- `Herramientas/validar/contenido.py` repite en Python lo que hace `Sistema_Contenido` 1: si cambia uno, cambiar el otro.
- **No revisa:** lo que está dentro de los bloques JsCode, los nombres que se construyen al jugar ni si algo está equilibrado o se ve bien.

## Tiempo y posición compartidos en cooperativo (r77)
- **Tiempo:** `Temporal.Combate.Tiempo.Lentitud` = el menor entre el efecto propio y el del compañero (`Temporal.Red.Companero.Lentitud`, mensaje `m.le`). Se calcula en `Game` 5.1.1. Todo lo que deba frenarse lee ese valor, no el efecto del jugador.
- **Cinemáticas que recolocan (r78):** la cinemática escribe cada fotograma `Temporal.Partida.Cinematicas.Zona` {Y, X, Ancho}. `Efectos_Cinematicas` 3 baja solo la nave que esté dentro (por encima de `Y` y a menos de `Ancho` de `X`), en individual y en cada teléfono. La red lleva la zona al invitado. En la victoria cada nave sale desde donde está.

## Límite de tiempo común (r78)
`Sistema_Limite` (enlazado en `Game` tras `Sistema_Dialogos`) lleva la única cuenta atrás en pantalla.
- **Quien lo necesita** escribe cada fotograma `Temporal.UI.Limite.Pide = "<Tipo>"` y `Clave` (si la clave cambia, el tiempo empieza de nuevo), y reacciona a `Agotado = 1`.
- **Datos:** `Datos.UI.Limite` {Colores, Mostrar, Temblor, `Tipos.<Tipo>` {Segundos, Aviso, Urgente, X, Y, Z, Escala}}. Hoy: `Carta` (30 s) y `Dialogo` (15 s por frase, solo en cooperativo).

## Cooperativo: diálogos, avisos, entrada y caídos (r78)
- **Diálogo para los dos:** el anfitrión numera cada diálogo que abre y lo anuncia (`dg`); el invitado abre el mismo (`Dialogo.Forzar`, sin mirar si ya lo vio). Cada uno lee a su ritmo. Quien termina queda en `Dialogo.Abierto = 3` mientras `Dialogo.Espera = 1`. `UnaVez` se decide con el perfil del anfitrión.
- **Qué hace el otro:** el mensaje lleva un código (`situacion` en el módulo) y `Datos.Red.Situaciones` {código: clave de texto} da el aviso. Una situación nueva: un código y un texto en cada idioma.
- **Cinemáticas del anfitrión en el invitado:** `Temporal.Red.Cinematica` = su nombre. HUD y viñeta usan los datos de esa cinemática; el aviso baja a `Datos.Red.Aviso.YCinematica`.
- **Entrada:** `Efectos_Cinematicas` 1.1 (a3), datos en `Cinematicas.DB.InicioPartida.Entrada.Division`. Cada teléfono anima su mitad; la otra es un doble en espejo (`entradaJuntos`) hasta que el compañero llega a su sitio. La cuenta atrás espera a los dos (`Red.EsperaInicio`). Quien vuelve a una partida empezada entra directo (`Red.Juntos = 0`).
- **Caído:** `Temporal.Jugador.Presencia` {Escala, Radio, Opacidad} va de 1 a `Datos.Red.Caido` y vuelve. Una mejora que orbite al jugador debe multiplicarse por esos valores. Caído no ataca, no se cura, no recoge y no abre la mesa de cartas; el fragmento del jefe vuela hacia el compañero.
- **Corte breve:** `Temporal.Red.Reconecta = 1` mientras se intenta recuperar al compañero; caer entonces ya no es derrota inmediata.

## Memoria de imágenes (r78)
- **Medido en navegador con el juego exportado, durante la partida:** 227 → 106 MB. En el menú, tras jugar: 227 → 187 MB.
- `Menu Principal` suelta sus imágenes al salir (propiedad de la escena `resourcesUnloading`). `Game` no: se queda cargada para que reintentar sea inmediato.
- `Hexaptero_Primigenio`, `Corazon_Bosque`, `EstelaJefe` y `Amb_Niebla` estaban ampliados 3 veces dentro del PNG. Ahora el PNG tiene su tamaño real y el objeto lleva "Preescala" (x3; `EstelaJefe` 1,2). **Al cambiar su arte, dibujar a 1/3 del tamaño anterior.**


## Música, marcas de proyectil y diálogos con el doble (r79, 2026-12-29)

- **Música:** `gdjs.projectFireMusic` usa el canal de **sonido** 90 (Web Audio), no el de música (`<audio>`). Motivo: un `<audio>` pide el foco de audio de Android y corta la música del teléfono (falta comprobarlo en un teléfono). La pista queda descomprimida en memoria (unos 11 MB por minuto en mono, el doble en estéreo): al cambiar se descarga la anterior y la siguiente se prepara durante el fundido. No usar la acción «Reproducir música» de GDevelop.
- **`vigilar()`** mira si la posición avanza. Se recupera de: pista parada, pausa de la app que no se levantó, audio suspendido por el sistema y pista que no termina de cargar (6 s).
- **Opción «Mi música»** (`Perfil.Opciones.MiMusica`, menú Sonidos): multiplica la música del juego por `Datos.Musica.Opciones.ConMiMusica` (0.25). GDevelop no ofrece saber si suena otra app; por eso es un botón.
- **Marcas de proyectil:** los avisos de suelo viven en el objeto `MarcasProyectil`; los que golpean, en `ProyectilesEnemigos`. Mismas variables, y toda la lógica usa el grupo `Grp_ProyectilesEnemigos`. Marca nueva = animación en `MarcasProyectil` + `Objeto: "MarcasProyectil"` en su entrada de `Proyectiles.DB`. No van en `MarcasEnemigo` porque ese objeto se borra con su enemigo y tiene otras variables. Para crear uno a mano: «Crear por nombre» con el grupo, nunca `Create` seguido de acciones sobre el grupo.
- **Opacidad de las mejoras propias:** `ConfigGame.Combate.Habilidades.OpacidadMejoras` (0.65) en Esferas Ígneas y sus disparos, Hojas de Hades y minas. La nube de Plaga tiene la suya (`Config.NubeOpacidad`).
- **Barra de vida:** `ConfigGame.UI.SaludJugador.Debajo` = distancia bajo el centro de la nave.
- **Diálogos del Bosque con el doble:** cada diálogo del Bosque tiene su versión `<Id>_Coop`; la línea nueva es de `JugadorDoble`.

## Caverna Prismática, resistencias, Marca y Quiste (r80, 2026-12-30)
- **Resistencia por estado:** `ConfigGame.Combate.Enemigos.DB.<Objeto>.Resistencia.<Estado>` = parte del daño que entra (0.25 = 25 %; más de 1 = debilitado; sin entrada = 1). La clave es el valor de `Comportamientos.Estado`. La aplica una vez `golpear` (`multRecibido`), por donde pasa todo el daño. Jugador: `ConfigGame.Combate.Jugador.Resistencia` con `Temporal.Jugador.Defensa.Estado`.
- **Inmunes:** los contactos del jugador filtran `Intangible != 2`. Intangible 1 = se detecta el golpe, sale «¡Inmune!» y no hay daño; 2 = no se toca.
- **Enemigos:** seis hojas `Enemigo_<Nombre>`, enlazadas en `Combate_Enemigos`. `Ciempies_Segmento` tiene `TipoIA` "Segmento": cuenta para `MaxEnemigosPantalla`, pero no se elige como objetivo ni lleva entrada en `Enemigos.DB` (el aviso de contenido y `validar_contenido.py` lo saltan). Campo opcional de proyectil `SinSonido`.
- **Nivel `TestCueva`:** oculto, `Prueba` 1. Un enemigo por tramo; el séptimo, élites de los seis; al final, Brote Guardián.
- **`Combate_BuscarObjetivo`** (helper por Link): fija `Temporal.Combate.Objetivo` {Desde.X/Y/Dist, Preferir, Marcar} y devuelve {Hay, X, Y, EsPieza}. Orden: marcado (si Preferir) > enemigo en pantalla > pieza golpeable > jefe. Úsalo en habilidades nuevas; Esferas y Hojas conservan el suyo.
- **Marca de Cacería** (`Habilidad_MarcaCaceria`): una marca para los dos jugadores. La decide el anfitrión y vale si uno tiene la carta (`Temporal.Red.Companero.Marca`, campo `mc` del mensaje). El daño adicional está en `Stats.Estados.Marcado` (o `Pieza.Estados.Marcado`) y lo suma `golpear`. Sigue corriendo con el jugador caído.
- **Quiste de Magma** (`Habilidad_QuisteMagma`): estado en `Temporal.Combate.QuisteMagma`, todo por `Niveles[]`. Decide `Calor` > 0 (torreta) y `Balas`/`Intervalo` (ráfaga). `Proy.APieza` = la bala iba a una pieza y no se gasta en el cuerpo del jefe. Cada teléfono simula el suyo y el anfitrión valida y aplica el daño una vez, como Esferas y Hojas; el otro lo ve como eco.
- **Vida del Quiste (r81):** `Niveles[].VidaPct` × vida máxima del jugador (0,25 / 0,35 / 0,5; Torreta 0,65; Ojo 0,5). Un contacto le quita el mismo daño que al jugador; luego `Config.Inmunidad` s de protección. Al subir de nivel gana la diferencia. Barra `QuisteVida` (animaciones 0-10) y rueda `QuisteCalor`: están en `Grp_HabilidadesEntidades`, así que se limpian y viajan al compañero solas. Munición: `Config.ProyOpacidad` y perfil de luz `QuisteMunicion`.
- **Una carta, una fusión (r82):** `Temporal.UI.Tarjetas.Fusion.Usadas` se calcula al abrir las cartas con la base y el catalizador de cada fusión ya hecha. Las demás recetas con esas cartas no entran en `PoolFusion`, no pesan (`AyudaFusion`) ni se anuncian. Hoy compiten Torreta/Ojo de Magma (Quiste) y Festín de Plaga/Soles Radiactivos (Plaga). Con dos o más fusiones listas se ofrecen dos, en `FusionSlot` y el hueco siguiente. Dos fusiones con la misma base: en `Mejoras.DB` la segunda lleva `Valor` 2 (sube el Stat dos niveles). Una fusión puede tener una entrada parcial en `Mejoras.DB`: `Sistema_Contenido` completa el resto.
- **Pesos:** habilidades y pasivas con `Peso` 4. Extra = sinergia (2) + ayuda de fusión (1 por nivel de la pareja + espera, máximo 4) + `ConfigGame.Combate.Mejoras.Pesos.PorNivel` (2) por nivel propio. Todo el extra se limita a `Pesos.Tope` (8): nadie pasa del triple. Una mejora ya no se pone a sí misma en `SinergiaFuentes`.
- **Placeholders:** `Herramientas/arte/generar_caverna_prismatica.py`.

## Escudo biológico, barra de vida y esquiva (r82, 2026-12-30)
- **Adaptación Biológica:** escudo de cada jugador en `Temporal.Jugador.Pasivas.Adaptacion` {Escudo, EscudoMax, Absorbido, Visual, UltimoGolpe}. Datos en `Mejoras.DB.AdaptacionBiologica.Niveles[]`: `EscudoPct` (parte de la vida máxima), `Espera` (s sin golpes) y `Recarga` (s para llenarse).
- **Dónde se resta:** en `Jugador_Control` grupo 5, único sitio que baja la vida por daño, después de las demás reducciones. `Combate_DanoPeticion` y `Combate_Dano*` son del daño a enemigos: no intervienen. Recarga y vaciado: `Jugador_HabilidadesMejoras` 7.7. Se vacía al morir o caer (`Red.Caido`). No viaja por la red; vuelve tras una reconexión (`Datos.Red.Regreso.Escena`).
- **Barra:** `SaludJugador` se alarga lo que mide el escudo (`ConfigGame.UI.SaludJugador.Ancho` = solo la vida) y `EscudoJugador` dibuja el tramo azul (`Interfaz_HUD` 9). Texturas: `Herramientas/arte/generar_barra_vida.py`.
- **Esquiva del Quiste:** `Config.EsquivaRadio`, `EsquivaMax`, `DistLejos` y `VelSitio`. Los enemigos y jefes cercanos empujan su sitio (`SitioX/Y`, respecto al jugador); los disparos no.
- **Muro del Corazón del Bosque:** usa la animación `Raiz_Muro` (mismos cuadros que `Raiz_Golpe`, 2,07 s). `Raiz_Golpe` dura 0,4 s y dejaría el muro casi invisible mientras aún daña.

## Reglas de oleada, Marca y números flotantes (r83, 2026-12-31)
- **Campos opcionales de un tier** (`Datos.Escenarios.DB.<nivel>.Tiers[i]`; si faltan, el nivel no cambia): `Presupuesto` (amenaza máxima viva), `MaxElites` (del tier, y uno vivo a la vez), `MaxProyectiles` (con tantos en pantalla ningún artillero empieza), `MinEnemigos` (con menos vivos la siguiente aparición tarda la mitad), `Resistencia` {Basico, Ofensivo, Defensivo, Elite} (factor sobre `MultiplicadorVida`). `Combate_Generador` 2.1.4 los copia a `Temporal.Generador.Opcionales` (0 = sin límite) y a `Dificultad.Resistencia` (1 si falta). Campo nuevo = una clave más en `Opcionales`.
- **Datos por enemigo** (`Enemigos.DB.<tipo>`): `Categoria` (Basico, Ofensivo, Defensivo; ponla siempre) y `Amenaza` (puntos de artillería o control de zona; sin el campo no gasta presupuesto). La suma la hace `projectFireRefs.amenazaCabe`, que usan la aparición suelta y los patrones. Las invocaciones de jefe no pasan por ahí.
- **Turno de artillería:** `Temporal.Combate.Artilleria.Libre` y `ConfigGame.Combate.Enemigos.TurnoArtilleria` (1,3 s). Lo piden Semillero (Cerrado > Abriendo) y Hongo (Plantado > Aviso). Un artillero nuevo añade las mismas dos condiciones y la acción.
- Todo lo anterior corre en el anfitrión; el invitado recibe los enemigos como siempre. El mensaje de red no cambia (`Protocolo` 10).
- **Objetivo con jefe:** `Combate_BuscarObjetivo` acepta `JefePrimero` = 1 (pieza > jefe > enemigos) y devuelve `Rango` (3, 2, 1). Lo usan la Marca y el Quiste con `PrefiereMarca`. La Marca revisa cada `Config.Revisar` s si hay algo mejor.
- **Números flotantes:** en la capa `Efectos_VFX` (la capa base queda oscurecida por `Luces`). Tipos nuevos `QuisteMagma`, `DanoRecibido` y `DanoEscudo`. Una habilidad con un tipo de su mismo nombre en `NumerosFlotantes.Tipos` saca su daño en un número aparte.
- **Squash:** lo que mida más de `SquashStretch.TamMax` (400 px) no se aplasta.
- **Casilla del código** (`RedEntrada`): es un campo del sistema y se dibuja sobre el juego; se esconde fuera del estado `Reposo` de la transición.

## Variables por carpetas, segunda pasada (r84, 2026-12-31)
- Unas 900 definiciones sueltas pasaron a subestructuras. La lista completa vieja → nueva está en `Documentacion/Historial/mapa_variables_r84.txt`. **Los apuntes anteriores a esta fecha pueden citar la ruta vieja: manda ese mapa.**
- No se movió nada de `Guardado` ni de los campos existentes de `Perfil`, así que las partidas guardadas siguen valiendo.

## Daño y defensa en un solo sitio (r84, `Sistema_ReferenciasJs`)
- **Recibir golpes:** tabla `defensas` {Jugador, Quiste} = {Golpe, Defensa, Resistencia, Escudo}. `recibir(escena, quien, clase, objetos)` anota el golpe y su fuente; `defender(escena, quien)` aplica reducción, resistencia y escudo. Un aliado o torreta nuevos = una entrada en la tabla + sus colisiones llamando a `recibir`.
- **Hacer daño a enemigos, jefes y piezas:** como siempre, `Combate_DanoEnemigo/Jefe/Pieza`. Dos campos opcionales nuevos, válidos en cualquiera: `Stats.Salud.Escudo` {Escudo, Absorbido, UltimoGolpe} (en piezas `Pieza.Combate.Escudo`), que se gasta antes que la vida, y `Stats.Estados.Defensa.<Fuente>`, multiplicador de lo recibido.
- **Quién golpeó:** todo proyectil enemigo lleva `Extra.Control.Fuente` y la cola de disparos `Fuente`. Un emisor nuevo debe escribirla o la derrota no sabrá qué nombre poner.
- **«Te derrotó»:** `Temporal.Partida.Resultados.Combate.Fuente` → `Bestiario_<Objeto>_Nombre` o `Boss_<Objeto>_Nombre`, primera línea de los resultados de Derrota.

## Objetivos repartidos (r84, `gdjs.projectFireObjetivos`)
- `buscar`, `elegir`, `marcas` y `esferas`. En cooperativo la Marca y las Esferas Ígneas descartan lo que ya tiene el compañero y solo lo repiten si no queda otro. Una habilidad nueva que elija blanco pasa por `Combate_BuscarObjetivo`.

## Opciones de números y textos (r84)
- `Perfil.Opciones.NumerosFlotantes` y `TextosFlotantes` (1 por defecto), menú General en las dos escenas. El filtro está en `Efectos_NumerosFlotantes`: lo oculto no llega a crearse.

## Carta de amor y proyección (r84)
- **Botín de élites por datos:** cualquier colectable de `ConfigGame.Combate.Colectables.DB` con `Elite` = 1. Cada élite suelta **uno o ninguno** (r85): una sola tirada repartida por `Chance` × Suerte. Con sumas de hasta 100 cada uno conserva su probabilidad exacta; por encima, siempre cae uno y se reparten en proporción. Al llegar a `MaxPorPartida` deja de contar (`Temporal.Combate.Recompensas.Elite.Sueltos`). Colectable nuevo = objeto en `Grp_Colectables`, entrada en la DB, luz en `Luces.Colectables` y rama por `TipoEfecto` en `Recompensas_Colectables`.
- **Lanzar una proyección desde cualquier sitio:** `Temporal.Jugador.Proyeccion.Pendientes` + 1. Solo lo hace el colectable: la carta instantánea se quitó en r85. Espera su turno si ya hay una activa o si se está usando la habilidad. Mientras dura ocupa `Jugador.Habilidades.Extra.Activa` (`Extra.Bloquea` = 1, como el Lanzallamas): no se dispara ni se usa otra habilidad.
- **Hoja `Habilidad_Proyeccion`**, objeto `Hab_Proyeccion` en tres copias: `Rayo` (capa base, el que daña, bajo las balas), `Brillo` (la misma imagen en la capa Luces: ilumina el rayo y lo que lo cruza sin taparlo) y `Carga`/`Ojos` (Efectos_VFX). Nace en el punto `Ojos`, añadido a todos los fotogramas del jugador. Daño, ticks y fin: ejecutor común de `Grp_Habilidades`. Ajustes en `Habilidades.DB.Proyeccion` (Dano 25 cada 0,25 s como mínimo, Carga, Cierre, Ancho; `Ventaja` 2 = con un arma mejorada, el doble del daño por segundo de su disparo).
- **Cooperativo:** la que recoge uno proyecta a los dos (`Proyeccion.Recogidas`, campo `py` del mensaje).
- **Canción especial, reutilizable:** `Datos.Musica.Especiales.DB[<Id>]` {Recurso, Volumen, Duracion}. Se pide con `Temporal.Musica.Especial.T` = 0 y `.Id` = clave; suena una vez en el canal 91, baja la música del nivel a `Especiales.Atenuar`, se para en pausa y cartas y sigue donde iba. `Especial.T` es el segundo por el que va: quien la usa se guía por él y acaban a la vez. Con la música a 0, T avanza con el reloj de la partida.
- **Generadores:** `generar_carta_amor.py` y `generar_musica_proyeccion.py` (si cambia la duración, cambiar también `Duracion`).
- **Probar:** exportar y `node Herramientas/probar/jugar.js <build> Herramientas/probar/probar_proyeccion.js`.

## Serie antes del agotamiento, avisos visibles y cañón del Quiste (r85, 2026-12-31)
- **`Stats.Ataques.Agotamiento.Antes`** (todos los jefes; "" = ninguno): al llegar a `Racha`, el jefe hace ese ataque y solo después se agota. El Primigenio usa `Frenesi` (Peso 0, no sale en el sorteo): primitiva `Vuelo` con el pool `Rutas.Pools.Frenesi`, 4, 5 y 6 embestidas según la fase. Añadir una embestida = dos pasos en la ruta (`Salto` fuera de pantalla y `Jugador` o `Lateral`). Mientras está agotado su vaivén va al 30 %.
- **`Marcas.DB[Tipo].Capa`**: capa en la que se crea la marca. `Embestida` usa `Efectos_VFX` porque en la capa base la noche casi la borraba.
- **Quiste de Magma:** gira el dibujo entero (`Config.Giro`) y la bala nace en el punto `Boca`; `Boca2` alterna en la Torreta. El arte nuevo debe tener el cañón hacia arriba y los dos puntos en cada fotograma (80 x 80, centro 40,40).

## Botón de habilidad sin carga (r86, 2027-01-01)
- Datos en `ConfigGame.UI.BotonHabilidad.Negado` {Activo, Duracion, Escala, Amplitud, Frecuencia, Volumen}; estado en `Temporal.UI.HUD.BotonHab.Negado`. Lo arranca `Jugador_Control` 7.1 y lo dibuja `Interfaz_HUD` 4. Suena `sfx_denegado.wav`. Los toques repetidos no lo reinician.

## Partida en curso: pausar, cerrar y continuar (r86)
- **Dónde:** `Sistema_Guardado` 1.3, módulo `gdjs.projectFirePartida` {paso, guardar, leer, borrar}. Archivo propio `PartidaEnCurso`: `PartidaGuardada` y `VersionActual` no cambian.
- **Cuándo se escribe:** al entrar en Pausa y al ocultar o cerrar la app. Se borra al ganar o perder. No se guarda en cooperativo, tutorial, muerto o con el jefe final vencido.
- **Qué se guarda:** las rutas de `Guardado.Config.Partida.Escena` y `.Jugador`. **Un dato nuevo de la partida que deba sobrevivir = añadir su ruta ahí.** Una mejora que solo use `NivelPorMejora` y `MejorasRun.Bonos` ya está cubierta. Si cambia el significado de un dato, subir `Formato`: los guardados anteriores se ignoran.
- **Qué no se guarda:** enemigos, balas, objetos en el suelo y efectos temporales. Se vuelve al mismo tramo con sus bajas y élites ya contados (`Combate_Generador` 2.1.4). Un jefe a medias empieza de nuevo.
- **Entrada:** `MenuData.Principal.Botones`, botón con `SiPartida` = 1 (solo visible si hay partida). Comparte hueco con `MenuMonedas`, hoy desactivado: recolocar uno si vuelven los anuncios.
- **Probar:** exportar y `node Herramientas/probar/jugar.js <build> Herramientas/probar/probar_partida.js`.

## Imágenes por nivel (r87, 2027-01-01, prueba en teléfono pendiente)
- **Qué hace:** los objetos de `Grp_Enemigos`, `Grp_Bosses` y `Grp_FondoAmbiente` no cargan sus imágenes con la escena (propiedad "Preload with an action" del objeto). `Sistema_Transiciones` 1, `gdjs.projectFireCarga`, pide las del nivel elegido con la pantalla tapada y suelta las demás. `Escenario.Transiciones.Imagenes` 0 = esperando.
- **Sin lista que mantener:** lo necesario se deduce de los nombres de `Datos.Escenarios.DB[nivel]`, de sus patrones y de las variables `Objeto` y `Pool` de cada jefe.
- **Regla:** un objeto de esos grupos que un evento cree por su nombre fijo (`EnemigoDorado`, `Ciempies_Segmento`) carga con la escena. Dos recursos no pueden usar el mismo archivo. Lo comprueba `validar_contenido.py`.
- **Memoria de texturas medida en navegador:** menú 189 → 108 MB (130 durante el logo); partida 111 → 62 a 81 MB según el nivel (`Test`, que junta casi todo: 96). Un nivel nuevo ya no ocupa memoria en los demás. Entrar tarda unos 1,7 s en el navegador de pruebas, transición incluida.
- **Riesgo:** GDevelop marca esa función como experimental. Repetir `probar_imagenes.js` al actualizar GDevelop.
- **Prueba:** `NIVEL=<nivel> node Herramientas/probar/jugar.js <build> Herramientas/probar/probar_imagenes.js` recorre tramos y jefes y falla si aparece algo sin imagen.

## Comportamientos de enemigo por grupo (r87)
- Cada hoja `Enemigo_*` mueve a todos los objetos de su grupo `IA_*` cuyo `TipoIA` sea el suyo; los números salen de `Enemigos.DB[objeto]`. Abrojos, Ojos y Meteoro usan `Grp_Abrojos`, `Grp_OjoDelBosque` y `Grp_Caida`. `EnemigoDorado` sigue aparte.
- `Enemigo_Plantilla` (`IA_Compuesto`) es un enemigo completo hecho con datos: movimiento, parada, aviso y disparo. Campos en `Paquetes.md`.

## Jefes: todo por primitivas (r88, 2027-01-01, prueba en teléfono pendiente)
- **Primitiva `Brazos`** (`Bosses_Ataques`, tras `Barrido`): mueve los brazos, golpea y dispara la pieza pesada. Datos: `PiezaPesada`, `TipoPesado`, `RetardoPesado`. La hoja `Boss_BroteGuardian` ya no existe.
- `Stats.Movimiento.BrazosReposo` 1 = los brazos vuelven a su sitio entre ataques. Sustituye a la comparación con el nombre del Brote.
- Cada primitiva comprueba `Primitiva` una sola vez, en su evento padre. Una primitiva nueva debe seguir esa forma.

## Calidad automática (r88)
- `Sistema_Rendimiento` 3: con menos de 45 FPS durante dos ventanas de 3 s baja un escalón de `Datos.Graficos.Calidades`. Si no gana un 10 %, lo devuelve y se apaga. `Perfil.Opciones.CalidadAuto`; tocar una opción gráfica a mano también la apaga.

## Mods de jugadores (r88)
- **Módulo:** `Sistema_Mods`, `gdjs.projectFireMods` {paso, abrir, entrar, huella, instalar}. Va el primero en las dos escenas. Formato, límites y creador en `Mods.md`.
- **Al arrancar:** cambia los datos del proyecto (`Datos`, `Textos`, `ConfigGame`) sobre una copia y solo los sustituye si el mod es válido. Cambiar mods reinicia el juego, así que no hay nada que deshacer.
- **Al entrar en un nivel** (`Sistema_Transiciones` 5.1b, pantalla cubierta): `entrar` devuelve los objetos a su estado original y viste los del mod. Un mod no puede crear objetos: los eventos exportados tienen la lista fija. Por eso cada enemigo usa su objeto `Base`, o una de las tres ranuras `Enemigo_Plantilla`, `2` y `3`.
- **Todo enemigo de `Grp_Enemigos`** debe tener las variables que tienen los demás; lo comprueba `validar_contenido.py`.
- **Usa partes internas del motor** (`ResourceLoader.privateResourceManager._resources`, `ImageManager._loadedTextures`): repetir `probar_mods.js` al actualizar GDevelop.
- **Al añadir enemigos, jefes, niveles o proyectiles:** ejecutar `Herramientas/mods/generar_creador_mods.py`.

## Probar una criatura concreta (r89, 2027-01-01)
- Pausa (modo de prueba): `DebugCriatura` recorre `Temporal.UI.Debug.Lista` (todas, cada enemigo de los tramos del nivel, cada jefe) y `DebugElite` la hace élite. Con un enemigo elegido la distancia se congela. Eventos: `Sistema_DebugJuego`, grupo 3.
- **Jefes, campos nuevos (r89):** `Bosses.Fases.<Jefe>.Coraza` {F1, F2, F3, Ataques{<ataque>: mult}} multiplica el daño recibido (escribe `Stats.Estados.Defensa.Coraza`). `Stats.Ataques.<id>.Deriva` = 1: el jefe volador sigue su vaivén durante ese ataque. `Stats.Movimiento.Vuelo.SinEstela` = 1: sin `EstelaJefe`.
- **Rayos y zonas:** aviso = proyectil `Inofensivo` con `Velocidad` 0, `VidaUtil` y `Ruptura` {Cantidad 1, Cono 0, Edad} hacia el proyectil que daña. Ejemplos: `PrismaRayoAviso`, `LanzaGeodaAviso`, `GeodaMarca`.

## Enemigo por guion (r89, 2027-01-01)
Un enemigo nuevo sin eventos propios: objeto en los grupos `Grp_Enemigos` e `IA_Guion`, `TipoIA: "Guion"` en `Enemigos.DB` y una lista de pasos en `ConfigGame.Combate.Enemigos.Guiones.<Objeto>`. El módulo `projectFireGuion` (`Modulo_Guion`) carga el paso en `Stats.Guion.P`; la hoja `Enemigo_Guion` mueve, mira y dispara por la cola de proyectiles de siempre. Solo lo ejecuta el anfitrión.
- **Guion:** `Pasos`, `Ciclos` (vueltas antes de irse), `Bucle` (paso al que vuelve), `Espejo` 1 = cambia de lado en cada vuelta, `Salida` (ángulo con el que se va).
- **Tiempo:** `Dur` segundos; 0 = termina al llegar (solo con `Mov: "Ir"`, 8 s como mucho).
- **Movimiento:** `Mov` vacío (quieto), `Ir` (a X, Y), `Recto` (por `Ang`, con `Acel` y `Curva` en grados/s), `Seguir` (columna del jugador), `Salto` (aparece allí), `Orbita` (hijo alrededor del padre: radio `X`, `Vel` en grados/s), `Cadena` (hijo detrás del eslabón anterior, a `X` de distancia; usar `Mirar` 4). `Ref`: vacío = centro de la pantalla, `Jugador`, `Propio`, `Previo` (mantiene el destino anterior). `X` se invierte con el lado; `YR` 1 = `Y` relativa. `OndaA`/`OndaP`: vaivén y su periodo.
- **Aspecto y defensa:** `Anim`, `Mirar` (0 recto, 1 jugador, 2 rumbo, 3 rumbo fijado, 4 no tocar), `Opa`, `Flash`, `Est` (clave de `Enemigos.DB.<X>.Resistencia`), `Intg` 2 = no se le puede tocar.
- **Apuntado:** `Apunta` 1 fija el rumbo al jugador; 2 usa el ya fijado. Embestida justa = paso con `Apunta` 1 y aviso (`DApu` 2), después `Recto` con `Apunta` 2.
- **Disparo:** `Tipo`, `Cant`, `Cono`, `DAng`, `DApu` (1 jugador, 2 rumbo fijado), `Salvas`, `Cada`, `Antes`, `Turno` (segundos de retraso por número de hijo), `GiroS` (giro por salva), `OX`/`OY`/`OR` (origen), `Alterna`, `DEn` 1 = nace en el destino, `VelB`.
- **Hijos:** `Crear` (otro `IA_Guion`), `CrearN`, `CrearX`, `Mezcla` 1 = el original cambia de sitio con una copia. Los hijos no cuentan como bajas y desaparecen con el padre; sin hijos el padre pasa a `Est` `Solo`.
- **Élite:** `Elite: {…}` dentro de un paso cambia solo esos campos.
- Un hijo lleva `DropsPerfil` vacío (sin botín). `Giro` de un proyectil es persecución al jugador (0 = recto), no rotación del dibujo.
- Comprobar: `python3 Herramientas/validar/validar_guiones_enemigo.py` (incluido en `validar_contenido.py`).

## Peligros del nivel (r89, 2027-01-01)
Lista opcional `Datos.Escenarios.DB.<nivel>.Peligros`, hoja `Nivel_Peligros` (solo anfitrión). Se lanzan por orden; cada uno espera `Cada` segundos y no salen con un jefe en escena. Campos: `Tipo` (proyectil inofensivo que se rompe en el real), `Donde` (`Azar`, `Jugador`, `Fijo`), `X`, `Y`, `Angulo`, `Cantidad`, `Cono`, `Fila`, `Separacion`, `Dano`, `DesdeTramo`. Derrota por ellos: «El entorno».

## Coreografías de jefe (r90, 2027-01-01, prueba en teléfono pendiente)
Para un ataque en el que el cuerpo, las piezas, las balas y los cristales actúan juntos. Diseño y evaluación: `ReworkJefes.md`.
- **Dónde:** `gdjs.projectFireCoreo` (`Modulo_Coreografia`), llamado desde `Bosses_Ataques`, grupo «Coreografia». Datos en `ConfigGame.Combate.Bosses.Coreografias`: `DB.<nombre>` = lista de pasos; `Pools.<nombre>.F1/F2/F3` = cuáles usa cada fase. Está en JsCode porque interpola poses de varias piezas por fotograma y recorre listas de datos anidadas.
- **Ataque nuevo sin eventos:** entrada en `DB` y `Pools`, y en el jefe `Stats.Ataques.<X>` con `Primitiva` "Coreografia" y `Coreo` = nombre del pool.
- **Paso, movimiento:** `Dur`, `Mov` ('' quieto, `Ir`, `Ruta`, `Perseguir`, `Orbita`), `Ref` ('' pantalla, `Jugador`, `Propio`, `Zona`), `X` `Y`, `Arco`, `Perfil` (`Lineal`, `Golpe`, `Freno`, `Impulso`, `Patas`), `Lateral`, `Ang` y `Vueltas` (giro del cuerpo), `Espejo`.
- **Paso, avisos y salida:** `Fija`/`ZonaEn` fijan la zona; `Abre` = ángulos posibles de la salida; `Libre` = fila libre; `Traza` dibuja la ruta curva antes de recorrerla.
- **Paso, cuerpo:** `Anim` (usa `_F2`/`_F3` si existe), `G1`/`G2` = pose de cada pinza (`X Y A E`, `Ref` Zona, Jugador o Borde, `Orb` [radio, desde, hasta], `Abre`, `Tiembla`), `Garra` y `Golpe` = contacto activo, `Coraza` = multiplicador del daño que recibe, `Vibra`, `Flash`, `Temblor`, `Son`.
- **Disparos `D`:** `De` (`Nucleo`, `G1`, `G2`, `Zona`, `ZonaY`, `Pantalla`, `Jugador`, `Nodos`), `Apunta` (1 jugador, 2 nodo, 3 tangente, 4 nodo al siguiente), `Cant` `Cono` `Hueco` `Corona`, `N` `Cada` `T`, `Mas` = anillos por cristal vivo, `Giros` = elige el tipo acabado en D o I.
- **Cristales `Nodos`:** `Crear` (un `IA_Guion`), `N`, `Tope`, `Puntos`, `Ordenes` = pasos de guion que reciben. El jefe es su Padre y mueren con él. Sin entrada en oleadas.
- **`Marcha`** en las fases del jefe: movimiento entre ataques, `Patas` o `Elipse`.
- **Límites:** 5 nodos, cola de 32 (una corona grande espera sitio), 250 balas. El validador es `Herramientas/validar/validar_coreografias.py`.
- **Cooperativo:** corre solo en el anfitrión y apunta a quien diga `Temporal.Red.Objetivo`. Balas, piezas y cristales viajan por los canales que ya existían; No necesitan cambiar `Protocolo`.
- **Ojo:** `Enemigos.DB.<X>.Categoria` solo puede ser Basico, Defensivo, Elite u Ofensivo. Con otra, la vida se multiplica por 0 y nace muerto.

## Balas con tramos (r90)
`Proyectiles.DB.<tipo>.Tramos` (opcional), lista ordenada por `T` (segundos de vida). Cada tramo: `Vel` + `En` (segundos en llegar a esa velocidad), `Giro` + `GiroFin` (grados por segundo, curva la trayectoria), `Gira`, `Apunta` 1, `Arma` 0/1 (daña o no), `Rebota`. Lo aplica `gdjs.projectFireTrayecto` desde `Combate_ProyectilesEnemigos` en los dos teléfonos.

## Elementos contra el protagonista (r90)
- `Proyectiles.DB.<tipo>.Elemento` (opcional) y `Fisico` (0 a 1, parte del golpe que no es de ese elemento). `ConfigGame.Combate.Jugador.Elementos.<Elemento>` = parte que le llega (0 inmune, 1 entera).
- Se aplica una sola vez, en `recibir()` y solo a proyectiles. El contacto con enemigos, las rocas y todo lo que no tenga `Elemento` no cambian. Si no llega nada sale el texto «Invulnerable».
- Fuego puro (0): `BolaFuego`, `ZonaFuego`, `ZonaFuegoGrande`. Con impacto: `BolaFuegoGrande` 0,5; `GotaMagma` y `ErupcionMagma` 0,7. Las zonas de fuego revientan en `FragmentoBasalto` al apagarse, así que siguen siendo peligrosas.
- Elemento nuevo = campo en la bala + entrada en `Elementos`.

## Corrientes, ayudas de nivel y jefes que cambian de cuerpo (r91, revisado en r93)
Las reglas de sinergia entre balas de r91 se retiraron en r93; las sustituyen las maniobras.
- **Corriente:** campo `Corriente {Ancho, Alto, Gira, Empuje}` en una bala (`gdjs.projectFireCorriente`, `Modulo_Balas`). Desvía balas enemigas y, en el anfitrión, arrastra enemigos por guion. Nunca mueve al jugador.
- **Guion:** `GiroI` (grados por número de hijo), `Muere`, `Ref: "Grupo"`, y `Tipo` acabado en `*` (elige la versión D o I según el lado).
- **Ayudas de nivel:** los Espíritus. Recetas en "(r92)" y "(r93)". La protección llega a `defender()` por `Temporal.Jugador.Defensa.Mods.Ayuda`.
- **Jefe que cambia de cuerpo:** no hay sistema nuevo. Un ataque por ranura y una coreografía por fase en `Coreografias.Pools` (F1, F2, F3), más `Marcha` y `Coraza` por fase.
- **Balas:** nacen ya con su animación.

## Organización del proyecto (r92, 2027-01-02)
Misma idea en los cuatro sitios: carpeta por tema y, dentro, constelación y nivel. Lo nuevo va junto a sus hermanos, nunca suelto.
- **Eventos externos:** `01_Jugador` (Habilidades, Mejoras), `02_Combate` (Dano, Proyectiles y Marcas), `03_Enemigos` (Por datos, Constelacion1/<nivel>, Raros, Pruebas), `04_Bosses`, `05_Nivel` (Aparicion, Fondo), `06_Recompensas`, `07_Efectos`, `08_Interfaz` (Partida, Menu Principal), `09_Sistema` (Nucleo, Datos, Modulos Js, Dialogos y Guia, Musica, Anuncios), `10_Cooperativo`, `11_Debug`. Los nombres de las hojas no cambian: los Link dependen de ellos.
- **Objetos de `Game`:** `01_Jugador_y_Camara` a `06_UI_y_HUD`. Cada nivel de `03_Enemigos` separa `Bosses` e `Invocados`. GDevelop no tiene carpetas para los grupos de objetos: van por orden alfabético y su prefijo dice el uso (`Grp_`, `IA_`).
- **Dentro de una hoja:** todo en grupos con numeración corrida (1, 1.1, 1.2, 2…). En las secciones de este documento anteriores a r92, un número de tres o más niveles es la posición que tenía el evento entonces; puede no coincidir.
- **Módulos JS:** `Sistema_ReferenciasJs` enlaza `Modulo_Objetivos`, `Modulo_Guion`, `Modulo_Coreografia`, `Modulo_Balas` (tramos y corrientes), `Modulo_Maniobras` y `Modulo_Espiritus`. `Modulo_Esquema` lo enlaza `Sistema_Mods`, porque también hace falta en el menú. Un módulo nuevo es otra hoja `Modulo_*` enlazada ahí.
- **Disco, `assets/sprites/`:** `Jugador`, `Habilidades`, `Mejoras`, `Proyectiles`, `Enemigos`, `Jefes`, `Colectables`, `Escenarios`, `Efectos`, `Interfaz`. **`assets/sfx/`:** `voces`, `interfaz`, `jugador`, `enemigos`, `jefes`, `colectables`. El arte de partida que el juego no carga está en `Herramientas/arte/fuentes/`.
- **Nombre de recurso y archivo son cosas distintas:** el nombre del recurso en GDevelop no se toca (las voces se cargan por nombre); solo cambió la ruta del archivo.

## Espíritus: la criatura que ayuda, por nivel (r92)
El sistema se llama `Espiritu`; hada, salamandra o medusa son variantes. No hay que tocar eventos.
- **Elegir en un nivel:** `Datos.Escenarios.DB.<nivel>.Espiritus = {variante: peso}`. Ejemplo: `{Salamandra: 60, Medusa: 40}`. Sin ese campo, sale según el `Peso` de cada variante (hoy, las hadas).
- **Criatura nueva:** una animación en el objeto `Espiritu` (imágenes en `assets/sprites/Colectables/Espiritus`), una entrada en `ConfigGame.Combate.Colectables.DB.Espiritu.Variantes` con los mismos campos que las demás (`Peso` 0 si solo sale donde se pida), y su efecto en `Temporal.Jugador.Efectos`. Lo comprueban `validar_guiones_enemigo.py` y `probar_espiritus.js`.
- **Nombres que siguen diciendo «hada»** a propósito: los de esa criatura concreta (variantes `Hada*`, efectos `CadenciaHada` y `RegenHada`, luces, dibujos y sonidos).
- **Red:** `Datos.Red.Protocolo` = 14 desde r93. Los dos teléfonos necesitan la misma versión.

## Esquema de pasos: una sola lista de campos (r93, 2027-01-02)
`Modulo_Esquema` (`gdjs.projectFireEsquema`) tiene cada campo de coreografía, guion, bala, maniobra y jefe a medida, con límites y explicación. La leen el cargador de mods, el creador y los validadores. **Campo nuevo del motor = escribirlo en su módulo y aquí**, y ejecutar `Herramientas/mods/generar_creador_mods.py`. Para consultar un campo, mira ese archivo: esta guía solo explica las ideas.
- `ficha(clase, x, nombres, donde)` y `revisar(clase, pasos, …)` devuelven los errores con sitio y motivo. Los pasos se cuentan desde 0, como en `Bucle` y `CortaA`.

## Coreografías: lo añadido (r93)
- **El cuerpo manda:** `Pendulo` (cuelga de un punto), `Martillo` (gira sobre un punto y sale lanzado), `Resbala` (inercia, rebota y cuenta `Choque`), `Rastro` (recorre el camino que hizo el jugador), `Salto`, y `Ref` `Mano`, `Nodo`, `Fuga`, `ZonaX`, `ZonaY`.
- **Interrupciones:** `Corta {Por, N, A}`. `Por` = `Mano` (daño a una mano), `Dano` (daño al jefe), `Choques` o `Nodos`. Salta al paso con `Id` = `A`. Salvo los choques, una cada 12 s como mucho.
- **Elegir según el jugador:** `Si` en el primer paso (`Abajo`, `Quieto`, `Movido`). Si alguna coreografía del pool cumple, solo salen esas.
- **Avisos:** `Marca` dibuja flechas por donde va a pasar el cuerpo o una mano, simulando rebotes.
- **Otros:** `E` (tamaño), `Opa`, `Fuera` (lejos: ni golpea ni recibe), `Suelta` (mano sin cadena), `Hasta`/`En` (balas que llegan a puntos dados).
- **Entre ataques:** `Stats.Movimiento.Marcha.F<n> = {Tipo: "Coreo", Coreo: <pool>}` repite coreografías, y `Stats.Movimiento.Libre` 1 quita el límite de la franja alta. Con las dos, el jefe no tiene vaivén común.
- **Topes:** 40 pasos, 8 nodos, 120 balas por paso. Objetivo de diseño: 90 balas vivas con un jefe.

## Maniobras entre enemigos (r93)
Dos enemigos por guion dejan lo suyo unos segundos y hacen juntos algo que solos no pueden. `Modulo_Maniobras`, solo en el anfitrión.
- **Datos:** `ConfigGame.Combate.Maniobras` = `Pausa` (14 s entre maniobras), `Repite` (25 s para la misma), `Novato` (3 s de vida mínima) y `DB.<X>`: `A`, `B`, `Dura`, `YMax`, `PasosA`, `PasosB`, `CorteA`, `CorteB`. Los pasos son los de Enemigo por guion, con dos `Ref` más: `Socio` y `Punto`.
- **Interrumpir:** si muere uno, o por `CortaDano` (parte de la vida de A) o `CortaHijos`, hasta el segundo `CortaHasta`. Entonces corren `CorteA` y `CorteB`.
- **Hijos:** `Hijos {Objeto, N, Pasos, Adopta}` da pasos a las piezas de la pareja. `Cerca` llena de balas el hueco entre dos de ellas.
- **Nivel:** `Datos.Escenarios.DB.<nivel>.Maniobras = {<X>: tramo desde el que vale}`. Nunca sale con un jefe en escena y solo hay una a la vez.
- **Maniobra nueva:** una entrada en `DB` y su línea en el nivel. Prueba: `probar_elemental.js`.

## Enemigos por guion: lo añadido (r93)
- **Refugio:** `Enemigos.DB.<X>.Refugio {Ancho, Alto}`: mientras está quieto, para las balas enemigas. Lo usa la columna de basalto.
- **Reacción:** `Corta` (`Dano` o `Hijo`) salta al paso `CortaA`.
- **Movimiento:** `Rebote` (con `Rebotes`, `Encoge`, `Divide`), `Pegado` y `Llevado`; `Ref` `Columna`, `Rastro` e `Hijo`. `Aparta` aleja a otros enemigos.
- **Carriles:** `TipoC`, `Carriles`, `Huecos` reparte balas por columnas y deja huecos.
- GDevelop reutiliza los objetos borrados: cualquier memoria en JS sobre una instancia se guarda con `memoria()` de `Modulo_Guion`, que va con su identificador.

## Espíritus: entrada, nado y salida (r93)
Por variante, en `ConfigGame.Combate.Colectables.DB.Espiritu.Variantes.<X>`:
| Campo | Qué decide |
|---|---|
| `Entradas` | Pesos de `Arriba`, `Abajo`, `Lados`, `Diagonal`, `DiagonalAbajo`. No repite la misma dos veces seguidas si tiene varias |
| `Velocidad`, `Perfil`, `Onda {Alto, Ritmo}` | Cómo se mueve: `Nado`, `Pulso`, `Nervio` u `Hoja` |
| `Permanencia {Tipo, Radio, Tiempo}` | Cerca del jugador: `Vuelta`, `Flota`, `Quiebros` u `Hoja`. Nunca a menos de 110 px |
| `Salida {Tipo, Tiempo}` | `Coletazo`, `Disparo`, `Sube` o `Posa` |
| `Cuerpo {N, Paso}` | Trozos que siguen a la cabeza (`EspirituCuerpo`, animaciones `<Anim>_1`, `_2`…) |
| `Cada {Min, Max}`, `Condicion {VidaMenorQue}` | Cuándo puede salir |

El recorrido se calcula igual en los dos teléfonos a partir de unos pocos valores compartidos; no se envían posiciones.

## Mods: cómo entra lo nuevo (r93)
Guía para quien crea mods: `Mods.md`. En el motor: `Sistema_Mods` comprueba cada paso con el esquema, pone los datos del mod en los mismos sitios que lee el juego y los retira al salir de su nivel. `Jefe_Plantilla` y las tres `Enemigo_Plantilla` son moldes: no salen en ningún nivel normal ni van al Códice. `Datos.Escenarios.DB.<nivel>.ObjetosMod` dice qué imágenes cargar.

## Nivel Cueva Cristalina (r94, 2027-01-02, probado solo en navegador)
- Datos: `Datos.Escenarios.DB.Cueva` (12 tramos, distancia 0 a 1450), jefes `Cangrejo_Colosal` (650) y `Coloso_Geodico` (1450). Visible en el mapa a la izquierda del Bosque Hexa; se desbloquea al completar el Bosque.
- Composiciones por datos: `Presupuesto` del tramo (suma de `Amenaza` de los vivos: Escarabajo 1, Mantis, Sifón, Polilla y Ciempiés 2, Cangrejo 3) más `LimitePantalla` por enemigo. Con presupuesto 5 o menos no caben los tres tríos que se querían evitar.
- Cadencia: Escarabajo, Polilla, Sifón y Cangrejo respetan el turno de artillería y `MaxProyectiles` (mismas condiciones de r83) antes de empezar su ataque. El turno también afecta a `TestCueva`.
- Fondos: `Herramientas/arte/generar_fondo_cueva.py` genera `Cueva_Capa_*.png` y `Vista_CuevaCristalina.png` (provisionales, mismos nombres para sustituirlos).
