import random

MAPA = [
    "###################",
    "#........#........#",
    "#.##.###.#.###.##.#",
    "#.................#",
    "#.##.#.#####.#.##.#",
    "#....#...#...#....#",
    "#.##.#.#####.#.##.#",
    "#.................#",
    "#.###.##...##.###.#",
    "#.................#",
    "#.##.#.#####.#.##.#",
    "#....#...#...#....#",
    "#.##.#.#####.#.##.#",
    "#.................#",
    "#.##.###.#.###.##.#",
    "#........#........#",
    "###################",
]


DIRECCIONES = {"W": (0, -1), "S": (0, 1), "A": (-1, 0), "D": (1, 0)}

INICIO_J1 = [1, 3]
INICIO_J2 = [17, 13]
INICIO_FANTASMAS = [[9, 8], [9, 3]]
VIDAS_INICIALES = 3


def crear_estado(num_jugadores):
    """Crea el estado inicial. num_jugadores es 1 o 2.
    El estado es un diccionario con tablero, jugadores, fantasmas y turno."""
    tablero = [list(fila) for fila in MAPA]

    inicios = [INICIO_J1]
    if num_jugadores == 2:
        inicios.append(INICIO_J2)

    jugadores = []
    for inicio in inicios:
        jugadores.append(
            {
                "pos": inicio[:],
                "inicio": inicio[:],
                "puntos": 0,
                "vidas": VIDAS_INICIALES,
            }
        )

        tablero[inicio[1]][inicio[0]] = " "

    fantasmas = [pos[:] for pos in INICIO_FANTASMAS]
    return {
        "tablero": tablero,
        "jugadores": jugadores,
        "fantasmas": fantasmas,
        "turno": 0,
    }


def tablero_a_texto(estado):
    """Devuelve el tablero como texto, con los jugadores (1, 2) y los fantasmas (F)."""
    copia = [fila[:] for fila in estado["tablero"]]
    for fantasma in estado["fantasmas"]:
        copia[fantasma[1]][fantasma[0]] = "F"
    for numero, jugador in enumerate(estado["jugadores"]):
        copia[jugador["pos"][1]][jugador["pos"][0]] = str(numero + 1)
    lineas = ["".join(fila) for fila in copia]
    return "\n".join(lineas)


def validar_formato(jugada):
    """True si la jugada es W, A, S o D (da igual mayúscula o minúscula)."""
    return jugada.strip().upper() in DIRECCIONES


def calcular_destino(pos, jugada):
    """Devuelve la casilla [x, y] a la que se llegaría con esa jugada."""
    cambio = DIRECCIONES[jugada.strip().upper()]
    return [pos[0] + cambio[0], pos[1] + cambio[1]]


def es_pared(estado, pos):
    """True si en la casilla [x, y] hay una pared."""
    return estado["tablero"][pos[1]][pos[0]] == "#"


def validar_jugada(estado, jugada):
    """Devuelve (True, "") si la jugada es válida, o (False, motivo) si no lo es."""
    if not validar_formato(jugada):
        return False, "Jugada inválida por formato: usa solo W, A, S o D."
    jugador = estado["jugadores"][estado["turno"]]
    destino = calcular_destino(jugador["pos"], jugada)
    if es_pared(estado, destino):
        return False, "Jugada inválida por las reglas: hay una pared."
    return True, ""


def revisar_choques(estado):
    """Si un jugador está sobre un fantasma, pierde una vida y vuelve a su inicio.
    Devuelve cuántos choques hubo."""
    choques = 0
    for jugador in estado["jugadores"]:
        for fantasma in estado["fantasmas"]:
            if jugador["pos"] == fantasma:
                jugador["vidas"] -= 1
                jugador["pos"] = jugador["inicio"][:]
                choques += 1
    return choques


def mover_jugador(estado, jugada):
    """Mueve al jugador del turno (la jugada ya debe estar validada).
    Suma 1 punto si hay un punto en la casilla. Devuelve los choques."""
    jugador = estado["jugadores"][estado["turno"]]
    jugador["pos"] = calcular_destino(jugador["pos"], jugada)
    x = jugador["pos"][0]
    y = jugador["pos"][1]
    if estado["tablero"][y][x] == ".":
        estado["tablero"][y][x] = " "
        jugador["puntos"] += 1
    return revisar_choques(estado)


def mover_fantasmas(estado):
    """Mueve cada fantasma a una casilla vecina al azar que no sea pared.
    Devuelve los choques."""
    for fantasma in estado["fantasmas"]:
        opciones = []
        for cambio in DIRECCIONES.values():
            destino = [fantasma[0] + cambio[0], fantasma[1] + cambio[1]]
            if not es_pared(estado, destino):
                opciones.append(destino)
        if len(opciones) > 0:
            elegido = random.choice(opciones)
            fantasma[0] = elegido[0]
            fantasma[1] = elegido[1]
    return revisar_choques(estado)


def cambiar_turno(estado):
    """Pasa el turno al siguiente jugador (con un solo jugador siempre es el 0)."""
    estado["turno"] = (estado["turno"] + 1) % len(estado["jugadores"])


def contar_puntos_restantes(estado):
    """Cuenta cuántos puntos quedan en el tablero."""
    total = 0
    for fila in estado["tablero"]:
        total += fila.count(".")
    return total


def hay_fin(estado):
    """True si ya no quedan puntos o algún jugador se quedó sin vidas."""
    if contar_puntos_restantes(estado) == 0:
        return True
    for jugador in estado["jugadores"]:
        if jugador["vidas"] <= 0:
            return True
    return False


def determinar_ganador(estado):
    """Con dos jugadores: devuelve 1 o 2 según quién tenga más puntos, o 0 si hay empate.
    Con un jugador: devuelve 1 si terminó con vidas, o 0 si perdió todas."""
    jugadores = estado["jugadores"]
    if len(jugadores) == 1:
        if jugadores[0]["vidas"] > 0:
            return 1
        return 0
    if jugadores[0]["vidas"] <= 0 and jugadores[1]["vidas"] > 0:
        return 2
    if jugadores[1]["vidas"] <= 0 and jugadores[0]["vidas"] > 0:
        return 1
    puntos1 = jugadores[0]["puntos"]
    puntos2 = jugadores[1]["puntos"]
    if puntos1 > puntos2:
        return 1
    if puntos2 > puntos1:
        return 2
    return 0
