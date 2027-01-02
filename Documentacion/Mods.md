# Mods de jugadores (r88, 2027-01-01, prueba en teléfono pendiente)
Un mod es un archivo `.json` con datos e imágenes, nunca código. Se crea con `Herramientas/mods/creador_mods.html`, que es una página suelta: funciona sin conexión en PC y en el navegador del teléfono, y se puede dar a los jugadores.

**Crear:** abre el creador, añade enemigos, jefes, niveles o mejoras y pulsa «Descargar mod». «Abrir un mod» permite seguir editando uno tuyo.
**Instalar:** en el juego, Opciones, Mods, Instalar un mod, elige el archivo y reinicia. Ahí mismo se apagan y se borran.

## Qué puede hacer
| Contenido | Cómo |
|---|---|
| Enemigo | Comportamiento de uno existente con otros números, dibujos y tamaño; o «a medida», solo con números (máximo 3 por mod) |
| Jefe | Uno de los 5 jefes con otros dibujos, vida, frecuencia y números de cada ataque |
| Nivel | Paisaje, música y ritmo de un nivel existente, con sus enemigos, dificultad y jefe final. Sale en el mapa, desbloqueado |
| Mejora | Carta con un efecto existente, su cantidad, niveles, icono y textos |
| Otros datos | Apartado avanzado: cualquier ruta permitida de `Datos` y `ConfigGame` (proyectiles, habilidades, patrones, ambiente, diálogos) |

## Qué no puede hacer
- Comportamientos, ataques o efectos de mejora que no existan: necesitan eventos en GDevelop.
- Sonidos y música propios, ni fichas del Códice para sus enemigos.
- Dos enemigos del mismo mod con la misma base (salvo «a medida»): un mod viste el objeto de su base mientras dura su nivel.

## Reglas
- **Alcance:** los enemigos y jefes de un mod con niveles solo cambian en esos niveles. Las mejoras y los datos avanzados cambian todo el juego. Si dos mods cambian lo mismo, gana el último instalado.
- **Progreso:** se conserva en la misma partida. Al quitar un mod, lo demás sigue igual.
- **Cooperativo:** los dos teléfonos necesitan los mismos mods activos; si no, no conectan (como con versiones distintas).
- **Arranque seguro:** si el juego no llega a abrirse con mods, la siguiente vez entra sin ellos.
- **Tamaño:** 2 MB entre todos los mods; imágenes PNG de hasta 1024 píxeles de lado.

## Formato
El de `Paquetes.md` en un solo archivo, sin `Grupos` y con `Autor`, `Descripcion` e `Imagenes` (`{"nombre.png": "data:image/png;base64,..."}`). Solo es obligatorio `Nombre`. Un texto en un solo idioma se usa en los tres. Para convertir un paquete, abre el creador, «Abrir un mod», y elige a la vez su `contenido.json` y sus PNG.

**Rutas permitidas:** `Datos.` Bestiario, Dialogos, Escenarios, Mejoras, MejorasPermanentes, Musica y Paginas; `ConfigGame.` AudioCamara, Combate, Generador y UI. Perfil, guardado, red y anuncios quedan fuera.

**El juego rechaza el archivo** si tiene apartados desconocidos, rutas no permitidas, valores de otro tipo, enemigos que no existen o imágenes que no sean PNG. Un número válido pero absurdo sí entra: puede hacer un nivel injugable o regalar monedas y fragmentos, que sí se guardan. `Herramientas/mods/mod_ejemplo.json` es un mod listo para probar.

**Prueba:** `node Herramientas/probar/jugar.js <build> Herramientas/probar/probar_mods.js`.
