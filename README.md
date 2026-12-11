# Pac-UIDE

Proyecto integrador de primer nivel · Lógica de Programación · UIDE · Paralelo C

Pac-Man por turnos para uno o dos jugadores, que se juega en la terminal, con modo local y, más adelante, modo multijugador cliente-servidor en red LAN.

## Integrantes

- Martín Montaño
- Edgar Pilco

## Cómo ejecutarlo

Requiere Python 3. Desde la carpeta del repositorio:

```
python juego.py
```

Se juega por turnos con W (arriba), A (izquierda), S (abajo) y D (derecha) y Enter. Con Q se abandona la partida.

## Estructura del repositorio

| Archivo | Qué hace | Estado |
|---|---|---|
| `juego.py` | Menú que se repite hasta «Salir» y partida completa por turnos (DF1) | Terminado |
| `game_logic.py` | Lógica del juego en funciones: validación de la jugada (DF2) y fin de la partida (DF3) | Terminado |
| `server.py` | Servidor del modo multijugador, Jugador 1 | Terminado |
| `client.py` | Cliente del modo multijugador, Jugador 2 | Terminado |
| `diseno/` | Diagramas `.rap` de la Fase 2 | Subido |

## Funciones

| Función | Archivo | Recibe | Devuelve | Diagrama de la Fase 2 |
|---|---|---|---|---|
| `crear_estado` | `game_logic.py` | `num_jugadores` (1 o 2) | el diccionario `estado` | DF1 |
| `tablero_a_texto` | `game_logic.py` | `estado` | un texto con el tablero | DF1 |
| `validar_formato` | `game_logic.py` | `jugada` | `True` si es W, A, S o D | DF2 |
| `calcular_destino` | `game_logic.py` | `pos`, `jugada` | la casilla `[x, y]` a la que se llegaría | DF2 |
| `es_pared` | `game_logic.py` | `estado`, `pos` | `True` si hay una pared | DF2 |
| `validar_jugada` | `game_logic.py` | `estado`, `jugada` | `(True, "")` o `(False, motivo)` | DF2 |
| `mover_jugador` | `game_logic.py` | `estado`, `jugada` | la cantidad de choques | DF2 |
| `mover_fantasmas` | `game_logic.py` | `estado` | la cantidad de choques | DF1 |
| `revisar_choques` | `game_logic.py` | `estado` | la cantidad de choques | DF3 |
| `cambiar_turno` | `game_logic.py` | `estado` | nada (cambia el turno) | DF1 |
| `contar_puntos_restantes` | `game_logic.py` | `estado` | los puntos que quedan | DF3 |
| `hay_fin` | `game_logic.py` | `estado` | `True` si terminó la partida | DF3 |
| `determinar_ganador` | `game_logic.py` | `estado` | 1, 2 o 0 (empate) | DF3 |
| `mostrar_estado` | `juego.py` | `estado` | nada (imprime el tablero y el marcador) | DF1 |
| `pedir_jugada` | `juego.py` | `estado` | la jugada válida, o `None` si escribe Q | DF2 |
| `jugar_partida` | `juego.py` | `num_jugadores` | nada (juega la partida) | DF1 |

## Del diseño al código

| Diagrama de la Fase 2 | Archivo y líneas | Qué cambió al traducirlo |
|---|---|---|
| DF1 Partida completa | `juego.py`, líneas 3-7 (menú), 41-74 (partida) y 76-85 (bucle del menú) | El Loop del menú pasó a un `while` que se repite hasta elegir 3 (Salir). El menú pasó de 2 a 3 opciones (Un Jugador, Multijugador y Salir) y se agregó la partida completa por turnos. |
| DF2 Validación de la jugada | `game_logic.py`, líneas 74-98, y `juego.py`, líneas 25-38 | El Loop de validación pasó a un `while` que repite la jugada hasta que sea válida. Las direcciones pasaron de números (1 a 4) a las letras W, A, S y D, y se agregó la validación de las paredes. La lógica quedó en funciones sin `input` ni `print`. |
| DF3 Fin de la partida | `game_logic.py`, líneas 148-184 | Las Selections que comparan los puntos pasaron a `if`. `hay_fin` decide cuándo termina la partida y `determinar_ganador` devuelve 1, 2 o 0. Si un jugador se queda sin vidas y el otro no, gana el que sigue con vidas. |

## Cambios desde la Fase 3

| Antes (Fase 3) | Ahora (Fase 4) |
|---|---|
| `game_logic.py` era un script con `input` y `print` | Son funciones sin `input` ni `print`, que `juego.py` importa |
| `juego.py` solo tenía el menú y «Jugar» mostraba un mensaje | `juego.py` tiene el menú y la partida completa por turnos |
| La posición y los puntos estaban en variables sueltas | El estado está en un diccionario con tablero, jugadores, fantasmas y turno |
| Las jugadas eran ARRIBA, ABAJO, IZQUIERDA y DERECHA, y ESC salía | Las jugadas son W, A, S y D, y Q abandona la partida |
| Solo el borde del tablero era pared | Hay un laberinto de 19×17 con paredes |
| No había puntos ni fantasmas, y los puntos se escribían a mano | Hay puntos, fantasmas que se mueven al azar, 3 vidas y choques |
| Se comparaban los puntos escritos para decidir el ganador | Si un jugador se queda sin vidas gana el otro; si no, gana quien tenga más puntos, o hay empate |

## Video explicativo

- Fase 3: https://youtu.be/p0p1jJHevd0
- Fase 4: https://youtu.be/KKgWTPP5omY
- Fase 5: https://youtube.com/shorts/NMMhYQ-Gumk
## Licencia

Este proyecto se distribuye bajo la licencia MIT. El texto completo está en el archivo `LICENSE`.

## Declaración de autoría

Declaramos que el código de este repositorio fue escrito por los integrantes del equipo, con ayuda de herramientas de IA detalladas en la sección «Uso de IA». Los demás recursos están citados en la sección «Créditos».

## Créditos

| Recurso (código, librería, imagen…) | Autor o fuente | Dónde se usa | Licencia |
|---|---|---|---|
| Python | Python Software Foundation | Desarrollo del videojuego | PSF License |
| `random` (biblioteca estándar de Python) | Python Software Foundation | Mover los fantasmas al azar en `game_logic.py` | PSF License |

### Uso de IA

| Herramienta | Para qué la usamos | Qué revisamos o cambiamos nosotros |
|---|---|---|
| Claude | Ayuda para entender los diagramas, explicar el código paso a paso, borradores de funciones y revisión de errores | Probamos el juego, corregimos errores, adaptamos los archivos y explicamos el código |
