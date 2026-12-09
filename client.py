# client.py · Pac-UIDE · Fase 4
# ------------------------------------------------------------
# Este archivo es el CLIENTE del modo LAN. Quien lo ejecuta es el Jugador 2.
#
# Qué hace:
#   1) Pide la IP de la máquina que corre el servidor.
#   2) Se conecta a ella (puerto 5555).
#   3) Envía cada tecla que pulsas (W, A, S, D) al servidor.
#   4) Dibuja el estado del juego que le manda el servidor.
# Aquí NO se calcula nada de la partida: todo lo decide el servidor.
#
# Cómo ejecutarlo:
#   python client.py                  (te pide la IP en la ventana)
#   python client.py 192.168.1.10     (la IP ya aparece escrita)
# ------------------------------------------------------------
import socket
import sys

import pygame

import game_logic
import juego
import server                     # se reutilizan recibir_mensajes y dibujar_cuenta

PUERTO = server.PUERTO
IP_POR_DEFECTO = "127.0.0.1"
CARACTERES_IP = "0123456789.abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-"


# ============================================================
# PEDIR LA IP
# ============================================================
def pedir_ip(pantalla, reloj, ip_inicial):
    # Devuelve el texto escrito o None si pulsa ESC.
    texto = ip_inicial
    while True:
        reloj.tick(30)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return None
                elif evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER:
                    if texto.strip() != "":
                        return texto.strip()
                elif evento.key == pygame.K_BACKSPACE:
                    texto = texto[:-1]
                elif len(evento.unicode) == 1 and evento.unicode in CARACTERES_IP and len(texto) < 30:
                    texto = texto + evento.unicode

        juego.dibujar_mensaje(pantalla, "UNIRSE A PARTIDA",
                              ["Escribe la IP de la máquina del servidor",
                               "(la que aparece en su pantalla de espera)"],
                              "ENTER para conectar  -  ESC para salir")
        caja = pygame.Rect(0, 0, 360, 44)
        caja.center = (juego.ANCHO // 2, 310)
        pygame.draw.rect(pantalla, juego.GRIS, caja, 2)
        cursor = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else ""
        superficie = juego.obtener_fuente("normal").render(texto + cursor, True, juego.AMARILLO)
        pantalla.blit(superficie, (caja.left + 10, caja.top + 8))
        pygame.display.flip()


# ============================================================
# CONECTAR
# ============================================================
def conectar(ip):
    conexion = socket.create_connection((ip, PUERTO), timeout=5)   # espera máx. 5 segundos
    conexion.settimeout(1.0)
    conexion.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    return conexion


# ============================================================
# LA PARTIDA (lado del cliente)
# ============================================================
def jugar(pantalla, reloj, conexion):
    buffer = b""
    estado = None                 # la última "foto" recibida
    cuenta = 0
    fin = False

    while True:
        reloj.tick(60)
        ahora = pygame.time.get_ticks()

        # 1) Teclado: cada tecla válida se envía como jugada
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return
                letra = juego.letra_de_tecla(evento.key, "ambos")
                if letra is not None:
                    conexion.sendall(game_logic.empaquetar({"tipo": "jugada", "letra": letra}))

        # 2) Recibir lo que mandó el servidor
        mensajes, buffer = server.recibir_mensajes(conexion, buffer)
        for mensaje in mensajes:
            if isinstance(mensaje, dict) and mensaje.get("tipo") in ("estado", "fin"):
                estado = mensaje["estado"]
                cuenta = mensaje.get("cuenta", 0)
                if mensaje["tipo"] == "fin":
                    fin = True

        # 3) Dibujar
        if estado is None:
            juego.dibujar_mensaje(pantalla, "CONECTADO", ["Esperando a que empiece la partida..."],
                                  "ESC para salir")
        else:
            juego.dibujar_juego(pantalla, estado, ahora)
            if cuenta > 0:
                server.dibujar_cuenta(pantalla, cuenta, 2)
        pygame.display.flip()

        if fin:
            break

    juego.mostrar_final(pantalla, reloj, estado, "ENTER para volver", 2)


# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================
def main():
    pantalla, reloj = juego.iniciar_ventana()
    pygame.display.set_caption("PAC-MAN UIDE - Cliente (Jugador 2)")
    ip = IP_POR_DEFECTO
    if len(sys.argv) > 1:
        ip = sys.argv[1]

    while True:
        ip = pedir_ip(pantalla, reloj, ip)
        if ip is None:
            break

        juego.dibujar_mensaje(pantalla, "CONECTANDO...", ["a " + ip + ":" + str(PUERTO)], "")
        pygame.display.flip()
        try:
            conexion = conectar(ip)
        except OSError as error:
            juego.mostrar_aviso(pantalla, reloj, "NO SE PUDO CONECTAR",
                                ["Revisa que el servidor esté esperando", "y que la IP sea correcta", str(error)])
            continue

        try:
            jugar(pantalla, reloj, conexion)
        except OSError:
            juego.mostrar_aviso(pantalla, reloj, "CONEXIÓN PERDIDA",
                                ["El servidor se desconectó", "La partida terminó"])
        finally:
            conexion.close()

    pygame.quit()


if __name__ == "__main__":
    main()
