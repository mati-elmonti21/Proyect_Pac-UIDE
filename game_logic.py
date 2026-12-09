# game_logic.py · Pac-UIDE · Fase 4
# ------------------------------------------------------------
# Aquí está TODA la lógica del juego: el mapa, los movimientos,
# los puntos, los fantasmas, las vidas y el ganador.
#
# Reglas de este archivo:
#   - No usa input() ni print().
#   - No usa pygame (aquí no se dibuja nada).
# Por eso lo pueden usar juego.py (modo local), server.py y client.py.
# ------------------------------------------------------------
import json
import random

# ---------- Datos fijos del juego ----------
# '#' = pared y '.' = punto.
# (Las pastillas grandes y la casa de los fantasmas se agregan en crear_estado)
MAPA = [
    "###################",
    "#........#........#",
    "#.##.###.#.###.##.#",
    "#.................#",
    "#.##.#.#####.#.##.#",
    "#....#.......#....#",
    "#.##...#.#.#...##.#",
    "#.................#",
    "#.#.###.....###.#.#",
    "#.....#######.....#",
    "#.##...#####...##.#",
    "#....#.......#....#",
    "#.##.#.#####.#.##.#",
    "#.................#",
    "#.##.###.#.###.##.#",
    "#........#........#",
    "###################",
]

# Cada letra de la jugada cambia la posición [x, y] así:
# W = arriba (y baja 1), S = abajo (y sube 1), A = izquierda, D = derecha
DIRECCIONES = {"W": [0, -1], "S": [0, 1], "A": [-1, 0], "D": [1, 0]}

INICIO_JUGADORES = [[1, 3], [17, 13]]                      # [x, y] del Jugador 1 y del 2
INICIO_FANTASMAS = [[7, 8], [8, 8], [10, 8], [11, 8]]      # dentro de la casa en U
CASA_FANTASMAS = [9, 8]                                    # aquí reaparece un fantasma comido
PASTILLAS_GRANDES = [[1, 1], [17, 1], [1, 15], [17, 15]]   # las esquinas

# Tiempos (en milisegundos) y puntos
PASO_JUGADOR = 130        # cada cuánto se mueve un Pac-Man
PASO_FANTASMA = 350       # cada cuánto se mueve un fantasma
DURACION_PODER = 8000     # cuánto dura el poder de la pastilla grande
TIEMPO_REVIVIR = 3000     # cuánto tarda en reaparecer un fantasma comido
PROB_PERSEGUIR = 0.65     # 65 %: la probabilidad de que un fantasma persiga al jugador
VIDAS_INICIALES = 3
PUNTOS_PUNTO = 10
PUNTOS_PASTILLA = 50
PUNTOS_FANTASMA = 200


# ============================================================
# CREAR EL ESTADO DEL JUEGO
# ============================================================
def crear_estado(num_jugadores):
    # El tablero es una lista de listas de letras (así se puede modificar)
    tablero = []
    for fila in MAPA:
        tablero.append(list(fila))

    for x in range(7, 12):                      # la casa de los fantasmas no lleva puntos
        tablero[8][x] = " "
    for pos in PASTILLAS_GRANDES:               # 'o' = pastilla grande
        tablero[pos[1]][pos[0]] = "o"

    jugadores = []
    for i in range(num_jugadores):
        inicio = INICIO_JUGADORES[i]
        jugadores.append({
            "pos": [inicio[0], inicio[1]],      # dónde está ahora
            "inicio": [inicio[0], inicio[1]],   # dónde empieza (otra lista distinta)
            "dir": [0, 0],                      # hacia dónde se mueve (quieto al empezar)
            "mira": [1, 0],                     # hacia dónde mira la boca
            "vidas": VIDAS_INICIALES,
            "puntos": 0,
            "moviendo": False,
        })
        tablero[inicio[1]][inicio[0]] = " "     # donde empieza no hay punto

    fantasmas = []
    for i in range(len(INICIO_FANTASMAS)):
        inicio = INICIO_FANTASMAS[i]
        fantasmas.append({
            "pos": [inicio[0], inicio[1]],
            "dir": [0, 1],
            "inactivo": 0,                      # milisegundos que le faltan para reaparecer
            "color": i,                         # 0 rojo, 1 rosa, 2 celeste, 3 naranja
        })

    estado = {
        "tablero": tablero,
        "jugadores": jugadores,
        "fantasmas": fantasmas,
        "poder": 0,                             # milisegundos que le quedan al poder
        "t_jugadores": 0,                       # reloj interno para mover a los Pac-Man
        "t_fantasmas": 0,                       # reloj interno para mover a los fantasmas
    }
    return estado


# ============================================================
# VALIDAR LA JUGADA (DF2): formato y reglas
# ============================================================
def validar_formato(letra):
    # Formato: la jugada debe ser W, A, S o D (mayúscula o minúscula, con o sin espacios)
    return letra.strip().upper() in DIRECCIONES


def es_pared(estado, x, y):
    # Reglas: fuera del mapa o '#' cuenta como pared
    tablero = estado["tablero"]
    if y < 0 or y >= len(tablero) or x < 0 or x >= len(tablero[0]):
        return True
    return tablero[y][x] == "#"


def cambiar_direccion(estado, numero, letra):
    # numero es 1 para el Jugador 1 y 2 para el Jugador 2.
    # Devuelve True si la jugada era válida y False si no.
    if not validar_formato(letra):
        return False
    if numero < 1 or numero > len(estado["jugadores"]):
        return False
    cambio = DIRECCIONES[letra.strip().upper()]
    estado["jugadores"][numero - 1]["dir"] = [cambio[0], cambio[1]]
    return True


# ============================================================
# MOVER Y COMER
# ============================================================
def comer(estado, jugador):
    x = jugador["pos"][0]
    y = jugador["pos"][1]
    casilla = estado["tablero"][y][x]
    if casilla == ".":
        estado["tablero"][y][x] = " "
        jugador["puntos"] += PUNTOS_PUNTO
    elif casilla == "o":
        estado["tablero"][y][x] = " "
        jugador["puntos"] += PUNTOS_PASTILLA
        estado["poder"] = DURACION_PODER


def mover_jugadores(estado):
    for jugador in estado["jugadores"]:
        jugador["moviendo"] = False
        if jugador["vidas"] <= 0:
            continue                            # un jugador sin vidas ya no se mueve
        cambio = jugador["dir"]
        if cambio[0] == 0 and cambio[1] == 0:
            continue                            # está quieto
        jugador["mira"] = [cambio[0], cambio[1]]
        nuevo_x = jugador["pos"][0] + cambio[0]
        nuevo_y = jugador["pos"][1] + cambio[1]
        if not es_pared(estado, nuevo_x, nuevo_y):
            jugador["pos"] = [nuevo_x, nuevo_y]
            jugador["moviendo"] = True
            comer(estado, jugador)


# ============================================================
# FANTASMAS
# ============================================================
def distancia(a, b):
    # Cuántas casillas hay entre a y b si solo se camina recto
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def jugador_mas_cercano(estado, pos):
    # Devuelve la posición del jugador vivo más cercano (o None si no hay)
    mejor = None
    mejor_distancia = 0
    for jugador in estado["jugadores"]:
        if jugador["vidas"] > 0:
            d = distancia(pos, jugador["pos"])
            if mejor is None or d < mejor_distancia:
                mejor = jugador["pos"]
                mejor_distancia = d
    return mejor


def elegir_destino(estado, fantasma):
    x = fantasma["pos"][0]
    y = fantasma["pos"][1]
    posibles = []
    for vecino in [[x, y - 1], [x, y + 1], [x - 1, y], [x + 1, y]]:
        if not es_pared(estado, vecino[0], vecino[1]):
            posibles.append(vecino)
    if len(posibles) == 0:
        return None

    # 65 % de las veces persigue (solo si el poder no está activo)
    if estado["poder"] == 0 and random.random() < PROB_PERSEGUIR:
        objetivo = jugador_mas_cercano(estado, fantasma["pos"])
        if objetivo is not None:
            mejor = posibles[0]
            for casilla in posibles:
                if distancia(casilla, objetivo) < distancia(mejor, objetivo):
                    mejor = casilla
            return mejor

    # el otro 35 % (o si están asustados) se mueve al azar
    return random.choice(posibles)


def mover_fantasmas(estado):
    for fantasma in estado["fantasmas"]:
        if fantasma["inactivo"] > 0:
            continue                            # un fantasma comido espera
        destino = elegir_destino(estado, fantasma)
        if destino is not None:
            fantasma["dir"] = [destino[0] - fantasma["pos"][0], destino[1] - fantasma["pos"][1]]
            fantasma["pos"] = destino


# ============================================================
# CHOQUES
# ============================================================
def revisar_choques(estado):
    # Devuelve cuántos jugadores perdieron una vida.
    choques = 0
    for fantasma in estado["fantasmas"]:
        if fantasma["inactivo"] > 0:
            continue
        for jugador in estado["jugadores"]:
            if jugador["vidas"] <= 0 or jugador["pos"] != fantasma["pos"]:
                continue
            if estado["poder"] > 0:
                # el fantasma está asustado: el jugador se lo come
                jugador["puntos"] += PUNTOS_FANTASMA
                fantasma["pos"] = [CASA_FANTASMAS[0], CASA_FANTASMAS[1]]
                fantasma["inactivo"] = TIEMPO_REVIVIR
                break
            # si no, el jugador pierde una vida y vuelve a su inicio
            jugador["vidas"] -= 1
            jugador["pos"] = [jugador["inicio"][0], jugador["inicio"][1]]
            jugador["dir"] = [0, 0]
            choques += 1
    return choques


# ============================================================
# AVANZAR EL JUEGO UN POCO (se llama muchas veces por segundo)
# ============================================================
def actualizar(estado, dt):
    # dt = milisegundos que pasaron desde la última vez
    estado["poder"] = max(0, estado["poder"] - dt)
    for fantasma in estado["fantasmas"]:
        fantasma["inactivo"] = max(0, fantasma["inactivo"] - dt)

    choques = 0
    estado["t_jugadores"] += dt
    if estado["t_jugadores"] >= PASO_JUGADOR:
        estado["t_jugadores"] -= PASO_JUGADOR
        if estado["t_jugadores"] >= PASO_JUGADOR:
            estado["t_jugadores"] = 0           # evita acumular atraso
        mover_jugadores(estado)
        choques += revisar_choques(estado)

    estado["t_fantasmas"] += dt
    if estado["t_fantasmas"] >= PASO_FANTASMA:
        estado["t_fantasmas"] -= PASO_FANTASMA
        if estado["t_fantasmas"] >= PASO_FANTASMA:
            estado["t_fantasmas"] = 0
        mover_fantasmas(estado)
        choques += revisar_choques(estado)
    return choques


# ============================================================
# FIN DE LA PARTIDA (DF3)
# ============================================================
def contar_puntos_restantes(estado):
    total = 0
    for fila in estado["tablero"]:
        for casilla in fila:
            if casilla == "." or casilla == "o":
                total += 1
    return total


def hay_fin(estado):
    if contar_puntos_restantes(estado) == 0:
        return True
    for jugador in estado["jugadores"]:
        if jugador["vidas"] <= 0:
            return True
    return False


def determinar_ganador(estado):
    # Con un jugador: devuelve 1 si terminó con vidas y 0 si las perdió todas.
    # Con dos jugadores: si uno se quedó sin vidas gana el otro;
    # si no, gana quien tenga más puntos. Devuelve 1, 2 o 0 (empate).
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


# ============================================================
# MENSAJES PARA LA RED (los usan server.py y client.py)
# ============================================================
def empaquetar(mensaje):
    # Convierte un diccionario en bytes listos para enviar por la red.
    # Cada mensaje termina en un salto de línea para saber dónde acaba.
    texto = json.dumps(mensaje)
    return (texto + "\n").encode("utf-8")


def desempaquetar(datos):
    # Recibe los bytes que llegaron (pueden venir incompletos).
    # Devuelve (lista de mensajes completos, bytes que sobraron para la próxima vez).
    mensajes = []
    while b"\n" in datos:
        linea, datos = datos.split(b"\n", 1)
        if linea.strip() != b"":
            try:
                mensajes.append(json.loads(linea.decode("utf-8")))
            except ValueError:
                pass                            # si un mensaje llegó dañado, se ignora
    return mensajes, datos
