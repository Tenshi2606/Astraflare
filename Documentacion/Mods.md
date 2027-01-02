# Mods de jugadores (r88, ampliado en r93, 2027-01-02, prueba en teléfono pendiente)
Un mod es un archivo `.json` con datos e imágenes, nunca código. Se crea con `Herramientas/mods/creador_mods.html`, que es una página suelta: funciona sin conexión en PC y en el navegador del teléfono, y se puede dar a los jugadores.

**Crear:** abre el creador, añade contenido y pulsa «Descargar mod». «Abrir un mod» permite seguir editando uno tuyo.
**Aprender:** «Abrir un ejemplo» carga uno de los tres de `Herramientas/mods/ejemplos/`: un enemigo por pasos, un jefe completo y una maniobra entre dos enemigos. Cámbialos y pulsa «Ver»: la vista previa usa los mismos módulos que el juego.
**Instalar:** en el juego, Opciones, Mods, Instalar un mod, elige el archivo y reinicia. Ahí mismo se apagan y se borran.

## Qué puede hacer
| Contenido | Cómo |
|---|---|
| Enemigo | Comportamiento de uno existente con otros números, dibujos y tamaño; «a medida», solo con números; o **«a medida, por pasos»**: la lista de lo que hace, en orden |
| Jefe | Uno de los 5 jefes con otros dibujos, vida y números; o **«Jefe a medida»**: ataques, movimiento entre ataques, manos articuladas y cambios de fase propios |
| Coreografía | Los pasos de un ataque de jefe: movimiento, avisos, manos, disparos, piezas sueltas e interrupciones |
| Bala | Parte de una del juego y cambia números, o su trayectoria por tramos |
| Maniobra | Dos enemigos del mod que hacen algo juntos, y qué pasa si los interrumpes |
| Nivel | Paisaje, música y ritmo de un nivel existente, con sus enemigos, dificultad y jefe final. Sale en el mapa, desbloqueado |
| Mejora | Carta con un efecto existente, su cantidad, niveles, icono y textos |
| Otros datos | Apartado avanzado: cualquier ruta permitida de `Datos` y `ConfigGame` |

## Enemigo por pasos
Cada paso dice cuánto dura, cómo se mueve y qué hace mientras. Al acabar la lista vuelve a `Bucle` y, tras `Ciclos` vueltas, se va.
- **Avisar antes de atacar:** un paso con `Flash` y sin disparo, de 0,5 s o más, justo antes del que dispara o embiste.
- **Ir a la columna del jugador:** `Ref: Columna` usa su X y la altura que pongas. `Ref: Jugador` usa también su altura, y el enemigo bajará hasta él.
- **Piezas sueltas:** otro enemigo marcado como «pieza suelta» se crea con `Crear`. No sale solo en el nivel ni da botín.
- **Interrumpirlo:** `Corta` salta a otro paso si recibe daño o pierde una pieza.

## Jefe a medida
1. Crea las **coreografías**. Una buena se lee así: aviso, golpe, descanso.
2. En el jefe, añade **ataques** y marca qué coreografías usa cada uno en la fase 1. Marcar otras en la fase 2 o 3 cambia el comportamiento; vacío = las mismas.
3. **Marcha:** la coreografía que repite entre ataques.
4. **Cambio:** el ataque con el que abre cada fase. Con `Peso` 0 solo sale ahí.
5. **Manos:** con ellas puestas, `G1` es la mano del lado del ataque y `G2` la otra. `Garra` las hace golpear; `Corta` con `Por: Mano` deja que el jugador interrumpa el ataque dañándolas.

Movimientos del cuerpo (`Mov`): `Ir`, `Ruta` (sigue el camino dibujado con `Traza`), `Perseguir`, `Rastro` (recorre el camino que hizo el jugador), `Orbita`, `Pendulo`, `Martillo` (gira sobre un punto y sale lanzado), `Resbala` (rebota en los bordes) y `Salto`. Ritmos (`Perfil`): `Lineal`, `Golpe`, `Freno`, `Impulso`, `Patas`. `Coraza` menor que 1 protege y mayor que 1 deja expuesto: úsala para la ventana de respuesta.

La lista entera de campos, con su explicación y sus límites, sale en el propio creador («Añadir un campo»). Viene de `Modulo_Esquema`, que también leen el juego y los validadores.

## Qué no puede hacer
- Un movimiento o efecto de mejora que no exista: eso sí necesita tocar el motor.
- Sonidos y música propios (puede usar los del juego), ni fichas del Códice para sus enemigos.
- Más de **un jefe a medida** y más de **tres enemigos a medida** por mod, contando las piezas sueltas.
- Dos enemigos del mismo mod con la misma base, salvo los «a medida»: un mod viste el objeto de su base mientras dura su nivel.

## Reglas
- **Alcance:** enemigos, jefes y maniobras de un mod con niveles solo existen en esos niveles. Las balas y coreografías llevan el nombre del mod delante, así que no pueden pisar las del juego. Las mejoras y los datos avanzados cambian todo el juego. Si dos mods cambian lo mismo, gana el último instalado.
- **Progreso:** se conserva en la misma partida. Al quitar un mod, lo demás sigue igual.
- **Cooperativo:** los dos teléfonos necesitan los mismos mods activos; si no, no conectan (como con versiones distintas).
- **Arranque seguro:** si el juego no llega a abrirse con mods, la siguiente vez entra sin ellos.
- **Tamaño:** 2 MB entre todos los mods; imágenes PNG de hasta 1024 píxeles de lado.
- **Topes de combate:** 40 pasos por lista, 120 balas por paso, 8 piezas sueltas y 24 disparos por paso.

## Formato
El de `Paquetes.md` en un solo archivo, sin `Grupos` y con `Autor`, `Descripcion` e `Imagenes` (`{"nombre.png": "data:image/png;base64,..."}`). Solo es obligatorio `Nombre`. Un texto en un solo idioma se usa en los tres. Para convertir un paquete, abre el creador, «Abrir un mod», y elige a la vez su `contenido.json` y sus PNG.

| Apartado nuevo (r93) | Contenido |
|---|---|
| `Balas` | `{<Mod>_<X>: {Base, Velocidad, Escala, VidaUtil, MultDano, Inofensivo, Atravesar, Tramos}}` |
| `Coreografias` | `{<Mod>_<X>: [pasos]}` |
| `Maniobras` | `{<Mod>_<X>: {A, B, Dura, PasosA, PasosB, CorteA, CorteB, ...}}`. El nivel la usa con `Maniobras: {<Mod>_<X>: tramo}` |
| `Objetos.<X>.Guion` | `{Pasos, Bucle, Ciclos, ...}`, con `Base` `Enemigo_Plantilla` |
| `Objetos.<X>.Jefe` | `{Ataques, Marcha, Cambio, Manos, Reposo}`, con `Base` `Jefe_Plantilla` |
| `Dibujos.PiezaBoss` | Animaciones `ManoPlantillaI`, `ManoPlantillaD` y `EslabonPlantilla`: los dibujos de las manos |

**Rutas permitidas:** `Datos.` Bestiario, Dialogos, Escenarios, Mejoras, MejorasPermanentes, Musica y Paginas; `ConfigGame.` AudioCamara, Combate, Generador y UI. Perfil, guardado, red y anuncios quedan fuera. Coreografías, guiones y maniobras tampoco se escriben por ruta: tienen su apartado, que se comprueba paso a paso.

**El juego rechaza el archivo** si tiene apartados desconocidos, rutas no permitidas, valores de otro tipo o fuera de límite, pasos que no existen, demasiadas balas, enemigos, balas, sonidos o coreografías que no existen, o imágenes que no sean PNG. El mensaje dice el sitio y el motivo, por ejemplo «paso 2 Vel: debe ser un numero de…». Los pasos se cuentan desde 0, como en el creador. En los datos avanzados, un número válido pero absurdo sí entra: puede hacer un nivel injugable o regalar monedas y fragmentos, que sí se guardan. `Herramientas/mods/mod_ejemplo.json` es otro mod listo para probar, sin pasos.

## Si cambias el motor
Un campo nuevo se escribe en su módulo y en `Modulo_Esquema`. Después ejecuta `python3 Herramientas/mods/generar_creador_mods.py`, que copia al creador los módulos, las balas y los ejemplos del proyecto.

**Pruebas** (con el juego exportado en `<build>`): `node Herramientas/probar/jugar.js <build> Herramientas/probar/probar_mods.js`, lo mismo con `probar_mods_ejemplos.js`, y `node Herramientas/probar/probar_creador.js` para el creador.
