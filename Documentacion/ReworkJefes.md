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

## 2. Primitivas nuevas
Cómo se escriben: `Arquitectura.md`, «Coreografías de jefe (r90)» y «Balas con tramos (r90)».
| Primitiva | Qué aporta | Quién la usa hoy |
|---|---|---|
| `Coreografia` | Secuencia de pasos donde el cuerpo, las pinzas, los disparos y los cristales van juntos | los dos jefes |
| Movimiento por perfil | `Patas` (a zancadas), `Golpe`, `Freno`, `Impulso`, `Lineal`; ruta curva telegrafiada, persecución limitada, órbita | los dos |
| `Marcha` | Cómo se mueve entre ataques, por fase (`Patas` o `Elipse`) | los dos |
| Pinza con pose | La pieza viaja a la zona marcada, orbita el cuerpo o sale del borde, con brazo de eslabones | Cangrejo |
| Apertura elegida | `Abre`, `Libre`, `Salta`: la salida se decide antes y se dibuja en el aviso | los dos |
| Nodos | Cristales con vida propia que el jefe crea, recoloca, conecta y consume | los dos |
| `Tramos` | La bala cambia de velocidad, gira, se arma tarde o rebota | cinco balas |

**Reutilizado:** cola de proyectiles y `Ruptura`, `IA_Guion` (los cristales son enemigos por guion), `PiezaBoss`, fases, coraza, agotamiento, transiciones, réplica en red, luces, muerte por etapas.

## 3. Cangrejo de Cuarzo Colosal
Camina a zancadas, se inclina y frena. Pelea con el cuerpo y cambia de distancia con cada ataque.
| Ataque | Fase | Cómo se lee y se esquiva |
|---|---|---|
| Sentencia de Cuarzo | 1 | La pinza sube, marca la zona y el pasillo seguro; golpea ahí |
| Guillotina Prismática | 1 | Pinzas en los dos bordes, franja marcada; una fila queda libre |
| Barrido de las Profundidades | 1 | La pinza recorre un arco y los cristales salen por la tangente |
| Embestida de Pinza | 1 | Ruta curva dibujada; recula dejando cristales que estallan (desde la 2) |
| Ruptura de la Coraza | 1 | Se cierra (recibe el 20 %), suelta capas con hueco que gira y queda aturdido (recibe casi el doble) |
| Mina Geódica | 2 | Cristales que se cargan, apuntan y al final estallan; se pueden romper antes |
| Prisión de Pinzas | 2 | Dos medios cercos que se cierran con una salida marcada |
| Giro de Caparazón | 2 | El giro del cuerpo mueve el origen y el ángulo de los disparos |
| Furia Geódica | 3 | Encadena embestida, barrido y golpe; el núcleo queda expuesto al final |

**Fases:** 1, golpes sueltos. 2, aparecen minas, repliegues y golpes dobles. 3, cadenas de tres acciones con ventanas de núcleo expuesto. Con las pinzas rotas el cuerpo sigue atacando; probado.

## 4. Coloso Geódico
Flota en elipse y busca un sitio fijo según el ataque. Su amenaza son los cristales, que siguen vivos y orbitando entre un ataque y otro.
| Ataque | Fase | Cómo se lee y se esquiva |
|---|---|---|
| Catedral de Luz | 1 | Coloca cristales, dibuja el hilo de la ruta y después dispara el rayo que se parte en ellos |
| Satélites Geódicos | 1 | Los cristales orbitan a distinta velocidad y salen por la tangente disparando |
| Meridiano Prismático | 1 | Aviso con sentido de giro; el rayo barre su arco acelerando |
| Fractura en Cascada | 1 | Geodas que se parten en destinos marcados |
| Jardín de Agujas | 2 | Filas que crecen, brillan y salen por turnos |
| Colapso del Núcleo | 2 | Absorbe los cristales; una onda por cada uno que sobreviva, con hueco que cambia. Romperlos antes la debilita |
| Núcleo Desatado | 3 | El núcleo salta entre cristales y dispara anillos mientras los rayos unen el triángulo |

**Fases:** 1, ataques sueltos. 2, los cristales quedan en pie y cambian el siguiente ataque. 3, el núcleo se separa, el cuerpo se abre y todo se recoloca sin parar.

## 5. Evaluación (fase 5 del encargo)
Medido con un piloto automático sencillo que esquiva (40 s por fase, sin contar la invulnerabilidad tras un golpe). Sirve para comparar jefes, no para decir lo difíciles que son para una persona.
| Jefe | Golpes por minuto, fases 1 / 2 / 3 | Balas a la vez, máximo | Tiempo medio por fotograma (PC, sin dibujar) |
|---|---|---|---|
| Tronco Aeronáutico (referencia) | 33 / 30 / 27 | 33 | 3,3 / 2,5 / 2,4 ms |
| Cangrejo de Cuarzo | 14 / 23 / 29 | 90 | 4,0 / 3,5 / 2,8 ms |
| Coloso Geódico | 14 / 20 / 18 | 101 | 4,5 / 4,6 / 4,6 ms |
| Brote Guardián (referencia) | sin medir | 50 | 4,2 / 3,4 / 3,2 ms |

- **Movimiento y ataque unidos:** todos menos Jardín de Agujas y Fractura, donde el jefe se coloca y se queda quieto a propósito.
- **Más flojos en originalidad:** Ruptura de la Coraza (anillos con hueco; lo nuevo es el castigo posterior) y Fractura en Cascada (bala que se parte; lo nuevo son los destinos marcados).
- **A vigilar en teléfono:** Coloso, por la suma de cristales, hilos y rayos; y las 90 a 101 balas de Ruptura y Núcleo Desatado en la fase 3.

## 6. Arte provisional
Lo genera `Herramientas/arte/generar_rework_jefes.py`. Se sustituye con el mismo nombre de archivo. Falta arte definitivo de: pinza abierta de cada lado, eslabón del brazo, cambio de fase del Cangrejo, los tres cristales (reposo, carga, rotura), marcas de zona, pasillo, ruta y franja, hilo y meridiano, geodas y agujas.

## 7. Mundo Elemental (r93, 2027-01-02)
Propuesta aprobada por Tenshi: https://claude.ai/artifact/TEAfwLXnSASj7RX8EV1yP2

**Titán de los Elementos: una montaña que se arrastra hacia ti.** Clava un puño, tira del cuerpo y clava el otro. El puño clavado anuncia adónde irá. Los puños se pueden golpear: si cede el que lo sostiene, resbala y abre el núcleo.
| Ataque | Fase 1, montaña | Fase 2, glaciar | Fase 3, tormenta |
|---|---|---|---|
| `PesoColosal` | Péndulo desde un puño, con piedras en los extremos | Muro por los dos lados | Lanza los dos puños |
| `FuerzaBruta` | Arranca una losa y la empuja | Martillo: gira sobre un puño y sale lanzado | Río de piedra de puño a puño, que se dobla e invierte |
| `GolpeErrante` | Puño perdido: rebota, se clava y va a buscarlo | Patinazo: resbala y rebota hasta romper su hielo | Desplome: cae en piezas que se atraen y queda encajado |

**Arconte Primordial: un cazador que usa tu recorrido.** Recorre toda la pantalla, sale por un borde y vuelve por otro con una marca previa.
| Ataque | Fase 1, cielo | Fase 2, mar y piedra | Fase 3, tormenta |
|---|---|---|---|
| `RastroTrueno` | Recorre tu propio camino | Igual | Elige según estés en movimiento, quieto o abajo: rastro, pilares o marea |
| `TerrenoVivo` | Ojo del huracán: hay que andar con la zona tranquila | Marea alta, tres saltos desde el agua | Caza doble |
| `CazaSilencio` | | Desaparece, entra, frena y gira en ángulo recto hacia donde huiste | Juicio: encadena terrenos sin limpiar el anterior |
| `Pararrayos` | | Pilares que te cubren de la ventisca y después atraen el rayo | Ojo del huracán |

**Medido** (juego exportado en navegador de PC, mismo piloto, 60 s por jefe, 2027-01-02):
| Jefe | Media por fotograma | Percentil 95 | Balas, media y máximo |
|---|---|---|---|
| Titán de los Elementos | 3,3 ms | 4,8 ms | 5 y 21 |
| Arconte Primordial | 2,8 ms | 3,9 ms | 10 y 37 |
| Cangrejo de Cuarzo Colosal | 4,3 ms | 6,8 ms | 15 y 90 |
| Coloso Geódico | 4,4 ms | 6,3 ms | 12 y 47 |

Ninguno de los dos estuvo por debajo del jugador más de 0,4 s seguidos en esa medición.

**Arte provisional de r93:** enemigos, columnas y bola, los tres cuerpos del Titán con puños y eslabones, el Arconte, la Salamandra por trozos, y las balas y marcas nuevas. Se sustituye con el mismo nombre de archivo. Generador: `Herramientas/arte/generar_mundo_elemental.py`. Los jefes usan música de jefes del bosque.
