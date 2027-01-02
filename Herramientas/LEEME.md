# Herramientas

Todo se ejecuta desde la raíz del proyecto, por ejemplo `python3 Herramientas/validar/validar_contenido.py`.

| Carpeta | Qué hay | Cuándo se usa |
|---|---|---|
| `validar/` | `validar_contenido.py` (llama a los demás validadores) y `contenido.py`, su base común | Siempre, después de editar o añadir contenido |
| `probar/` | `jugar.js` abre el juego exportado sin el editor; los `probar_*` son las pruebas | Antes de dar algo por terminado |
| `mods/` | Creador de mods, generador de sus datos, instalador de paquetes y `ejemplos/` | Ejecutar `generar_creador_mods.py` al añadir contenido, al cambiar un módulo de combate o su esquema. Instalador: al añadir un paquete |
| `arte/` | `generar_*` de imágenes. `arte_mundos.py` y `generar_caverna_prismatica.py` son la base de los demás mundos | Para rehacer dibujos provisionales. Sobrescriben los PNG con el mismo nombre. `arte/fuentes/` guarda los dibujos de partida que el juego no carga |
| `audio/` | `generar_*` de música, efectos y voces | Para rehacer sonidos. Si el script pide carpeta de salida, dale una temporal y copia cada sonido a su subcarpeta de `assets/sfx/` |

Los `generar_*` de música que dicen `cd Herramientas/audio` en su cabecera se lanzan desde esa carpeta.

## Qué prueba lanzar
| Si tocas | Lanza |
|---|---|
| Datos o eventos, siempre | `validar/validar_contenido.py` |
| Mundo Elemental o maniobras | `probar/probar_elemental.js` |
| Espíritus | `probar/probar_espiritus.js` |
| Mods o esquema de pasos | `probar/probar_mods.js`, `probar/probar_mods_ejemplos.js` y `probar/probar_creador.js` |
| Cooperativo | `probar/probar_red.js` |
| Guardado | `probar/probar_guardado.py` y `probar/probar_partida.js` |
| Niveles o imágenes | `probar/probar_imagenes.js` |
| Equilibrio de un nivel (piloto automático, `NIVEL` y `FUERZA`) | `probar/probar_cueva.js` |

Un archivo nuevo va en la carpeta de su tipo, nunca suelto aquí.
