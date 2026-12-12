# Astraflare — Mapa de dependencias (Fase 0)

Fecha: 2026-12-11. Inspección de solo lectura de `Astraflare.json` (volcado a texto con Python). Nada modificado.
Leyenda: **[archivo]** verificado en el JSON · **[juego]** requiere prueba en GDevelop.

## F1. Nombres de mejoras (mejoras de partida)
Fuente de verdad: `ConfigGame.Combate.Mejoras.DB` (escena `Game`, 21 entradas). Las permanentes (`Datos.MejorasPermanentes.DB`) y las habilidades ya coinciden con sus nombres; no entran.

**Dónde vive cada clave `<K>` de mejora [archivo]:**
1. `ConfigGame.Combate.Mejoras.DB.<K>` (clave) y su campo `Icono` (= nombre de animación de `CartaMejora`, 28 animaciones).
2. `Temporal.Jugador.Mejoras.NivelPorMejora.<K>` (escena `Game`, inicializada a 0).
3. Textos `es` y `en`: `Mejora_<K>_Nombre`, `_Descripcion`, `_Nivel1..3` (acceso dinámico en `Jugador_HabilidadesMejoras` > 4) Interfaz).
4. Datos que guardan la clave como texto: `Disparos.Patrones.{Fragmentacion,Multiple,Perseguidor}.Mejora`, `SinergiaFuentes[]`, `ReqMejora`.
5. Eventos con la clave escrita a mano (ver tabla).
6. El `Stat` de cada entrada es una variable de `Jugador.MejorasRun.Bonos.<Stat>` (se escribe dinámicamente vía `Bonos[Stat]`).
- No hay referencias en JsCode. Las mejoras de partida **no se guardan** en `Perfil` → sin riesgo de compatibilidad de guardado.

**Desajustes clave interna ↔ nombre en juego [archivo]:**

| Clave actual | Nombre en juego (es) | Stat / otros internos | Refs. en eventos |
|---|---|---|---|
| `DisparoFragmentacion` | Dispersión Nuclear | `FragmentacionNivel` (nunca se lee) | 0 (solo datos) |
| `DisparoMultiple` | Salva Prismática | `MultipleNivel` (nunca se lee) | 4 (`Jugador_Disparos`) |
| `DisparoPerseguidor` | Cazador Adaptativo | `PerseguidorNivel` (nunca se lee) | 0 (solo datos) |
| `EsferaExplosionAmpliada` | Explosión Nuclear | `EsferaNuclearNivel` (11 refs) | 18 (4 externos) |
| `NucleoExplosivo` | Reacción en Cadena | `NucleoExplosivoProb`, `Jugador.Habilidades.NucleoExplosivo`, literal `"NucleoExplosivo"` | 7 (`Combate_Enemigos`) |
| `RepresaliaArdiente` | Venganza Ígnea | `RepresaliaNivel`, `Jugador.Habilidades.Represalia`, literal `"Represalia"` (Habilidad del tick de Quemadura) | 19 de "Represalia" (3 externos) |
| `ReservaVital` | Instinto de Supervivencia | `CuracionMultBonus` (genérico, mantener) | 8 |
| `Curacion` | Restauración | "Curacion" también nombra el sistema de curación (30 refs) | alto riesgo de colisión |
| `Resonancia` | Núcleo de Resonancia | `ResonanciaBonus` | 10 (diferencia menor) |
| `Cadencia` | Cadencia mejorada | — | diferencia menor |

**Riesgos:** colisión de "Curacion" con el sistema de curación y con `NumerosFlotantes.Tipos.Curacion`; el literal `"Represalia"` es atribución de daño (afecta a F2); `NucleoExplosivo` también es el `Tipo 3` de explosión y la fuente de `MuerteCadena`.

## F2. Daño progresivo (DoT)
**Hoy hay dos quemaduras distintas [archivo]:**
- **Quemadura (Venganza Ígnea nv2):** `Grp_Enemigos.Stats.Estados.QuemaduraT/Tick/Dano`; tick en `Combate_Dano` (sin "Para cada objeto", ver P3); `Fuente "Quemadura"`, `Habilidad "Represalia"`, `Tipo "Quemadura"`; intervalo `Jugador.Habilidades.Represalia.QuemaduraIntervalo`. Solo enemigos (no bosses ni piezas).
- **Quemadura persistente de Fuego Voraz (Lanzallamas nv2):** `Stats.Estados.QuemaFVT/QuemaFVActiva/ZonaGolpeT` en enemigos y bosses, `Pieza.Estados.*` en piezas; objetos `Hab_QuemaFuego` (visual) y `Hab_QuemaZona` (zona); `Fuente "QuemaduraFV"`. Escrita por `Combate_DanoPeticion` vía `PeticionDano.Quema`. Lógica en `Habilidad_Lanzallamas` > 5 (90 líneas).
- **Veneno y Sangrado:** no existen (0 referencias).

**Contrato de daño [archivo]:** `Temporal.Combate.PeticionDano.{Objetivo, Cantidad, Mult, Fuente, Habilidad, Tipo, Quema, SigId, Total}` → Link `Combate_DanoPeticion` (único escritor de `DanoPendiente`; fija atribución `Golpe*`) → `Combate_Dano` aplica, encola números y limpia. Llamadores: `Jugador_Control` 7.2.2 (ticks de habilidades), `Jugador_Disparos` 2.1 y 7.2 (explosiones), `Habilidad_Lanzallamas` 4 y 5, `Habilidad_EsferasIgneas` 6, `Habilidad_EsferaFuego` 7.2.3.1, `Combate_Bosses` 3 (piezas), `Combate_Dano` (tick).
**Números flotantes [archivo]:** `Combate_Dano` encola solo dos tipos: `"Explosion"` (parte de `DanoExplosionPendiente`) y `"Dano"` (resto). Colores en `ConfigGame.UI.NumerosFlotantes.Tipos`: **Explosion ya es naranja (255;128;0)**, Dano morado. Render en `Efectos_NumerosFlotantes`.
**Limpieza:** `Habilidades_Limpieza` y `Combate_Enemigos` (pone `QuemaFVT = 0` al morir).

**Riesgos:** un "Tipo" nuevo por DoT exige separar el acumulado por tipo (hoy solo `DanoPendiente` + `DanoExplosionPendiente`); el naranja de Quemadura choca con el de Explosión (decidir otro tono); P3 se resuelve aquí.

## F3. Carga de habilidad
**Fuentes de energía [archivo]:**
- `Jugador_Disparos` 2.2: `Energia += CargaPorDisparo (5) × ProyectilesJugador.Combate.Impacto` (nº de impactos del proyectil en ese ciclo; se suma en 5 sitios de 2.1). **Es la única carga por combate.**
- `Combate_Enemigos` 1: Reacción en Cadena nv2, `+SobrecargaCarga (0.03) × EnergiaMaxima` por muerte en cadena (dentro de "Para cada objeto", correcto).
- `Jugador_HabilidadesMejoras` 5.3: carta Enfriamiento Ardiente, `+Valor × EnergiaMaxima`.
- Gasto: `Jugador_Control` 7.1 (`CostoEnergia` de `ConfigGame.Combate.Habilidades.DB`). Tope en `Jugador_Control` 4. HUD en `Interfaz_HUD` 2 / 2.5. Debug D6.
- **Hoy las habilidades, explosiones y DoT no cargan nada.** La carga depende de impactos, no de daño.

**Riesgos:** pasar a daño efectivo requiere medirlo en `Combate_Dano` (allí se conoce `min(DanoPendiente, VidaBase)` y `Fuente`); si el DoT carga, debe hacerlo por daño y no por tick. Depende de F2.

## F4. Desbloqueo y selector de escenarios
- Desbloqueo [archivo]: `Combate_Generador` 3 (boss final) fija `Escenario.Mapa.Completado` → `Sistema_Guardado` 2 marca `Perfil.Progreso.Escenarios[<destino>].Desbloqueado = 1` para cada `SiguienteDesbloqueo` y pide guardado. **No se registra cuál es el escenario nuevo.**
- Vuelta al menú [archivo]: `Sistema_EstadosGame` 1 → `Menu Principal`; al empezar la escena `MenuEstado = "Principal"` (o `"Intro"` la primera vez).
- Selector [archivo]: `Menu_SelectorMapa` (activo en `Jugar`/`Confirmar`); cámara de la capa `Mapa` en `Temporal.UI.Mapa.Camara.Actual`, arranca en el último escenario elegido o abajo; animación de escala de nodos en el grupo 8.
- **Enganche propuesto:** una variable global (p. ej. `Escenario.Mapa.NuevoDesbloqueo`) escrita en `Sistema_Guardado` 2; `Menu Principal` la lee al empezar para abrir `Jugar` y centrar la cámara; se vacía al reproducirse (evita repetir).

## F5. Alerta de jefe
- Entrada única [archivo]: `Combate_Generador` 3 → `EstadoFase 0 → 2` (detectar boss), en fase 2 espera limpieza y pide la cinemática `BossEntrada` (`Efectos_Cinematicas` > Entrada Boss) o entrada directa; fase 2/3 → 1 crea el jefe. No existe ningún "ALERTA".
- **Enganche propuesto:** dentro de la cinemática `BossEntrada` (o en la fase 2 antes de pedirla), así cubre todos los jefes sin duplicar. Falta verificar la rama de "entrada directa".

## F6. Contadores de monedas y fragmentos
- [archivo] Un solo `IconoEconomia` (layout externo `Menu/Mejoras`, x58 y50) cambia de animación `Moneda`/`Fragmento` según `ConfigGame.UI.Economia.Menus[MenuEstado]` (`Menu Principal` 7.5).
- `MonedasTotales` (layout `Menu/Mejoras`) y `FragmentosTotales` (layout `Menu/Habilidades`) están **en la misma posición (88, 32)**; textos en `Menu Principal` 7.
- **Enganche propuesto:** añadir `X`/`Y` por menú en `ConfigGame.UI.Economia.Menus.<Menu>` y posicionar icono y texto desde ahí en el mismo evento 7.5 (sin objetos nuevos).

## Dependencias entre fases
- F1 antes que F2: F2 reescribe el tick de Quemadura que usa `"Represalia"`/`RepresaliaNivel`.
- F3 después de F2: la carga por daño debe incluir o excluir los DoT nuevos.
- F4, F5 y F6 son independientes entre sí y de F1–F3.
