# Expansión de mundos, enemigos y jefes (r89, empezada 2027-01-01)
Propuesta y estado de la expansión. El estado de cada etapa está al final. «Diseño» = aún no existe en el juego.

## Auditoría selectiva: qué se reutiliza
| Necesidad | Ya existe | Decisión |
|---|---|---|
| Daño, muerte, botín, élites, estados, resistencias, inmunes | `golpear`, `Resistencia.<Estado>`, `Intangible` 1/2, `SufijoMuerte` | Sin cambios |
| Proyectiles | Cola + `Proyectiles.DB`: giro, crecimiento, ruptura en hijos, aviso inofensivo que se vuelve rayo, emisión de estelas | Solo entradas nuevas |
| Avisos en el suelo | `MarcaPedir` + `Marcas.DB`; proyectil inofensivo con `Ruptura` | Sin cambios |
| Seis enemigos de la Caverna | Hoja, IA, arte provisional, textos y Códice ya hechos (r80) | Revisarlos jugando y afinar; no rehacerlos |
| Enemigos nuevos (24) | `IA_Compuesto` solo sabe bajar, ondular, pararse y disparar. No alcanza para embestidas, curvas, apariciones, nodos ni copias | **Un comportamiento nuevo por datos: `IA_Guion`** (abajo). Se añade al lado; no cambia ninguno de los actuales |
| Ataques de jefe | 14 primitivas; `Guion` y `Vuelo` leen secuencias y rutas de `ConfigGame.Combate.Bosses` | Jefes nuevos = datos. Primitiva nueva solo si ninguna sirve |
| Criatura alargada | `Ciempies` + `cuerpoSeguir` | El Dragón de las Corrientes lo reutiliza |
| Pruebas | `TestCueva` (oculto, un enemigo por tramo), menú de prueba | Un nivel de prueba por mundo (las imágenes se cargan por nivel) y botones para invocar una criatura concreta |

**Sistemas centrales:** ninguno cambia. Lo nuevo se suma: una hoja de IA, un enlace más en `Combate_Enemigos`, datos y dos botones de prueba. Cooperativo: la IA corre solo en el anfitrión, como las demás; el invitado recibe los enemigos por su grupo.

**Riesgo principal:** cada objeto nuevo en `Grp_Enemigos` cuesta un poco en todos los niveles aunque no aparezca. Se mide en cada etapa (límite: 15 % sobre la base de 2,4 ms por fotograma en PC).

## `IA_Guion`: un enemigo es una lista de pasos
`ConfigGame.Combate.Enemigos.Guiones.<Objeto>` = {`Bucle`, `Ciclos`, `Pasos[]`}. Cada paso mueve, dispara y avisa a la vez. Solo se escriben los campos que se usan.

## Reglas comunes a todas las criaturas nuevas
- **Al recibir daño:** destello, aplastamiento y números ya existentes; los defensivos cambian `Resistencia` por estado y se ven abiertos o cerrados. Ningún golpe normal cancela un ataque.
- **Muerte:** animación `Dead` propia (se rompe en piezas de su material) y botín normal. Ninguna suelta balas al morir, para no castigar el combate cercano; única excepción anotada en su ficha.
- **Élite:** la regla común (más vida, tamaño y brillo). «Élite» en la ficha = lo que además se recomienda; se decide al publicar.
- **Avisos:** toda carga, rayo o zona avisa 0,5 s o más con animación `Aviso` y marca.
- **Oleadas:** `Categoria` siempre. `Amenaza` 2 o 3 a quien ocupa espacio, para que `Presupuesto` no junte a varios.
- **Vida y daño:** los del nivel de la Caverna (vida 130 a 340, daño 80 a 110) con los multiplicadores de cada tramo. El mundo sube por tramos, no por ficha.
- **Arte:** provisional, dibujado por script, con el mismo nombre de archivo que tendrá el definitivo. Cambiar el arte = cambiar el PNG.

## Caverna Prismática (existentes)
| Enemigo | Función | Movimiento | Ataque y secundarios | Aviso | Daño / estados | Élite | Oleadas y saturación |
|---|---|---|---|---|---|---|---|
| Escarabajo Alado Geódico | Muro: obliga a esperar su apertura | Vaivén corto | Abanico de 5 esquirlas, 2 por apertura | Élitros que se abren 0,6 s | 35 % cerrado, 100 % abierto | 3 abanicos | Defensivo; unas 2,5 balas/s |
| Mantis Prismática | Duelista que no deja quedarse quieto | Saltos diagonales | Tres cuchillas; embestida con carril marcado | Carril 0,7 s | Frágil | Un salto más | Ofensivo; máximo 2 a la vez |
| Sifón Lumínico | Tirador que corta un carril | De lado, recolocándose | Rayo fino fijado | Línea 0,55 s | Muy frágil | Más ciclos | Ofensivo; máximo 2 rayos |
| Polilla Geoda | Ocupa espacio | Deriva ondulada | Polvo que queda; abanico de 5 | Alas 0,65 s | Media | Más polvo | Básico; cuidado con dos juntas |
| Ciempiés Celeste | Emboscador largo | Entra ondulando por un lado | Espinas de segmentos alternos | Segmentos encendidos 0,55 s | Solo la cabeza muere; 8 segmentos | Más segmentos | Básico; máximo 1 |
| Cangrejo de Cuarzo | Ancla de la formación | Vaivén y cambio de altura | Pinzas alternas; anillo de 14 al abrir | Coraza que se abre 0,7 s | 30 % cerrado, 125 % abierto | Anillo doble | Defensivo; máximo 1 con otro radial |

### Cangrejo de Cuarzo Colosal (jefe 1, físico)
Pinzas enormes como piezas golpeables; romperlas agrieta la coraza. Se mueve siempre: carga, rebota y vuelve.
| Ataque | Cómo es | Base |
|---|---|---|
| Embate Tectónico | Carril marcado, caída con todo el cuerpo, onda de esquirlas, vuelve | `Embestida` |
| Pinza Demoledora | Una pinza se alza y barre un arco disparando cuarzo | `Brazos` |
| Aplastamiento Cruzado | Dos diagonales marcadas que se cierran en aspa | `Vuelo` |
| Cañón de Cuarzo | Bloques grandes que se rompen en fragmentos | `Disparo` |
| Lluvia de Fragmentos | Caída con huecos que se desplazan | `Lluvia` o `Guion` |
| Coraza Resonante | Se cierra (recibe menos) y suelta anillos con hueco; al abrir queda débil | `Circulos` + resistencia |

Fases: **Guardián de la Caverna** (100-66 %: embate, pinza, cañón) > **Coraza Fracturada** (66-33 %: lluvia, aplastamiento, recibe más) > **Furia Geódica** (encadena embates, menos pausas).

### Coloso Geódico (jefe 2, energía)
Escarabajo que flota lejos y llena el espacio de luz. El núcleo solo recibe todo el daño con el caparazón abierto: ataca para poder ser dañado.
| Ataque | Cómo es | Base |
|---|---|---|
| Rayo Prismático | Línea fija de aviso y rayo ancho | `Guion` |
| Lanzas Geódicas | Filas verticales marcadas que dejan pasillo | `Guion` (Fila y Hueco) |
| Refracción Cristalina | Cristal que llega a media pantalla y se divide en abanico | `Disparo` + `Ruptura` |
| Erupción Geódica | Zonas marcadas bajo el jugador | `Marcas` |
| Órbita de Cristales | Cristales que giran a su alrededor y salen | `Orbita` |
| Cañón del Núcleo | Ráfaga sostenida desde el núcleo abierto; ventana de daño | `Circulos` |

Fases: **Guardián Geódico** > **Núcleo Despertado** (caparazón abierto más tiempo) > **Sobrecarga Prismática** (dos rayos cruzados, órbita doble).

### Campaña publicada: Cueva Cristalina (r94, 2027-01-02)
| % (distancia) | Tramos | Enemigos | Papel |
|---|---|---|---|
| 0–15 (0–218) | 1–2 | Escarabajo, Polilla | Introducción |
| 15–30 (218–435) | 3–4 | + Mantis | Agresor lateral |
| 30–45 (435–653) | 5–6 | + Sifón, primeros élites, jefe Cangrejo en 650 | Hostigador |
| 45–55 (653–798) | 7 | Escarabajo, Polilla | Respiro |
| 55–72 (798–1044) | 8–9 | + Ciempiés y después Cangrejo | Presión móvil |
| 72–82 (1044–1189) | 10 | Todos, con límites | Pico y élites |
| 82–90 (1189–1305) | 11 | Pocos | Bajada de presión |
| 90–100 (1305–1450) | 12 | Mezcla media, jefe Coloso en 1450 | Final |

Los valores exactos están en los datos del nivel. «Vespera, Matriarca Prismática» no existe en el proyecto; Tenshi decidió el 2027-01-02 dejar Cangrejo y luego Coloso.

## Mundo Elemental
Rehecho en r93 (2027-01-02). Nivel de prueba `TestElemental`, oculto.

**Ayudas de fuego** (Espíritus, no atacan): la Salamandra Ígnea entra en diagonal o por los lados, nada en S, da una vuelta amplia y quita la mitad del daño durante 9 s. La Medusa Magmática sube a pulsos desde abajo, flota a tu lado, cura un 15 % y regenera 7 s; solo sale si falta vida.

Cada criatura tiene un oficio que deja huella en el campo:
| Enemigo | Oficio | Qué hace | Cómo se le gana |
|---|---|---|---|
| Medusa Abisal | Pescadora | Busca quedar encima; cuelga hilos mientras se hunde y suelta burbujas encadenadas | Pasar cuando recoge los hilos; dañarla mientras incuba |
| Gólem de Basalto | Constructor | Cae a plomo y deja columnas que paran balas enemigas; luego las empuja | Usarlas de refugio y romper la que empuja: queda abierto |
| Mantarraya Tormentosa | Tejedora | Cada pasada más baja; los rayos caen en el orden en que voló y la cola azota en el giro | El interior de la curva es seguro |
| Escarabajo Glacial | Pelotero | Hace crecer una bola y la patea; rebota y se encoge | Romper la bola: cae de espaldas |
| Ave del Vendaval | Cazadora | Marca la columna donde más estuviste y cae en picado | Moverse antes del aviso; al subir va abierta |
| Tortuga de Mareas | Metrónomo | La marea se retira por unos carriles y vuelve por los mismos | Los carriles vacíos son seguros; asoma al retirarla |

**Maniobras** (dos enemigos que se buscan, máximo una a la vez, con aviso común de 0,9 s):
| Maniobra | Qué pasa | Cómo se corta | Desde el tramo |
|---|---|---|---|
| Carga aérea (Ave y Gólem) | Lo levanta, lo lleva hasta ti y lo suelta; nacen dos columnas | Dañar al Ave: lo suelta antes | 3 |
| Criadero de la marea (Medusa y Tortuga) | Las burbujas giran alrededor de la Tortuga y bajan con la ola | Romper tres burbujas | 5 |
| Cerca viva (Mantarraya y Gólem) | Une dos columnas con una valla de rayo que baja | Romper una columna | 6 |

El Escarabajo trabaja solo. Datos y receta: Arquitectura «Maniobras (r93)». Jefes: `ReworkJefes.md`, punto 7.

## Mundo Psíquico
Violeta, geometría imposible, formas que no parecen animales. Nunca toca los controles.
| Enemigo | Función | Silueta | Movimiento | Ataque principal | Secundario | Aviso | Daño | Élite | Oleadas y saturación |
|---|---|---|---|---|---|---|---|---|---|
| Vigía Mental | Tirador que carga | Ojo con párpados de metal | Flota en la parte alta siguiendo despacio | Tres disparos dirigidos seguidos | Embestida corta al acabar | Pupila que se cierra; carril | Media | Cuatro disparos | Ofensivo; 1,5 balas/s |
| Medusa Psiónica | Pulso de área | Campana translúcida con cerebro | A impulsos en diagonal | Onda expansiva que crece y se apaga | 6 esferas en círculo | Contrae la campana 0,7 s | Media | Onda doble | Ofensivo, Amenaza 2 |
| Marioneta Astral | Rompe la lectura | Muñeca articulada con hilos hacia arriba | Tirones irregulares con pausas | Agujas que salen de lado y luego apuntan | Tirón final en diagonal | Hilos tensos 0,5 s | Frágil | Una tanda más | Ofensivo; 4 agujas por tanda |
| Polilla Onírica | Engaño | Alas con ojos, cuerpo de humo | Baja ondulando | Tres copias falsas: solo la verdadera dispara y proyecta brillo | Abanico de 3 | Se iluminan todas, pero la real tiene halo | Las copias mueren de un toque y no dan botín | Cuatro copias | Básico; cuenta por 4 |
| Núcleo Sináptico | Coordinación | Esfera con 4 nodos unidos por arcos | Quieto arriba, los nodos giran | Los nodos disparan a la vez hacia el centro del jugador | Sin nodos queda indefenso | Nodos encendidos 0,7 s | Inmune no: recibe 50 % mientras queden nodos | Seis nodos | Defensivo, Amenaza 3; máximo 1 |
| Espectro Abisal | Emboscada anunciada | Manto sin cuerpo con máscara | Se desvanece y aparece en otro punto | Abanico al aparecer | Zarpazo: embestida corta | El lugar de aparición se marca 0,8 s antes | No se puede tocar mientras no está | Aparece una vez más | Ofensivo; nunca aparece a menos de 260 px |

- **Ambiente:** distorsión (ondulación leve del fondo, no del juego), ecos (siluetas que cruzan detrás), pulsos (brillo periódico del fondo) y anclas mentales (nodos de piedra que emiten un pulso marcado).
- **Oráculo de las Mil Mentes:** rostro rodeado de máscaras. Copias falsas que hacen el mismo gesto sin dañar; el patrón cambia según la máscara visible.
- **Arquitecto del Vacío:** poliedro con manos. Portales en los bordes por los que entran sus disparos, cuadrículas con huecos y combinación de dos patrones en la última fase.

## Cielo I, Archipiélago Celeste
Claro, blanco, turquesa y dorado. Lectura limpia: balas más oscuras que el fondo.
| Enemigo | Función | Silueta | Movimiento | Ataque principal | Secundario | Aviso | Daño | Élite | Oleadas y saturación |
|---|---|---|---|---|---|---|---|---|---|
| Planeador Celeste | Relleno ágil en formación | Ala delta de plumas | Diagonal larga planeando | Dos plumas que caen balanceándose | Ninguno | Inclinación 0,5 s | Frágil | Tres plumas | Básico; grupos de 3 |
| Avispa de las Nubes | Acoso | Cuerpo rayado y aguijón grande | Zigzag seco con paradas | Embestida, gira y embiste otra vez | Aguijón recto | Carril 0,5 s | Muy frágil | Tres embestidas | Ofensivo; máximo 2 |
| Tortuga Aerostática | Muro con ventanas | Tortuga con globo y cañones en el caparazón | Flota muy lenta | Cuatro disparos en cruz que giran | Se esconde y queda cerrada | Tapas que se abren 0,7 s | 30 % cerrada | Ocho direcciones | Defensivo; 3 balas/s |
| Gaviota Tempestuosa | Empuja a moverse | Alas en M, pico | Arcos amplios | Abanico de ráfagas que se ensancha | Planeo bajo | Aleteo 0,6 s | Media | Abanico de 7 | Básico; 5 balas por abanico |
| Nube Viviente | Desaparece y vuelve | Cúmulo con ojos | Deriva; se dispersa y se reconstruye en otro lado | Descarga vertical marcada | Al dispersarse, 6 jirones lentos | Se oscurece 0,8 s | Intocable dispersa (1,2 s) | Dos descargas | Defensivo, Amenaza 2 |
| Autómata de las Alturas | Ritmo ordenado | Torso con hélices y cañones gemelos | Recto, se detiene, se recoloca por casillas | Salvas paralelas: izquierda, derecha, ambas | Ninguno | Luces en orden 0,5 s | 70 % por blindaje | Salva de 4 | Ofensivo; 4 balas/s |

- **Ambiente:** corrientes de viento (vetas), nubes lejanas y tormenta pequeña (un rayo marcado cada cierto tiempo).
- **Grifo de las Alturas:** `Vuelo` con picados marcados, abanico de plumas al frenar y remolinos de viento que dejan pasillo.
- **Leviatán de las Nubes:** cuerpo largo que entra y sale por los lados; asoma partes distintas. Oleadas con huecos, rayos marcados y aliento ancho.

## Cielo II, Frontera Celestial
Oscuro, auroras verdes y violetas, oro estelar. El mundo más exigente: patrones sincronizados, no más balas.
| Enemigo | Función | Silueta | Movimiento | Ataque principal | Secundario | Aviso | Daño | Élite | Oleadas y saturación |
|---|---|---|---|---|---|---|---|---|---|
| Rayo Errante | Trazo que persigue | Rayo vivo con núcleo | Línea quebrada en 4 tramos | Descarga en cada esquina | Estela breve | Punto siguiente marcado 0,45 s | Muy frágil | Un tramo más | Ofensivo; máximo 2 |
| Mantarraya del Éter | Ondas | Alas de velo con constelación | Círculos lentos | Arco de energía que crece al avanzar | Arco doble alterno | Borde de las alas 0,7 s | Media | Tres arcos | Ofensivo, Amenaza 2 |
| Cuervo Astral | Ataque desde los lados | Cuervo de tinta con estrellas | Entra por un lado, por arriba o por el otro | Pasada marcada desde cada ángulo | Tres plumas al salir | Marca de entrada 0,55 s | Frágil | Una pasada más | Ofensivo; máximo 2 |
| Núcleo de Tormenta | Divide la pantalla | Nube esférica con anillos | Casi quieto, gira | Rayos cargados en 4 direcciones a la vez | Rota 45° y repite | Líneas finas 0,9 s | Media | Seis direcciones | Defensivo, Amenaza 3; máximo 1 |
| Dragón de las Corrientes | Ocupa recorrido | Cabeza y cuerpo largo | Serpentea entrando por un lado | Cada tramo del cuerpo dispara en turno | La cabeza escupe un abanico | Segmentos encendidos 0,55 s | Solo la cabeza | Más cuerpo | Básico, Amenaza 3; máximo 1 |
| Serafín Fragmentado | Patrón conjunto | Seis alas de cristal sin cuerpo | Se recompone en tres puntos | Seis cristales que salen y vuelven a apuntar juntos | Anillo lento con hueco | Cristales alineados 0,8 s | Media | Ocho cristales | Ofensivo, Amenaza 3; máximo 1 |

- **Ambiente:** tormenta celestial (relámpago de fondo y un rayo marcado), auroras (bandas lentas) y anomalías gravitacionales (balas ambientales en órbita; no atraen al jugador).
- **Dragón del Firmamento:** serpiente enorme; cruza la pantalla en rutas marcadas, suelta rayos desde el cuerpo y termina cada vuelta con una parada.
- **Astrarca, Soberano Celestial:** final. Anillos de estrellas con huecos que giran en sentidos opuestos, descarga central anunciada y última fase que encadena lo aprendido en los otros cuatro mundos.

## Críticas a la propuesta
1. **Cuatro mundos con 6+2 son más contenido que todo el juego actual.** Se dejan jugables en niveles de prueba; no conviene publicar ninguno antes de tener arte final del anterior.
2. **Dos jefes por mundo piden un nivel largo o dos niveles.** Recomendado: un nivel por mundo con el primer jefe a mitad y el segundo al final, como el Bosque nocturno.
3. **Hay parejas que se pisan:** dos mantarrayas, dos medusas, tres aves. Se separan por forma de atacar (línea, arco que crece; anillo, onda; abanico, plumas, pasada), no por color.
4. **El viento no empuja al jugador.** Contradiría la regla de no quitar precisión; es ambiente y ataque.

## Estado

### Etapas A y B (r89, 2027-01-01)
- A: auditoría y fichas de este documento.
- B: seis enemigos de la Caverna jugados uno a uno en el juego exportado (navegador de PC, no teléfono). Ajustes: el polvo de la Polilla cae hacia el jugador en vez de quedarse arriba; la línea de aviso del Sifón se ve más; `Amenaza` en Polilla, Sifón, Ciempiés y Cangrejo para que `Presupuesto` no junte a varios.
- Menú de prueba (pausa): «Criatura: …» elige una criatura o jefe del nivel, «Élite» la hace élite. Grupo «3) Probar una criatura concreta» de `Sistema_DebugJuego`.
- Siguen sin publicar: solo salen en el nivel de prueba `Cueva`.

### Etapa C: Cangrejo de Cuarzo Colosal (r89, 2027-01-01)
- Seis ataques con primitivas existentes: Embate (`Embestida`), Pinza (`Brazos`), Aplastamiento (`Vuelo`, desde fase 2), Cañón (`Disparo`), Lluvia (`Guion`, desde fase 2), Coraza (`Circulos`, recibe 35 % mientras dura). Pinzas = dos piezas golpeables (3800 de vida, 900 de daño al jefe al romperse).
- Fases: recibe 85 % / 100 % / 110 % del daño. El embate se encadena dos veces en fase 3.
- Cambios de eventos (`Bosses_Ataques` y `Combate_Bosses`), generales para cualquier jefe: `Coraza` por fase y ataque, `Deriva` (sigue moviéndose al disparar), `SinEstela`, y `Embestida` que golpea con el cuerpo en jefes voladores.
### Etapa D: Coloso Geódico (r89, 2027-01-01)
- Seis ataques: Rayo Prismático, Lanzas (carriles horizontales alternos), Refracción (prismas que se parten hacia el jugador) y Cañón del Núcleo (barridos) con `Guion`; Erupción con `Marcas`; Órbita con `Orbita`. Ningún evento nuevo.
- Caparazón: cerrado recibe 50/65/80 % según la fase; al atacar se abre y recibe hasta el 160-176 %. Cada cambio de fase abre el caparazón y suelta un ataque propio.
- Los dos jefes salen en los niveles ocultos `TestCueva` (1000 y 1100) y `Cueva`. Vida provisional: 9000/11000 y 14000/19000; decidir al publicar.
- Arte provisional: `Herramientas/arte/generar_caverna_jefes.py`.
### Etapa E: Mundo Elemental (r89, 2027-01-01)
- **Sustituida en r91 y r93** (ver «Mundo Elemental»). Lo que sigue es el registro de r89.
- Nivel de prueba `TestElemental` (oculto): un enemigo por tramo, tramo de élites y los dos jefes a 1000 y 1100. Erupciones y corrientes con `Peligros`; la luz cambia por tramo (convergencia).
- Seis enemigos por guion (`IA_Guion`), sin eventos propios. Vida 95-300 y daño 90-110, dentro de lo que usa la Caverna (130-340 y 80-110), salvo el Ave, más frágil a propósito.
- Titán de los Elementos: cuatro afinidades (`Guion`) que se encadenan en las fases 2 y 3, pisotón (`Marcas`) y convergencia (`Circulos`, desde fase 2). El color del núcleo es la postura del ataque.
- Arconte Primordial: vuelo constante, lanza + anillo, viento + fuego, picados (`Vuelo`), anillos (`Orbita`), descarga (`Abanico`) y juicio (erupciones + muros + anillo, desde fase 2).
- Arte provisional: `Herramientas/arte/arte_mundos.py` y `generar_mundo_elemental.py`.
- Diferencia con la ficha: la media luna del Ave acelera en vez de girar, y la Salamandra no escupe al girar.
### Etapa F: Mundo Psíquico (r89, 2027-01-01)
- Nivel de prueba `TestPsiquico` (oculto), con el mismo reparto que el Elemental. Peligros: anclas mentales que caen y sueltan una onda, y portales.
- Seis enemigos por guion. `Polilla_Ilusion` y `Nodo_Sinaptico` son hijos (`Crear`): no salen en oleadas ni en el Códice, no dan botín y desaparecen con su creador. Vida 130-300 y daño 80-100.
- Los controles del jugador no se tocan en ningún ataque. Las agujas de la Marioneta «cambian de dirección» rompiéndose en otra ya apuntada, así se ve venir el giro.
- Oráculo de las Mil Mentes: la máscara puesta es la postura del ataque. En `MascaraEngano` salen cuatro máscaras y solo ataca la de ojos verdes.
- Arquitecto del Vacío: portales laterales, tablero de casillas alternas (siempre queda media pantalla libre), rayos, marco y colapso.
- Carga de imágenes: `Sistema_Transiciones` sigue también los objetos que un guion crea (`Crear`).
- Diferencias con la ficha: las anclas caen en vez de estar fijas; los ecos y la distorsión del fondo son solo dibujo.
- Corrección a las etapas C, D y E: `Giro` en `Proyectiles.DB` es persecución, no rotación del dibujo. Siete proyectiles nuevos perseguían de más (`CuarzoBloque`, `PrismaFlotante`, `PrismaOrbital`, `CopoHielo`, `FragmentoBasalto`, `RocaBasalto`, `RocaBasaltoElite`). Ya van rectos.
### Etapa G: Cielo I y Cielo II (r89, 2027-01-01)
- Niveles de prueba `TestCielo1` y `TestCielo2` (ocultos), con el mismo reparto que los anteriores. Peligros: ráfagas y rayo marcado en Cielo I; anomalías, auroras y rayo celeste en Cielo II.
- Doce enemigos por guion. Vida 100-330. `Dragon_Segmento` es hijo (`Crear`) y sigue al eslabón anterior con `Mov: "Cadena"`; el cuerpo dispara por turnos (`Turno`). Cinco segmentos, seis en élite, para contener el coste.
- Grifo de las Alturas y Leviatán de las Nubes; Dragón del Firmamento y Astrarca. Seis ataques cada uno, uno de ellos desde la fase 2.
- Arte provisional: `Herramientas/arte/generar_cielos.py`.
- Visibilidad: en Cielo I las balas llevan borde cálido porque el fondo es azul claro; en Cielo II la luz ambiente es más alta que en el bosque de noche para que no se apaguen.
- Diferencias con la ficha: los segmentos del Dragón de las Corrientes se pueden destruir; las plumas del Planeador caen rectas y aceleran; la Avispa embiste dos veces.
