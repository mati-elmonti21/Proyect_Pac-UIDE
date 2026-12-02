import game_logic

MENU = """
Pac-Man UIDE
Elija una opción 
1. Un Jugador | 2. Multijugador | 3. Salir
"""


def mostrar_estado(estado):
    """Imprime el tablero y el marcador de cada jugador."""
    print()
    print(game_logic.tablero_a_texto(estado))
    for numero, jugador in enumerate(estado["jugadores"]):
        print(
            "Jugador",
            numero + 1,
            "| Puntos:",
            jugador["puntos"],
            "| Vidas:",
            jugador["vidas"],
        )


def pedir_jugada(estado):
    """Pide la jugada hasta que sea válida y la devuelve.
    Si el jugador escribe Q, devuelve None (quiere abandonar la partida)."""
    turno = estado["turno"] + 1
    while True:
        jugada = input(
            "Jugador " + str(turno) + ", tu jugada (W/A/S/D, Q para salir): "
        ).strip()
        if jugada.upper() == "Q":
            return None
        es_valida, motivo = game_logic.validar_jugada(estado, jugada)
        if es_valida:
            return jugada
        print(motivo)


def jugar_partida(num_jugadores):
    """Bucle principal: turnos hasta que termine la partida."""
    estado = game_logic.crear_estado(num_jugadores)
    mostrar_estado(estado)
    abandonar = False

    while not game_logic.hay_fin(estado) and not abandonar:
        jugada = pedir_jugada(estado)
        if jugada is None:
            abandonar = True
        else:
            choques = game_logic.mover_jugador(estado, jugada)
            choques += game_logic.mover_fantasmas(estado)
            if choques > 0:
                print("¡Un fantasma atrapó a un jugador! Pierde una vida.")
            game_logic.cambiar_turno(estado)
            mostrar_estado(estado)

    if abandonar:
        print("\nPartida abandonada.")
        return

    ganador = game_logic.determinar_ganador(estado)
    print("\n=== FIN DE LA PARTIDA ===")
    if num_jugadores == 1:
        if ganador == 1:
            print("¡Ganaste! Te quedaste con vidas.")
        else:
            print("Perdiste: te quedaste sin vidas.")
    elif ganador == 0:
        print("¡Empate!")
    else:
        print("¡Gana el jugador", ganador, "!")


opcion = input(MENU).strip()
while opcion != "3":
    if opcion == "1":
        jugar_partida(1)
    elif opcion == "2":
        jugar_partida(2)
    else:
        print("Opción Inválida")
    opcion = input(MENU).strip()
print("Hasta pronto")
