# Paquetes de contenido (r87, 2027-01-01)
Un paquete es una carpeta con `contenido.json` y sus imágenes y sonidos. Añade contenido al proyecto sin crear eventos. Ejemplo completo: `Herramientas/mods/paquete_ejemplo` (un enemigo, un nivel y una mejora).

**Instalar:** cierra GDevelop, guarda en git y ejecuta desde la raíz (necesita Python con Pillow: `pip install pillow`):
```
python Herramientas/mods/instalar_contenido.py Herramientas/mods/paquete_ejemplo --probar   (comprueba, no guarda)
python Herramientas/mods/instalar_contenido.py Herramientas/mods/paquete_ejemplo
```
Solo guarda si pasan todos los validadores. **Quitar:** volver al commit anterior. Con GDevelop abierto, guardar desde el editor borraría lo instalado.

## Apartados de `contenido.json` (todos opcionales menos `Nombre`)
| Apartado | Qué hace |
|---|---|
| `Nombre` | Letras, números y `_`. Las imágenes van a `assets/contenido/<Nombre>/` |
| `Objetos` | `{Nuevo: {Base, Animaciones, Preescala, Grupos, Variables}}`. `Variables` cambia datos propios del objeto, como los ataques de un jefe: `{"Stats.Ataques.TormentaAlas": {"Cantidad": 3}}`. Copia el objeto `Base` con sus variables, efectos y grupos; `Grupos` añade otros |
| `Dibujos` | Animaciones nuevas en objetos que ya existen: `BestiarioPrevia` (Códice), `VistaPreviaNivel` (mapa), `CartaMejora` e `IconoMejora` |
| `Copiar` | `{ruta nueva: ruta existente}`. Lo normal para un nivel: partir de otro y cambiar lo necesario en `Datos` |
| `Datos` | `{ruta: {campos}}`. Mezcla: crea lo que falta y cambia lo que existe. Una lista se sustituye entera |
| `Anadir` | `{ruta de una lista: [elementos]}` |
| `Textos` | `{es, en, pt: {clave: texto}}`. Faltar un idioma es un error |

- **Animación:** `{"Archivos": [...], "Tiempo": 0.1, "Bucle": true}` o `{"Igual": "OtraAnimacion"}`. Un enemigo usa `Idle`, `Aviso` y `Dead`. El nombre del archivo es el del recurso: no puede repetirse en el juego.
- **Solo toca `Datos.*` y `ConfigGame.*`,** nunca eventos ni guardado. Avisa de los campos que ninguna otra entrada tiene (suele ser una errata).
- **Cooperativo:** los dos teléfonos necesitan el mismo contenido. Cambia la versión del juego al publicarlo: las versiones distintas no se conectan.

## Enemigo con un comportamiento que ya existe
`Base` = el enemigo cuyo comportamiento quieres; en `Enemigos.DB`, el mismo `TipoIA` y `EstadoInicial` y los números que quieras. Hereda sus grupos `IA_*`.

## Enemigo por datos (`IA_Compuesto`)
`Base` = `Enemigo_Plantilla`, `Grupos` = `["Grp_Enemigos"]`, `TipoIA` = `Compuesto`, `EstadoInicial` = `Bajando`. Campos de `Stats`:
| Campo | Efecto |
|---|---|
| `Movimiento.VelocidadBase` (o `VelocidadMin` y `VelocidadMax` con `VelocidadBase` 0) | Bajada, px/s |
| `Movimiento.VelocidadX` | Diagonal |
| `Movimiento.Amplitud`, `Periodo` | Onda lateral: píxeles a cada lado y segundos por vuelta |
| `Movimiento.Seguir` 1 + `VelocidadLateral` | Busca la columna del jugador |
| `Movimiento.TiempoParado`, `ParadaYMin`, `ParadaYMax`, `VelocidadLateral` | Se para a esa altura, patrulla y después se va |
| `Disparo.Cadencia` | Segundos entre ataques; 0 = no ataca |
| `Disparo.TiempoAviso` | Destello y animación `Aviso` antes de disparar. No bajar de 0,3 |
| `Disparo.ProyectilesPorRafaga`, `AnguloCono` | 1 = bala; 3 y 40 = abanico; 8 y 360 = anillo |
| `Disparo.Apuntar` 1, o 0 con `Angulo` (90 = abajo) y `Giro` | Hacia el jugador, o dirección fija que gira en cada salva |
| `TipoProyectil` | Una entrada de `ConfigGame.Combate.Proyectiles.DB` |

## Enemigo por pasos, ataque de jefe y maniobra (r93)
Son datos, no eventos:
| Qué | Dónde se escribe en `Datos` |
|---|---|
| Enemigo por pasos | `Base` = `Enemigo_Plantilla`, `Grupos` = `["Grp_Enemigos", "IA_Guion"]`, `TipoIA` = `Guion`, `EstadoInicial` = `Activo`, y sus pasos en `ConfigGame.Combate.Enemigos.Guiones.<Objeto>` |
| Ataque de jefe | La lista de pasos en `ConfigGame.Combate.Bosses.Coreografias.DB`, su nombre por fase en `.Pools`, y en el jefe `Stats.Ataques.<X>` con `Primitiva` `Coreografia` |
| Maniobra | `ConfigGame.Combate.Maniobras.DB` y `Maniobras` en el nivel |

Recetas en `Arquitectura.md` «(r90)» y «(r93)». Lo más cómodo es armarlo y verlo en el creador de mods, y copiar los pasos.

## Lo que un paquete no puede hacer
Un movimiento o efecto de mejora que el motor no tenga necesita eventos o código en GDevelop. Se instala en el proyecto, antes de exportar. Para que lo instale un jugador dentro del juego, conviértelo en mod (`Mods.md`).
