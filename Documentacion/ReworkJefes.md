# Originalidad de los jefes y repertorio de combate (r90, 2027-01-01)
Lectura del archivo, no opinión: cada ataque se clasifica por la primitiva que lo mueve, no por su dibujo ni sus números.

## 1. Auditoría (antes del cambio)
**Reparto de primitivas en los 15 jefes:** `Guion` 45 ataques en 11 jefes, `Disparo` 9 en 5, `Circulos` 9 en 8, `Vuelo` 9 en 6, `Marcas` 7 en 5, `Orbita` 6 en 5, `Abanico` 5 en 5, `Invocacion` 5 en 4, `Brazos` 2 y `Embestida` 2; `Barrido`, `Rafagas`, `Lluvia` y `LluviaEnemigos`, 1 cada una.
**Causa del reciclaje:** `Guion` solo suelta balas desde un punto mientras el jefe está quieto o a la deriva. El cuerpo nunca participa. Además, los diez jefes voladores nuevos comparten el mismo vaivén de seno entre ataques.

### Movimientos por jefe
| Jefe | Entre ataques | Al atacar |
|---|---|---|
| Tronco Aeronáutico | tres posiciones laterales | cruza la pantalla (`Barrido`), caída con carril |
| Brote Guardián | quieto | brazos que barren |
| Corazón del Bosque, Matriarca | quietos | quietos |
| Hexáptero Primigenio | vaivén | rutas y picados rectos, giro |
| Cangrejo Colosal, Coloso y los ocho de Elemental, Psíquico y Cielos | el mismo vaivén | quietos, o los mismos picados rectos del Primigenio |

### Ataques de los dos jefes de la Caverna
| Ataque | Viene de | Veredicto |
|---|---|---|
| Embate Tectónico | `Embestida` del Tronco, mismos pasos | 3. Implementación nueva |
| Pinza Demoledora | `Brazos` del Brote | 2. La idea vale; necesita que la pinza viaje de verdad |
| Aplastamiento Cruzado | `Vuelo` del Primigenio | 3. Nueva |
| Cañón de Cuarzo | `Disparo` común | 3. Nueva |
| Lluvia de Fragmentos | `Guion` de la Matriarca | 3. Nueva |
| Coraza Resonante | `Circulos` común | 2. Se conserva la protección, cambia todo lo demás |
| Rayo Prismático | `Guion` (rayo de Flor Láser) | 2. Falta que los cristales participen |
| Lanzas Geódicas | `Guion` desde los bordes | 3. Nueva |
| Refracción Cristalina | `Guion`; los cristales son balas | 2. Cristales de verdad |
| Erupción Geódica | `Marcas` común | 3. Nueva |
| Órbita de Cristales | `Orbita` de la Matriarca | 2. Órbitas con destino |
| Cañón del Núcleo | `Guion` en abanico | 3. Nueva |

**Se conservan (1):** Barrido y Meteoros del Tronco; Brazos y Raíces del Brote; Vórtice y rutas del Primigenio; Baile de Primavera y Secuencia Eclipse de la Matriarca; Muro de raíces del Corazón.
**Conviene revisar después, fuera de este encargo:** los ocho jefes de Elemental, Psíquico y Cielos tienen el mismo defecto. Las primitivas de abajo sirven para ellos.

### Infraestructura que se reutiliza (4)
Cola de proyectiles y `Ruptura`, `PiezaBoss` con barra y enlace, enemigos por guion (`IA_Guion`), réplica de jefe, piezas y enemigos en red, fases, coraza, agotamiento, transiciones, luces y muerte por etapas.
