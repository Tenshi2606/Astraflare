# Herramientas

Todo se ejecuta desde la raíz del proyecto, por ejemplo `python3 Herramientas/validar/validar_contenido.py`.

| Carpeta | Qué hay | Cuándo se usa |
|---|---|---|
| `validar/` | `validar_contenido.py` (llama a los demás validadores) y `contenido.py`, su base común | Siempre, después de editar o añadir contenido |
| `probar/` | `jugar.js` abre el juego exportado sin el editor; los `probar_*` son las pruebas | Antes de dar algo por terminado |
| `mods/` | Creador de mods, generador de sus datos, instalador de paquetes y ejemplos | Al añadir contenido que deba salir en el creador, o al instalar un paquete |
| `arte/` | `generar_*` de imágenes. `arte_mundos.py` y `generar_caverna_prismatica.py` son la base de los demás mundos | Para rehacer dibujos provisionales. Sobrescriben los PNG con el mismo nombre. `arte/fuentes/` guarda los dibujos de partida que el juego no carga |
| `audio/` | `generar_*` de música, efectos y voces | Para rehacer sonidos. Si el script pide carpeta de salida, dale una temporal y copia cada sonido a su subcarpeta de `assets/sfx/` |
| `datos/` | `mover_variables.py` y el mapa de la mudanza de variables de r84 | Solo si se vuelven a mover rutas de variables |

Los `generar_*` de música que dicen `cd Herramientas/audio` en su cabecera se lanzan desde esa carpeta.

Un archivo nuevo va en la carpeta de su tipo, nunca suelto aquí.
