# server.py · Pac-UIDE · Fase 4
# ------------------------------------------------------------
# Este archivo es el SERVIDOR del modo LAN. Quien lo ejecuta es el Jugador 1.
#
# Cómo funciona (idea general):
#   - El servidor es el "árbitro": aquí corre TODA la partida (game_logic).
#   - El cliente (Jugador 2) solo envía sus jugadas (W, A, S, D).
#   - Unas 30 veces por segundo el servidor envía una "foto" del estado
#     del juego y el cliente la dibuja. Así ambos ven exactamente lo mismo.
#
# Cómo ejecutarlo:
#   1) python juego.py  ->  MULTIJUGADOR  ->  LAN      (así se usa normalmente)
#   2) python server.py                                (atajo, hace lo mismo)
# ------------------------------------------------------------
import select
import socket
import sys

import pygame

import game_logic
import juego

HOST = "0.0.0.0"            # escuchar en todas las tarjetas de red de esta máquina
PUERTO = 5555               # el cliente debe usar el mismo puerto
INTERVALO_ENVIO = 33        # milisegundos entre una foto y otra (~30 por segundo)
SEGUNDOS_CUENTA = 3         # cuenta regresiva antes de empezar


# ============================================================
# FUNCIONES DE AYUDA (client.py también las usa)
# ============================================================
def obtener_ip_local():
    # Averigua la IP de esta máquina para mostrarla en pantalla.
    # connect() en UDP no envía nada: solo hace que el sistema elija la tarjeta de red.
    for destino in [("8.8.8.8", 80), ("10.255.255.255", 1)]:
        prueba = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            prueba.connect(destino)
            return prueba.getsockname()[0]
        except OSError:
            pass
        finally:
            prueba.close()
    try:
        return socket.gethostbyname(socket.gethostname())
    except OSError:
        return "127.0.0.1"


def recibir_mensajes(conexion, buffer):
    # Lee lo que haya llegado SIN quedarse esperando (si no hay nada, sigue).
    # Devuelve (lista de mensajes completos, bytes que sobraron).
    listos, _, _ = select.select([conexion], [], [], 0)
    if not listos:
        return [], buffer
    datos = conexion.recv(65536)
    if datos == b"":
        raise ConnectionError("El otro equipo cerró la conexión")
    return game_logic.desempaquetar(buffer + datos)


def dibujar_cuenta(pantalla, milisegundos, soy):
    # Pone una capa oscura encima del tablero con el número de la cuenta regresiva
    velo = pygame.Surface((juego.ANCHO, juego.ALTO))
    velo.set_alpha(150)
    velo.fill(juego.NEGRO)
    pantalla.blit(velo, (0, 0))
    segundos = milisegundos // 1000 + 1
    juego.texto_centrado(pantalla, str(segundos), "titulo", juego.AMARILLO, 170)
    juego.texto_centrado(pantalla, "Eres el Jugador " + str(soy), "normal",
                         juego.COLORES_JUGADOR[soy - 1], 270)
    juego.texto_centrado(pantalla, "Flechas o WASD para moverte", "pequena", juego.BLANCO, 310)


# ============================================================
# ESPERAR A QUE SE CONECTE EL CLIENTE
# ============================================================
def esperar_cliente(pantalla, reloj, servidor, ip):
    # Devuelve (conexion, direccion) o None si el jugador pulsa ESC.
    while True:
        reloj.tick(30)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                return None

        try:
            return servidor.accept()             # si nadie se ha conectado, lanza BlockingIOError
        except (BlockingIOError, socket.timeout):
            pass

        puntos = "." * (pygame.time.get_ticks() // 500 % 4)
        juego.dibujar_mensaje(pantalla, "ESPERANDO JUGADOR" + puntos,
                              ["Tu IP:  " + ip,
                               "Puerto:  " + str(PUERTO),
                               "",
                               "En la otra máquina ejecuta:  python client.py"],
                              "ESC para cancelar")
        pygame.display.flip()


# ============================================================
# LA PARTIDA EN RED
# ============================================================
def jugar_en_red(pantalla, reloj, conexion):
    conexion.settimeout(1.0)                      # si un envío tarda más de 1 s, es error
    conexion.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)   # enviar sin demora
    conexion.sendall(game_logic.empaquetar({"tipo": "inicio", "jugador": 2}))

    estado = game_logic.crear_estado(2)
    buffer = b""
    cuenta = SEGUNDOS_CUENTA * 1000
    ultimo = pygame.time.get_ticks()
    ultimo_envio = 0

    while True:
        reloj.tick(60)
        ahora = pygame.time.get_ticks()
        dt = min(ahora - ultimo, 100)
        ultimo = ahora

        # 1) Teclado del Jugador 1 (el que corre el servidor)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return
                letra = juego.letra_de_tecla(evento.key, "ambos")
                if letra is not None and cuenta <= 0:
                    game_logic.cambiar_direccion(estado, 1, letra)

        # 2) Jugadas que llegaron del cliente (Jugador 2)
        mensajes, buffer = recibir_mensajes(conexion, buffer)
        for mensaje in mensajes:
            if isinstance(mensaje, dict) and mensaje.get("tipo") == "jugada" and cuenta <= 0:
                letra = mensaje.get("letra")
                if isinstance(letra, str):
                    game_logic.cambiar_direccion(estado, 2, letra)   # valida W/A/S/D

        # 3) Avanzar el juego (o la cuenta regresiva)
        if cuenta > 0:
            cuenta -= dt
        else:
            game_logic.actualizar(estado, dt)
        fin = game_logic.hay_fin(estado)

        # 4) Enviar la "foto" del estado al cliente
        if fin or ahora - ultimo_envio >= INTERVALO_ENVIO:
            tipo = "fin" if fin else "estado"
            conexion.sendall(game_logic.empaquetar(
                {"tipo": tipo, "estado": estado, "cuenta": max(0, cuenta)}))
            ultimo_envio = ahora

        # 5) Dibujar
        juego.dibujar_juego(pantalla, estado, ahora)
        if cuenta > 0:
            dibujar_cuenta(pantalla, cuenta, 1)
        pygame.display.flip()

        if fin:
            break

    juego.mostrar_final(pantalla, reloj, estado, "ENTER para volver al menú", 1)


# ============================================================
# PUNTO DE ENTRADA (juego.py llama a esta función)
# ============================================================
def ejecutar_servidor(pantalla, reloj):
    pygame.display.set_caption("PAC-MAN UIDE - Servidor (Jugador 1)")

    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        servidor.bind((HOST, PUERTO))
        servidor.listen(1)
        servidor.setblocking(False)
    except OSError as error:
        servidor.close()
        juego.mostrar_aviso(pantalla, reloj, "NO SE PUDO ABRIR",
                            ["El puerto " + str(PUERTO) + " no está disponible", str(error)])
        return

    resultado = esperar_cliente(pantalla, reloj, servidor, obtener_ip_local())
    servidor.close()                              # ya no se aceptan más jugadores
    if resultado is None:
        return

    conexion, direccion = resultado
    try:
        jugar_en_red(pantalla, reloj, conexion)
    except OSError:
        juego.mostrar_aviso(pantalla, reloj, "CONEXIÓN PERDIDA",
                            ["El Jugador 2 se desconectó", "La partida terminó"])
    finally:
        conexion.close()


# Atajo: "python server.py" abre la ventana y va directo a esperar al cliente
if __name__ == "__main__":
    ventana, cronometro = juego.iniciar_ventana()
    ejecutar_servidor(ventana, cronometro)
    pygame.quit()
