# Astraflare — Plan de Implementación

**Proyecto:** Solarin Studios — Astraflare  
**Documento:** Plan de Implementación  
**Estado general:** Planificación  
**Objetivo:** Organizar la siguiente etapa de desarrollo, modernización y optimización de sistemas antes de avanzar hacia la versión alfa.

---

# 1. Objetivos de esta etapa

Esta etapa contempla seis áreas de trabajo:

1. Normalización de nombres internos de variables de mejoras.
2. Centralización y rediseño del sistema de daño progresivo (DoT).
3. Reequilibrio del sistema de carga de habilidad.
4. Mejora de navegación y presentación al desbloquear escenarios.
5. Sistema visual de alerta antes de los combates contra jefes.
6. Corrección de posicionamiento individual de contadores de monedas y fragmentos en los menús.

Los cambios deben realizarse de forma modular, evitando mezclar modificaciones de sistemas diferentes y preservando los comportamientos que ya funcionan correctamente.

# 2. Metodología de trabajo

Todas las fases deben seguir este procedimiento:

| Etapa | Descripción | Modificación de archivos |
|---|---|---|
| 1. Auditoría | Inspeccionar los sistemas afectados, dependencias y referencias. | No |
| 2. Diseño | Definir la solución técnica y el comportamiento esperado. | No |
| 3. Revisión | Evaluar riesgos, alcance y posibles regresiones. | No |
| 4. Implementación | Realizar los cambios aprobados. | Sí |
| 5. Validación | Revisar JSON, referencias, dependencias y diferencias. | Solo correcciones autorizadas |
| 6. Pruebas | Comprobar el comportamiento real dentro de GDevelop. | Pruebas manuales |
| 7. Documentación | Registrar resultados, decisiones y pendientes. | Sí |

**Reglas generales:**

- No implementar una sospecha sin verificarla.
- No realizar refactors ajenos al objetivo de cada fase.
- No modificar sistemas que no estén dentro del alcance.
- Preservar la arquitectura y los comportamientos existentes.
- Investigar las dependencias antes de renombrar variables o modificar estructuras.
- No eliminar referencias dinámicas sin comprobar su uso.
- No asumir que una validación estática equivale a una prueba en GDevelop.
- Realizar respaldos antes de modificaciones importantes.
- Revisar las diferencias de archivos antes de dar una fase por terminada.
- Actualizar `EstadoProyecto.md` cuando corresponda.

# 3. Fases de implementación

## FASE 0 — Auditoría y preparación

**Estado:** Validada (2026-12-11). Resultado en `Documentacion/MapaDependencias.md`.

### Objetivo

Preparar un mapa de dependencias para las seis fases, evitando repetir auditorías y detectando posibles conflictos entre los sistemas.

### Trabajos

- Identificar variables antiguas relacionadas con los nombres de mejoras.
- Localizar referencias en eventos, objetos, estructuras, funciones y JavaScript.
- Inspeccionar el sistema actual de quemadura y aplicación de daño.
- Localizar el sistema de números flotantes y clasificación de daño.
- Identificar cómo se calcula actualmente la carga de habilidad.
- Localizar todas las rutas de desbloqueo y selección de escenarios.
- Identificar todas las entradas a combates contra jefes.
- Localizar los contadores de monedas y fragmentos en los menús.

### Criterios de aceptación

- Existe un mapa de dependencias verificable.
- Se identifican los archivos y módulos afectados.
- Se documentan los riesgos y posibles conflictos.
- No se modifican archivos del juego.

---

## FASE 1 — Normalización de nombres de variables

**Estado:** Validada (2026-12-11, probada en el juego). Alcance aprobado: solo claves de la DB. Renombradas: DisparoFragmentacion→DispersionNuclear, DisparoMultiple→SalvaPrismatica, DisparoPerseguidor→CazadorAdaptativo, EsferaExplosionAmpliada→ExplosionNuclear, NucleoExplosivo→ReaccionCadena, RepresaliaArdiente→VenganzaIgnea, ReservaVital→InstintoSupervivencia (clave DB, `Icono`, animación de `CartaMejora`, `NivelPorMejora`, textos es/en, `SinergiaFuentes`, `Patrones.*.Mejora`, 30 expresiones). Sin tocar: Stats de `Bonos`, `Jugador.Habilidades.NucleoExplosivo/Represalia`, literales `"NucleoExplosivo"`/`"Represalia"`, Curacion, Resonancia, Cadencia.

### Objetivo

Renombrar las variables internas relacionadas con mejoras para que coincidan con sus nombres actuales dentro del juego.

### Trabajos

1. Identificar los nombres antiguos.
2. Obtener los nombres actuales de las mejoras desde la base de datos y los textos del juego.
3. Crear una tabla de equivalencias.
4. Localizar todas las referencias de cada variable.
5. Renombrar las variables.
6. Actualizar los eventos afectados.
7. Modificar eventos completos cuando sea necesario para conservar coherencia.
8. Revisar referencias dinámicas, expresiones y scripts JavaScript.
9. Comprobar que no queden referencias a nombres antiguos.

### Restricciones

- No modificar mecánicas.
- No modificar valores de balance.
- No cambiar identificadores que deban permanecer estables por compatibilidad.
- No realizar renombrados especulativos.
- Conservar las referencias utilizadas por sistemas externos, guardados o estructuras persistentes cuando corresponda.

### Criterios de aceptación

- Los nombres internos coinciden con los nombres actuales de las mejoras cuando corresponde.
- Todas las referencias están actualizadas.
- No existen referencias antiguas sin resolver.
- El JSON conserva su integridad.
- Los sistemas afectados mantienen su comportamiento.

---

## FASE 2 — Sistema centralizado de daño progresivo (DoT)

**Estado:** Validada (2026-12-11, probada en el juego; ver `Arquitectura.md` > Estados DoT). Piezas de jefe sin DoT; la quemadura de Fuego Voraz conserva su zona propia, pero su número ya sale naranja.

### Objetivo

Unificar la gestión de los efectos de daño progresivo en una arquitectura común, manteniendo comportamientos específicos para quemadura, veneno y sangrado.

Los tres efectos deben utilizar mecanismos compartidos de gestión y aplicación de daño, pero conservar sus propias reglas, duración, acumulación y presentación visual.

### 2.1. Arquitectura general

Crear o adaptar un sistema centralizado encargado de gestionar:

- Objetivo afectado.
- Tipo de efecto.
- Acumulaciones.
- Duración restante.
- Tiempo hasta el siguiente tick.
- Daño por tick.
- Fuente del daño.
- Habilidad que aplicó el efecto.
- Identificador de la aplicación, cuando sea necesario.
- Reglas particulares de cada efecto.

El sistema debe permitir añadir nuevos efectos en el futuro sin duplicar toda la lógica de gestión.

### 2.2. Quemadura

**Comportamiento esperado:**

- Mantener el daño periódico cada X segundos, como funciona actualmente.
- Convertirse en un tipo de daño independiente.
- Mostrar números flotantes de color naranja.
- Centralizar sus variantes y tipos de daño.
- Conservar la compatibilidad con las habilidades que actualmente aplican quemadura.

### 2.3. Veneno

**Comportamiento esperado:**

- Tener una duración considerablemente mayor que la quemadura.
- Aplicar daño más bajo y pasivo.
- Mantener un daño constante mediante ticks.
- Premiar mantener el efecto activo sobre el enemigo.
- Definir claramente cómo interactúan nuevas aplicaciones con la duración y el daño existentes.

La duración, daño y frecuencia definitivos quedan pendientes de balance.

### 2.4. Sangrado

**Comportamiento esperado:**

- Cada aplicación añade acumulaciones.
- Al alcanzar tres acumulaciones, provoca una detonación de daño adicional.
- Las acumulaciones deben consumirse o reiniciarse según la regla que se defina durante el diseño técnico.
- Los golpes consecutivos deben recompensar al jugador con un daño adicional.
- Evitar detonaciones duplicadas por una misma acumulación.

### 2.5. Integración con el sistema de combate

Preservar:

- Aplicación de daño a enemigos, jefes y piezas.
- Atribución correcta de fuente y habilidad.
- Compatibilidad con `Combate_DanoPeticion`.
- Identificación correcta de muertes provocadas por efectos progresivos.
- Limpieza de efectos cuando el objetivo muere o finaliza la partida.
- Compatibilidad con los sistemas de explosión y efectos secundarios.

Evitar:

- Aplicaciones duplicadas de daño.
- Acumulaciones que persistan incorrectamente.
- Efectos que continúen después de morir.
- Errores de iteración que apliquen daño a objetivos incorrectos.
- Carga de habilidad duplicada por ticks.
- Pérdida de atribución del daño.

### Criterios de aceptación

- Los tres efectos utilizan una arquitectura centralizada.
- Cada efecto conserva su comportamiento particular.
- Quemadura presenta daño flotante naranja.
- Veneno tiene un comportamiento prolongado y pasivo.
- Sangrado acumula y detona al alcanzar tres aplicaciones.
- Los efectos funcionan correctamente con enemigos, jefes y piezas.
- No existen daños duplicados.
- La limpieza funciona correctamente.
- La atribución del daño se conserva.

---

## FASE 3 — Reequilibrio del sistema de carga de habilidad

**Estado:** Prueba pendiente (implementada 2026-12-11; ver `Arquitectura.md` > Carga de habilidad). Fórmula: carga = daño efectivo / daño final del disparo × `CargaPorDisparo` × `PorHabilidad[Habilidad]` (× `MultBoss` en jefes y piezas). Valores iniciales: Disparo 1; EsferasIgneas, NucleoExplosivo, Represalia 0.5; habilidades activas 0; MultBoss 1.

### Objetivo

Cambiar el sistema de carga de habilidad para que dependa del daño efectivo causado, expresado mediante un porcentaje, y no de la cantidad de impactos registrados.

La finalidad es evitar que habilidades con muchos impactos carguen la habilidad demasiado rápido.

### Diseño inicial

Estudiar una fórmula basada en el daño efectivo causado respecto a la vida máxima del objetivo.

Modelo conceptual:

`Carga obtenida = Porcentaje de daño efectivo × Factor de carga`

La fórmula definitiva y sus valores deben establecerse después de inspeccionar el sistema actual.

### Aspectos que deben investigarse

- Sistema actual de carga.
- Fuente de los impactos.
- Daño real aplicado frente al daño solicitado.
- Vida máxima del objetivo.
- Diferencias entre enemigos normales y jefes.
- Daño de habilidades con múltiples proyectiles.
- Perforaciones y ataques simultáneos.
- Daño progresivo de quemadura, veneno y sangrado.
- Objetivos con poca vida.
- Objetivos que mueren durante una secuencia de impactos.

### Reglas deseadas

- La carga debe depender del daño efectivo.
- Los impactos pequeños no deben generar carga desproporcionada.
- Los ticks no deben multiplicar artificialmente la carga.
- Evitar que un enemigo con poca vida produzca una cantidad excesiva de carga.
- Los jefes deben tener un tratamiento de balance apropiado.
- No duplicar carga por una misma aplicación de daño.

### Criterios de aceptación

- La carga depende del daño efectivo y no del número bruto de impactos.
- Los ataques múltiples no generan carga artificial.
- Los efectos progresivos respetan las reglas de carga.
- La carga obtenida es consistente entre diferentes habilidades.
- El sistema conserva su funcionamiento normal y no genera duplicaciones.

**Nota:** el balance numérico queda pendiente de pruebas reales.

---

## FASE 4 — Mejora del desbloqueo y navegación de escenarios

**Estado:** Prueba pendiente (implementada 2026-12-11). `Sistema_Guardado` 2 publica `Escenario.Mapa.NuevoDesbloqueo` solo si el destino estaba bloqueado; `Menu Principal` 1.3 abre "Jugar"; `Menu_SelectorMapa` mueve la cámara del escenario jugado al nuevo (`Escenario.Mapa.Desbloqueo`: Retardo 0.4, Duracion 1.2, EscalaPop 1.8), el nodo se ve bloqueado hasta llegar y luego hace un pop y queda marcado. Se consume al usarse.

### Objetivo

Modificar el flujo posterior a una partida para mejorar la presentación de los nuevos escenarios desbloqueados.

### Comportamiento esperado

**Cuando se desbloquea un nuevo escenario:**

1. Finaliza la partida.
2. Se detecta el nuevo desbloqueo.
3. Se abre directamente el panel de selección de escenarios.
4. Se reproduce la animación de desbloqueo.
5. La cámara se desplaza hasta el nuevo escenario.
6. El nuevo escenario queda correctamente identificado y disponible.

**Cuando no se desbloquea ningún escenario:**

- Se mantiene el escenario en el que se jugó.
- No se reproduce ninguna animación de desbloqueo.
- No se desplaza la cámara innecesariamente.
- Se conserva la navegación habitual.

### Aspectos técnicos

- Revisar el estado de desbloqueo.
- Revisar el flujo de transición entre partida y menús.
- Revisar la posición y desplazamiento de cámara.
- Revisar las animaciones del selector.
- Evitar repetir la animación por un mismo desbloqueo.
- Evitar conflictos con el estado de los menús.

### Criterios de aceptación

- Un desbloqueo conduce directamente al panel de escenarios.
- La animación se reproduce correctamente.
- La cámara se posiciona en el nuevo escenario.
- Sin desbloqueo se conserva el escenario jugado.
- No existen transiciones duplicadas ni estados incorrectos.

---

## FASE 5 — Alerta visual antes de los combates contra jefes

**Estado:** Prueba pendiente (implementada 2026-12-11). En la Fase 2 del generador (pantalla limpia), antes de pedir `BossEntrada` o la entrada directa: objeto nuevo `TextoAlertaBoss` (copia roja de `TextoCuentaRegresiva`), texto `Alerta_Boss` es/en, config `ConfigGame.UI.AlertaBoss` (Entrada 0.35, Pausa 1, Salida 0.35, EscalaInicio 2.5, PosY 0.4, Activa). Estado en `Temporal.Generador.Boss.Alerta`, se reinicia al crear el jefe. Sin sonido.

### Objetivo

Incorporar una presentación visual consistente antes de todas las entradas a combates contra jefes.

### Comportamiento esperado

- Mostrar el texto grande `¡ALERTA!`.
- Reproducir una animación de entrada.
- Mantener una breve pausa visual.
- Reproducir una animación de salida.
- Comenzar el combate después de la presentación.

### Aspectos técnicos

- Localizar todas las rutas de entrada a jefes.
- Comprobar si existe un sistema común de activación.
- Integrar la alerta sin duplicar eventos.
- Evitar que se active varias veces para un mismo jefe.
- Respetar las transiciones y condiciones actuales de combate.
- Comprobar compatibilidad con todos los escenarios y tipos de jefe.

### Criterios de aceptación

- Todas las entradas a jefes muestran la alerta.
- La presentación tiene una duración consistente.
- No se reproduce más de una vez por entrada.
- No interfiere con el inicio del combate.
- Funciona en todos los escenarios.

---

## FASE 6 — Posicionamiento individual de monedas y fragmentos

**Estado:** Prueba pendiente (implementada 2026-12-11). `ConfigGame.UI.Economia.Menus.<Menu>.IconoX/IconoY/TextoX/TextoY` (escena `Menu Principal`); aplicados en el evento 7.5 al cambiar de menú. Valores iniciales = posiciones actuales (ajustar en la DB).

### Objetivo

Separar la posición visual de los contadores de monedas y fragmentos en los menús.

### Comportamiento esperado

- El contador de monedas tiene una posición individual.
- El contador de fragmentos tiene una posición individual.
- Ambos elementos mantienen una alineación coherente.
- Los contadores no dependen de una posición compartida.
- Su presentación se mantiene consistente en los menús correspondientes.

### Aspectos técnicos

- Localizar todos los contadores.
- Revisar anclajes y posiciones.
- Revisar contenedores y elementos padres.
- Comprobar márgenes y alineación.
- Revisar escalado y resoluciones.
- Comprobar que no existan superposiciones.

### Restricciones

- No modificar las cantidades.
- No modificar los sistemas de recompensas.
- No modificar la persistencia de monedas o fragmentos.
- No cambiar otros elementos de interfaz sin necesidad.

### Criterios de aceptación

- Monedas y fragmentos tienen posiciones independientes.
- No existen superposiciones.
- La presentación es consistente en todos los menús afectados.
- Los valores mostrados siguen siendo correctos.

---

# 4. Orden de ejecución

| Orden | Fase | Prioridad |
|---|---|---|
| 1 | Fase 0 — Auditoría y preparación | Obligatoria |
| 2 | Fase 1 — Normalización de nombres | Alta |
| 3 | Fase 2 — Sistema de daño progresivo | Muy alta |
| 4 | Fase 3 — Carga de habilidad | Alta |
| 5 | Fase 4 — Desbloqueo de escenarios | Media |
| 6 | Fase 5 — Alerta de jefes | Media |
| 7 | Fase 6 — Contadores de menú | Media |

El orden puede ajustarse si la auditoría revela dependencias técnicas que justifiquen otra secuencia.

No comenzar una fase que dependa de otra hasta que sus requisitos estén validados.

# 5. Control de progreso

Cada fase debe registrar uno de estos estados:

- **Pendiente:** todavía no se ha comenzado.
- **En auditoría:** se están investigando dependencias.
- **En diseño:** se está definiendo la solución.
- **Lista para implementar:** diseño revisado y aprobado.
- **En implementación:** Claude está realizando cambios.
- **Validación estática:** archivos y referencias revisados.
- **Prueba pendiente:** falta comprobar en GDevelop.
- **Validada:** comportamiento probado correctamente.
- **Bloqueada:** existe una dependencia o problema que impide avanzar.

Una fase no se considera finalizada únicamente porque el JSON sea válido.

# 6. Registro de decisiones técnicas

Las decisiones que todavía deben definirse son:

1. Frecuencia, duración y daño definitivos del veneno.
2. Frecuencia, duración y daño de la quemadura, conservando inicialmente el comportamiento actual.
3. Daño de detonación del sangrado y regla de consumo de acumulaciones.
4. Fórmula y factor de carga de habilidad.
5. Tratamiento específico de jefes en la generación de carga.
6. Duración y estilo de la alerta de jefe.
7. Detalles de animación y desplazamiento de cámara en desbloqueos.

No establecer valores definitivos sin revisar el comportamiento actual y realizar pruebas de balance.

# 7. Protección del proyecto

Durante toda esta etapa:

- Mantener respaldos antes de modificaciones importantes.
- Revisar el estado de Git antes de editar.
- No sobrescribir cambios ajenos.
- Mantener separados los cambios por fase.
- Validar la integridad de `Astraflare.json`.
- Revisar referencias y dependencias afectadas.
- No borrar código o variables sin demostrar que están obsoletos.
- Mantener herramientas de debug identificadas como debug.
- No confundir validación estática con pruebas de ejecución.

# 8. Documentación relacionada

Este documento debe mantenerse coordinado con:

- `CLAUDE.md`: instrucciones permanentes de trabajo.
- `Documentacion/Arquitectura.md`: arquitectura y organización técnica.
- `Documentacion/EstadoProyecto.md`: bugs, auditorías, pendientes, decisiones y validaciones.

`PlanImplementacion.md` contiene la planificación y el seguimiento de esta etapa. No debe duplicar toda la documentación técnica ni convertirse en un registro detallado de cada modificación.

---

# 9. Estado general de la etapa

**Estado:** Planificación.

**Implementación:** No iniciada.

**Próximo paso:** probar las Fases 3 a 6 en el juego.

**Condición para comenzar:** disponer de un mapa de dependencias de los seis sistemas y revisar los riesgos antes de modificar archivos.

**Objetivo final:** completar estas mejoras de forma controlada, modular y verificable, manteniendo la estabilidad de Astraflare y preparando una base técnica sólida para la versión alfa.