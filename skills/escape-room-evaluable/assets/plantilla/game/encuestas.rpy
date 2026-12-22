# Encuestas de antes y después. Los ítems llegan ya redactados en datos_juego.json.

define ESCALA_CONFIANZA = "1 Ninguna · 2 Poca · 3 Moderada · 4 Bastante · 5 Mucha"
define ESCALA_ACUERDO = "1 Totalmente en desacuerdo · 2 En desacuerdo · 3 Ni de acuerdo ni en desacuerdo · 4 De acuerdo · 5 Totalmente de acuerdo"
define ESCALA_DIFICULTAD = ("Muy baja", "Baja", "Adecuada", "Alta", "Muy alta")
define FILAS_POR_PANTALLA = 7

init python:
    def guardar_encuesta(fase, respuestas):
        for item, valor in respuestas:
            anotar_evento("encuesta", decision=fase + "." + item, opcion=str(valor))

    def en_paginas(items):
        return [items[i:i + FILAS_POR_PANTALLA] for i in range(0, len(items), FILAS_POR_PANTALLA)]

    def con_valor(lista, posicion, valor):
        return lista[:posicion] + [valor] + lista[posicion + 1:]

label encuesta_matriz(fase, titulo, instruccion, escala, items):
    $ paginas_encuesta = en_paginas(items)
    $ pagina_encuesta = 0
    while pagina_encuesta < len(paginas_encuesta):
        call screen matriz(titulo, instruccion, escala, paginas_encuesta[pagina_encuesta])
        $ guardar_encuesta(fase, list(zip([i["id"] for i in paginas_encuesta[pagina_encuesta]], _return)))
        $ pagina_encuesta += 1
    return

label encuesta_previa:
    $ anotar_evento("inicio_encuesta", decision="pre")
    call encuesta_matriz("pre", "Antes del juego", "¿Qué seguridad tienes de poder realizar estas tareas?", ESCALA_CONFIANZA, ENCUESTAS["confianza"])
    $ anotar_evento("fin_encuesta", decision="pre")
    return

label encuesta_posterior:
    $ anotar_evento("inicio_encuesta", decision="post")
    call encuesta_matriz("post", "Después del juego", "¿Qué seguridad tienes de poder realizar estas tareas?", ESCALA_CONFIANZA, ENCUESTAS["confianza"])
    call encuesta_matriz("post", "Después del juego", "Valora la experiencia", ESCALA_ACUERDO, ENCUESTAS["experiencia"])
    call screen encuesta_final
    $ guardar_encuesta("post", _return)
    $ anotar_evento("fin_encuesta", decision="post")
    return

screen fila_escala(prefijo, fila, texto, elegido, variable, respuestas):
    hbox:
        ysize 60
        fixed:
            xsize 790
            ysize 60
            text tx(texto) xmaximum 775 size 21 yalign 0.5
        for valor in range(1, 6):
            textbutton str(valor):
                id ("%s_%d_%d" % (prefijo, fila, valor))
                style "casilla"
                xsize 62
                ysize 48
                yalign 0.5
                selected elegido == valor
                action SetScreenVariable(variable, con_valor(respuestas, fila, valor))
            null width 6

screen matriz(titulo, instruccion, escala, items):
    modal True
    default respuestas = [ENCUESTAS["preseleccion"]] * len(items)
    add Solid("#10292ef5")
    frame:
        align (0.5, 0.5)
        xsize 1220
        padding (26, 20)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 8
            text titulo size 24 color COLOR_ACENTO
            text instruccion size 28
            text escala size 18
            for indice, item in enumerate(items):
                use fila_escala("item", indice, item["texto"], respuestas[indice], "respuestas", respuestas)
            hbox:
                xalign 1.0
                spacing 20
                if None in respuestas:
                    text "Contesta todas las filas para seguir." size 20 yalign 0.5 color COLOR_ACENTO
                textbutton "Siguiente":
                    id "siguiente"
                    action (Return(list(respuestas)) if None not in respuestas else None)
                    style "boton"
    key "game_menu" action Show("pausa")

screen encuesta_final():
    modal True
    default acuerdo = [ENCUESTAS["preseleccion"]] * len(ENCUESTAS["escape"])
    default dificultad = ENCUESTAS["preseleccion"]
    default comentario = ""
    $ completa = None not in acuerdo and dificultad is not None
    add Solid("#10292ef5")
    frame:
        align (0.5, 0.5)
        xsize 1220
        padding (26, 20)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 11
            text "Después del juego · Comentario final" size 24 color COLOR_ACENTO
            text ESCALA_ACUERDO size 18
            for indice, item in enumerate(ENCUESTAS["escape"]):
                use fila_escala("escape", indice, item["texto"], acuerdo[indice], "acuerdo", acuerdo)
            text "¿Cómo valorarías la dificultad del juego?" size 24
            hbox:
                spacing 12
                for valor, etiqueta in enumerate(ESCALA_DIFICULTAD, 1):
                    textbutton etiqueta:
                        id ("dificultad_%d" % valor)
                        style "casilla"
                        selected dificultad == valor
                        action SetScreenVariable("dificultad", valor)
            text "¿Qué cambiarías para mejorar la actividad?" size 24
            text "Respuesta opcional · Hasta 500 caracteres" size 18
            frame:
                xfill True
                ysize 120
                padding (18, 12)
                background Solid("#173b41")
                input value ScreenVariableInputValue("comentario") length 500 multiline True size 20
            hbox:
                xalign 1.0
                spacing 20
                if not completa:
                    text "Falta alguna valoración. El comentario es opcional." size 20 yalign 0.5 color COLOR_ACENTO
                textbutton "Continuar":
                    id "continuar"
                    action (Return([(i["id"], v) for i, v in zip(ENCUESTAS["escape"], acuerdo)] + [("dificultad", dificultad), ("mejoras", comentario.strip())]) if completa else None)
                    style "boton"
    key "game_menu" action Show("pausa")

screen pedir_alias():
    modal True
    default alias = ""
    add Solid("#10292ef5")
    frame:
        align (0.5, 0.5)
        xsize 760
        padding (34, 30)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 18
            text "Escribe el alias que te haya indicado el profesorado" size 27
            text "No pongas tu nombre completo." size 21 color COLOR_ACENTO
            frame:
                xfill True
                padding (18, 12)
                background Solid("#173b41")
                input value ScreenVariableInputValue("alias") length 30 size 26
            textbutton "Continuar" action (Return(alias.strip()) if alias.strip() else None) style "boton"
