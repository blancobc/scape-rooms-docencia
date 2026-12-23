# Pantallas generales: menú, diálogo, tarjetas, pausa y decisión final.

transform a_la_izquierda:
    xalign 0.16
    yalign 1.0

screen main_menu():
    tag menu
    on "show" action Function(cerrar_registro)
    add Transform("images/" + JUEGO["portada"], xysize=(1280, 720), fit="cover")
    add Solid("#071e22b0") xsize 620
    vbox:
        xpos 72
        yalign 0.52
        xsize 500
        spacing 24
        text tx(JUEGO["titulo"]) size 62 color COLOR_TEXTO
        if JUEGO["subtitulo"]:
            text tx(JUEGO["subtitulo"]) size 28 color COLOR_ACENTO
        textbutton "Empezar" action Start() style "boton"
        textbutton "Créditos" action Show("creditos") style "boton"
        if not renpy.emscripten:
            textbutton "Salir" action Quit(confirm=False) style "boton"

screen creditos():
    modal True
    zorder 50
    add Solid("#071e22c8")
    frame:
        align (0.5, 0.5)
        xsize 860
        padding (34, 30)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 16
            text "Créditos" size 32
            for linea in JUEGO["creditos"]:
                text tx(linea) size 22
            textbutton "Cerrar" action Hide("creditos") style "boton"
    key "game_menu" action Hide("creditos")

screen say(who, what):
    window:
        id "window"
        xalign 0.5
        yalign 0.97
        xsize 1104
        yminimum 153
        padding (32, 18)
        background Solid("#10292ef5")
        vbox:
            spacing 9
            if who is not None:
                text who id "who" size 22 color COLOR_ACENTO
            text what id "what" size 27
    key "game_menu" action Show("pausa")

screen tarjeta(seccion, titulo, detalle, boton, acento=COLOR_TEXTO, xalign=0.5):
    modal True
    add Solid("#071e227c")
    frame:
        align (xalign, 0.5)
        xmaximum 760
        padding (38, 32)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 19
            text tx(seccion) color COLOR_ACENTO size 22
            text tx(titulo) size 36 color acento
            if detalle:
                text tx(detalle) size 25
            textbutton boton action [Function(registrar_boton, boton), Return()] style "boton"
    key "game_menu" action Show("pausa")

screen pausa():
    modal True
    zorder 100
    add Solid("#071e22a0")
    vbox:
        align (0.5, 0.5)
        spacing 15
        textbutton "Continuar" action Hide("pausa") style "boton"
        if jugando:
            textbutton "Abandonar la partida" action Show("confirmar_abandono") style "boton"
        textbutton "Volver al menú" action MainMenu(confirm=False) style "boton"
    key "game_menu" action Hide("pausa")

screen confirmar_abandono():
    modal True
    zorder 110
    add Solid("#071e22c8")
    frame:
        align (0.5, 0.5)
        xsize 760
        padding (34, 30)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 18
            text "¿Abandonar la partida?" size 32
            text "Lo que has hecho hasta ahora queda registrado. Después responderás la encuesta final." size 23
            hbox:
                spacing 16
                textbutton "Seguir intentándolo" action Hide("confirmar_abandono") style "boton"
                textbutton "Sí, abandonar" action Jump("abandonar_partida") style "boton"
    key "game_menu" action Hide("confirmar_abandono")

# Decisión sin una única respuesta buena, relacionada con un ODS. Se usa desde guion.rpy:
#   call decidir("identificador", "Pregunta", "Situación", [("id", "Opción", "Consecuencia"), …], ods=12,
#       datos=[["", "Opción A", "Opción B"], ["Coste", "…", "…"]])
#   if _return == "id": …
# `ods` es el número. `datos` es opcional: una tabla para comparar, con la cabecera en la primera fila.
define NOMBRES_ODS = (
    "Fin de la pobreza", "Hambre cero", "Salud y bienestar", "Educación de calidad", "Igualdad de género",
    "Agua limpia y saneamiento", "Energía asequible y no contaminante", "Trabajo decente y crecimiento económico",
    "Industria, innovación e infraestructura", "Reducción de las desigualdades", "Ciudades y comunidades sostenibles",
    "Producción y consumo responsables", "Acción por el clima", "Vida submarina", "Vida de ecosistemas terrestres",
    "Paz, justicia e instituciones sólidas", "Alianzas para lograr los objetivos",
)

init python:
    def texto_ods(numero):
        return "ODS %d · %s" % (numero, NOMBRES_ODS[numero - 1])

label decidir(decision, titulo, situacion, opciones, ods, datos=None):
    $ confirmada = False
    while not confirmada:
        call screen elegir_decision(titulo, situacion, opciones, ods, datos)
        $ elegida = next(o for o in opciones if o[0] == _return)
        $ registrar_decision(decision, elegida[0], elegida[1])
        call screen consecuencia(elegida[1], elegida[2], ods)
        $ confirmada = _return
    return elegida[0]

screen elegir_decision(titulo, situacion, opciones, ods, datos=None):
    modal True
    add Solid("#071e22b8")
    frame:
        id "marco_decision"
        align (0.5, 0.5)
        xsize (1180 if datos else 1040)
        padding (34, 22 if datos else 30)
        background Solid(COLOR_FONDO)
        vbox:
            spacing (12 if datos else 16)
            vbox:
                spacing 4
                text tx(titulo) size (30 if datos else 34)
                text texto_ods(ods) size 22 color COLOR_ACENTO
            text tx(situacion) size (21 if datos else 24)
            if datos:
                use tabla_datos(datos, 1112)
            vbox:
                spacing (6 if datos else 16)
                for opcion in opciones:
                    textbutton tx(opcion[1]) id ("decision_" + opcion[0]) action Return(opcion[0]) style "boton" text_size 22 padding (24, 8 if datos else 14)
    key "game_menu" action Show("pausa")

screen tabla_datos(datos, ancho):
    $ ancho_titulos = 200
    $ ancho_columna = (ancho - ancho_titulos) // (len(datos[0]) - 1)
    vbox:
        spacing 2
        for numero_fila, fila in enumerate(datos):
            frame:
                xsize ancho
                padding (0, 5)
                background Solid("#21645e" if numero_fila == 0 else "#173b41")
                hbox:
                    for numero_columna, celda in enumerate(fila):
                        $ ancho_celda = ancho_columna if numero_columna else ancho_titulos
                        fixed:
                            xsize ancho_celda
                            yfit True
                            text tx(celda) size 17 xpos 12 xmaximum (ancho_celda - 20) color (COLOR_TEXTO if numero_fila and numero_columna else COLOR_ACENTO)

screen consecuencia(opcion, texto, ods):
    modal True
    add Solid("#071e22b8")
    frame:
        align (0.5, 0.5)
        xsize 1040
        padding (34, 30)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 16
            vbox:
                spacing 4
                text "Consecuencias" size 22 color COLOR_ACENTO
                text tx(opcion) size 30
                text texto_ods(ods) size 22 color COLOR_ACENTO
            text tx(texto) size 24
            hbox:
                spacing 16
                textbutton "Cambiar la decisión" action Return(False) style "boton"
                textbutton "Mantener la decisión" action Return(True) style "boton"
    key "game_menu" action Show("pausa")
