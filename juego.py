# juego.py · Pac-UIDE · Fase 4
# ------------------------------------------------------------
# Aquí está TODO lo que se ve y se escucha del juego (pygame):
# el menú, el dibujo del tablero, el modo local y la puerta de entrada al modo LAN.
# Las reglas del juego NO están aquí: están en game_logic.py.
#
# Cómo ejecutarlo:  python juego.py
# ------------------------------------------------------------
import math
import sys

import pygame

import game_logic

# ---------- Tamaños ----------
TAM = 30                       # lado de cada casilla en píxeles
FILAS = 17
COLUMNAS = 19
ANCHO = COLUMNAS * TAM         # 570
ALTO = FILAS * TAM + 60        # 510 del tablero + 60 de la barra de abajo

# ---------- Colores (rojo, verde, azul) ----------
NEGRO = (0, 0, 0)
AZUL = (0, 80, 255)
AZUL_CLARO = (90, 150, 255)
AMARILLO = (255, 255, 0)
BLANCO = (255, 255, 255)
GRIS = (130, 130, 130)
COLORES_JUGADOR = [(255, 230, 0), (80, 200, 255)]
COLORES_FANTASMA = [(255, 0, 0), (255, 120, 200), (0, 255, 255), (255, 150, 0)]
ASUSTADO_COLOR = (30, 30, 255)
ASUSTADO_PARPADEO = (255, 255, 255)
FANTASMA_PUPILAS = (20, 20, 200)

PACMAN_RADIO = 12
FANTASMA_RADIO = 12
PACMAN_VEL_BOCA = 90
PACMAN_APERTURA_MAX = 40

# ---------- Teclas ----------
# Cada tecla se convierte en una letra de jugada: W, A, S o D
TECLAS_FLECHAS = {pygame.K_UP: "W", pygame.K_DOWN: "S", pygame.K_LEFT: "A", pygame.K_RIGHT: "D"}
TECLAS_WASD = {pygame.K_w: "W", pygame.K_s: "S", pygame.K_a: "A", pygame.K_d: "D"}

# ---------- Fuentes (se crean la primera vez que se piden) ----------
FUENTES = {}


def obtener_fuente(nombre):
    if nombre not in FUENTES:
        if nombre == "normal":
            FUENTES[nombre] = pygame.font.SysFont("Arial", 25)
        elif nombre == "pequena":
            FUENTES[nombre] = pygame.font.SysFont("Arial", 20)
        elif nombre == "menu":
            FUENTES[nombre] = pygame.font.SysFont("Arial", 34, bold=True)
        elif nombre == "titulo":
            FUENTES[nombre] = pygame.font.SysFont("Arial", 54, bold=True)
        else:
            FUENTES[nombre] = pygame.font.SysFont("Arial", 40, bold=True)
    return FUENTES[nombre]


def iniciar_ventana():
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("PAC-MAN UIDE")
    reloj = pygame.time.Clock()
    return pantalla, reloj


def letra_de_tecla(tecla, esquema):
    # esquema: "flechas", "wasd" o "ambos". Devuelve "W", "A", "S", "D" o None.
    if esquema == "flechas" or esquema == "ambos":
        if tecla in TECLAS_FLECHAS:
            return TECLAS_FLECHAS[tecla]
    if esquema == "wasd" or esquema == "ambos":
        if tecla in TECLAS_WASD:
            return TECLAS_WASD[tecla]
    return None


# ============================================================
# DIBUJO DE PERSONAJES
# ============================================================
def rect(x, y, w, h):
    return pygame.Rect(int(x), int(y), max(1, int(w)), max(1, int(h)))


def dibujar_pacman(pantalla, cx, cy, dir_mirada, moviendo, ahora, radio, color):
    angulos = {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}
    base = angulos.get((dir_mirada[0], dir_mirada[1]), 0)

    if moviendo:
        apertura = 5 + PACMAN_APERTURA_MAX * abs(math.sin(ahora / PACMAN_VEL_BOCA))
    else:
        apertura = 25

    inicio = base + apertura
    fin = base + 360 - apertura
    pasos = 28

    # El cuerpo es un polígono: el centro y muchos puntos del borde (menos la boca)
    poligono = [(cx, cy)]
    for i in range(pasos + 1):
        angulo = math.radians(inicio + (fin - inicio) * i / pasos)
        poligono.append((cx + radio * math.cos(angulo), cy - radio * math.sin(angulo)))
    pygame.draw.polygon(pantalla, color, poligono)

    # Ojo
    ex = cx - 0.1 * radio * dir_mirada[0]
    if dir_mirada[0] == 0:
        ex = ex + 0.3 * radio
    ey = cy - 0.35 * radio
    pygame.draw.circle(pantalla, NEGRO, (int(ex), int(ey)), max(2, int(radio / 6)))


def dibujar_fantasma(pantalla, cx, cy, color, dx, dy, asustado, parpadeando, ahora, radio):
    r = radio
    u = r / 12

    if asustado:
        if parpadeando:
            color = ASUSTADO_PARPADEO
        else:
            color = ASUSTADO_COLOR

    # Cuerpo: cabeza redonda + falda con picos
    pygame.draw.circle(pantalla, color, (int(cx), int(cy - 2 * u)), int(r))
    n = 4
    ancho_diente = (2 * r) / n
    fase = (ahora // 150) % 2
    falda = [(cx - r, cy - 2 * u)]
    for i in range(n + 1):
        px = cx - r + i * ancho_diente
        if (i + fase) % 2 == 0:
            py = cy + r
        else:
            py = cy + r - 4 * u
        falda.append((px, py))
    falda.append((cx + r, cy - 2 * u))
    pygame.draw.polygon(pantalla, color, falda)

    if asustado:
        tono = (255, 200, 150)
        if parpadeando:
            tono = (255, 0, 0)
        for ox in (-4, 4):
            pygame.draw.circle(pantalla, tono, (int(cx + ox * u), int(cy - 3 * u)), max(1, int(2 * u)))
        boca = []
        for i in range(5):
            if i % 2 == 1:
                subida = 2
            else:
                subida = -1
            boca.append((cx - 7 * u + i * 3.5 * u, cy + (4 + subida) * u))
        pygame.draw.lines(pantalla, tono, False, boca, max(1, int(2 * u)))
    else:
        for ox in (-5, 5):
            ex = cx + ox * u
            ey = cy - 5 * u
            pygame.draw.ellipse(pantalla, BLANCO, rect(ex - 3 * u, cy - 9 * u, 6 * u, 8 * u))
            pygame.draw.circle(pantalla, FANTASMA_PUPILAS,
                               (int(ex + dx * 2 * u), int(ey + dy * 2 * u)), max(1, int(2 * u)))


# ============================================================
# DIBUJO DE PANTALLAS
# ============================================================
def texto_centrado(pantalla, texto, nombre_fuente, color, y):
    superficie = obtener_fuente(nombre_fuente).render(texto, True, color)
    zona = superficie.get_rect(midtop=(ANCHO // 2, y))
    pantalla.blit(superficie, zona)
    return zona


def dibujar_menu(pantalla, ahora, opciones, seleccion, subtitulo, pista):
    pantalla.fill(NEGRO)

    # Título con sombra
    titulo = obtener_fuente("titulo").render("PAC-MAN UIDE", True, AMARILLO)
    sombra = obtener_fuente("titulo").render("PAC-MAN UIDE", True, AZUL)
    x = ANCHO // 2 - titulo.get_width() // 2
    pantalla.blit(sombra, (x + 4, 74))
    pantalla.blit(titulo, (x, 70))

    # Un Pac-Man con un fantasma detrás, sin movimiento
    y = 190
    dibujar_pacman(pantalla, ANCHO // 2 + 40, y, [1, 0], False, 0, 18, COLORES_JUGADOR[0])
    dibujar_fantasma(pantalla, ANCHO // 2 - 40, y, COLORES_FANTASMA[0], 1, 0, False, False, 0, 18)

    if subtitulo is not None:
        texto_centrado(pantalla, subtitulo, "pequena", GRIS, 225)

    # Opciones
    zonas = []
    for i in range(len(opciones)):
        elegida = (i == seleccion)
        color = BLANCO
        if elegida:
            color = AMARILLO
        zona = texto_centrado(pantalla, opciones[i], "menu", color, 270 + i * 55)
        zonas.append(zona.inflate(60, 10))
        if elegida:
            dibujar_pacman(pantalla, zona.left - 30, zona.centery, [1, 0], False, 0, 12, COLORES_JUGADOR[0])

    texto_centrado(pantalla, pista, "pequena", GRIS, ALTO - 40)
    pygame.display.flip()
    return zonas


def dibujar_juego(pantalla, estado, ahora):
    pantalla.fill(NEGRO)
    tablero = estado["tablero"]

    # Paredes, puntos y pastillas grandes
    for y in range(len(tablero)):
        for x in range(len(tablero[y])):
            casilla = tablero[y][x]
            if casilla == "#":
                cuadro = pygame.Rect(x * TAM, y * TAM, TAM, TAM)
                pygame.draw.rect(pantalla, AZUL, cuadro)
                pygame.draw.rect(pantalla, AZUL_CLARO, cuadro, 1)
            elif casilla == ".":
                pygame.draw.circle(pantalla, BLANCO, (x * TAM + TAM // 2, y * TAM + TAM // 2), 4)
            elif casilla == "o":
                if (ahora // 250) % 2 == 0:       # la pastilla grande parpadea
                    pygame.draw.circle(pantalla, BLANCO, (x * TAM + TAM // 2, y * TAM + TAM // 2), 8)

    # Jugadores
    for i in range(len(estado["jugadores"])):
        jugador = estado["jugadores"][i]
        if jugador["vidas"] > 0:
            dibujar_pacman(pantalla, jugador["pos"][0] * TAM + TAM // 2, jugador["pos"][1] * TAM + TAM // 2,
                           jugador["mira"], jugador["moviendo"], ahora, PACMAN_RADIO, COLORES_JUGADOR[i])

    # Fantasmas (los comidos no se ven mientras esperan)
    poder = estado["poder"]
    asustado = poder > 0
    parpadeando = asustado and poder < 2500 and (poder // 150) % 2 == 0
    for fantasma in estado["fantasmas"]:
        if fantasma["inactivo"] == 0:
            dibujar_fantasma(pantalla, fantasma["pos"][0] * TAM + TAM // 2, fantasma["pos"][1] * TAM + TAM // 2,
                             COLORES_FANTASMA[fantasma["color"]], fantasma["dir"][0], fantasma["dir"][1],
                             asustado, parpadeando, ahora, FANTASMA_RADIO)

    # Barra de abajo: puntos y vidas de cada jugador
    for i in range(len(estado["jugadores"])):
        jugador = estado["jugadores"][i]
        x0 = 10 + i * 285
        texto = obtener_fuente("normal").render("J" + str(i + 1) + ": " + str(jugador["puntos"]), True, BLANCO)
        pantalla.blit(texto, (x0, FILAS * TAM + 3))
        for v in range(jugador["vidas"]):
            dibujar_pacman(pantalla, x0 + 12 + v * 28, FILAS * TAM + 45, [1, 0], False, 0, 10, COLORES_JUGADOR[i])


def dibujar_mensaje(pantalla, titulo, lineas, pista):
    # Pantalla simple con un título y varias líneas de texto
    pantalla.fill(NEGRO)
    texto_centrado(pantalla, titulo, "grande", AMARILLO, 110)
    for i in range(len(lineas)):
        texto_centrado(pantalla, lineas[i], "pequena", BLANCO, 200 + i * 32)
    texto_centrado(pantalla, pista, "pequena", GRIS, ALTO - 40)


def dibujar_final(pantalla, estado, pista, soy):
    pantalla.fill(NEGRO)
    ganador = game_logic.determinar_ganador(estado)
    jugadores = estado["jugadores"]

    if len(jugadores) == 1:
        if ganador == 1:
            mensaje = "¡GANASTE!"
        else:
            mensaje = "GAME OVER"
        detalle = ""
    else:
        if ganador == 0:
            mensaje = "¡EMPATE!"
        else:
            mensaje = "¡GANA EL JUGADOR " + str(ganador) + "!"
        if game_logic.contar_puntos_restantes(estado) == 0:
            detalle = "Se acabaron los puntos"
        else:
            detalle = "Un jugador se quedó sin vidas"

    texto_centrado(pantalla, mensaje, "menu", AMARILLO, 130)
    if detalle != "":
        texto_centrado(pantalla, detalle, "pequena", GRIS, 180)
    for i in range(len(jugadores)):
        texto_centrado(pantalla, "Jugador " + str(i + 1) + ": " + str(jugadores[i]["puntos"]) + " puntos",
                       "normal", BLANCO, 230 + i * 35)
    if soy is not None:
        texto_centrado(pantalla, "Tú eres el Jugador " + str(soy), "pequena", GRIS, 320)
    texto_centrado(pantalla, pista, "pequena", GRIS, ALTO - 60)


# ============================================================
# PANTALLAS CON BUCLE PROPIO
# ============================================================
def mostrar_menu(pantalla, reloj, opciones, subtitulo, pista):
    # Muestra un menú. Devuelve la posición elegida (0, 1, 2...) o None si pulsa ESC.
    seleccion = 0
    zonas = []
    while True:
        reloj.tick(60)
        ahora = pygame.time.get_ticks()
        zonas = dibujar_menu(pantalla, ahora, opciones, seleccion, subtitulo, pista)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_UP:
                    seleccion = (seleccion - 1) % len(opciones)
                elif evento.key == pygame.K_DOWN:
                    seleccion = (seleccion + 1) % len(opciones)
                elif evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER or evento.key == pygame.K_SPACE:
                    return seleccion
                elif evento.key == pygame.K_ESCAPE:
                    return None
            elif evento.type == pygame.MOUSEMOTION:
                for i in range(len(zonas)):
                    if zonas[i].collidepoint(evento.pos):
                        seleccion = i
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                for i in range(len(zonas)):
                    if zonas[i].collidepoint(evento.pos):
                        return i


def esperar_enter(pantalla, reloj):
    # Espera hasta que se pulse ENTER, ESC o se cierre la ventana
    while True:
        reloj.tick(30)
        pygame.display.flip()
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER or evento.key == pygame.K_ESCAPE:
                    return


def mostrar_final(pantalla, reloj, estado, pista, soy=None):
    dibujar_final(pantalla, estado, pista, soy)
    esperar_enter(pantalla, reloj)


def mostrar_aviso(pantalla, reloj, titulo, lineas):
    dibujar_mensaje(pantalla, titulo, lineas, "ENTER para continuar")
    esperar_enter(pantalla, reloj)


# ============================================================
# MODO LOCAL (uno o dos jugadores en el mismo teclado)
# ============================================================
def jugar_local(pantalla, reloj, num_jugadores):
    estado = game_logic.crear_estado(num_jugadores)
    ultimo = pygame.time.get_ticks()

    while not game_logic.hay_fin(estado):
        reloj.tick(60)
        ahora = pygame.time.get_ticks()
        dt = ahora - ultimo                  # milisegundos desde el cuadro anterior
        if dt > 100:
            dt = 100                         # por si la ventana se congela un momento
        ultimo = ahora

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return                   # volver al menú
                if num_jugadores == 1:
                    letra = letra_de_tecla(evento.key, "ambos")
                    if letra is not None:
                        game_logic.cambiar_direccion(estado, 1, letra)
                else:
                    letra1 = letra_de_tecla(evento.key, "flechas")
                    letra2 = letra_de_tecla(evento.key, "wasd")
                    if letra1 is not None:
                        game_logic.cambiar_direccion(estado, 1, letra1)
                    if letra2 is not None:
                        game_logic.cambiar_direccion(estado, 2, letra2)

        game_logic.actualizar(estado, dt)
        dibujar_juego(pantalla, estado, ahora)
        pygame.display.flip()

    mostrar_final(pantalla, reloj, estado, "ENTER para volver al menú")


# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================
def main():
    pantalla, reloj = iniciar_ventana()
    pista = "Flechas para moverte  -  ENTER para elegir"

    while True:
        opcion = mostrar_menu(pantalla, reloj, ["INICIAR", "MULTIJUGADOR", "SALIR"], None, pista)
        if opcion == 0:
            jugar_local(pantalla, reloj, 1)
        elif opcion == 1:
            modo = mostrar_menu(pantalla, reloj, ["LOCAL", "LAN"], "MULTIJUGADOR", pista + "  -  ESC: volver")
            if modo == 0:
                jugar_local(pantalla, reloj, 2)
            elif modo == 1:
                # Se importa aquí (y no arriba) porque server.py también importa juego.py
                import server
                server.ejecutar_servidor(pantalla, reloj)
                pygame.display.set_caption("PAC-MAN UIDE")
        elif opcion == 2:
            break

    pygame.quit()


# Esto hace que main() solo se ejecute si abres ESTE archivo (python juego.py)
# y no cuando otro archivo (server.py o client.py) lo importa.
if __name__ == "__main__":
    main()
