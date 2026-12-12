## encuestas.rpy — encuesta previa y posterior (motor; adaptado de escape-room-docente)
## Las preguntas concretas de cada juego van en encuestas_items.rpy.
## En el CSV: evento "encuesta", decision "pre.<clave>" o "post.<clave>",
## opcion = número 1-5 (escalas) o texto (abiertas, puede ir vacío).
##
## Dos formatos (ENCUESTA_MATRIZ en configuracion.rpy):
##   True  -> los ítems de cada escala se muestran juntos en una tabla: pregunta a la
##            izquierda y escala 1-5 a la derecha (bloques de ITEMS_POR_PAGINA filas).
##   False -> una pregunta por pantalla.
## El CSV es idéntico en los dos: una fila por ítem, en el orden de encuestas_items.rpy.

define ESCALA_CONFIANZA = ("Ninguna", "Poca", "Moderada", "Bastante", "Mucha")
define ESCALA_ACUERDO = ("Totalmente en desacuerdo", "En desacuerdo", "Ni de acuerdo ni en desacuerdo", "De acuerdo", "Totalmente de acuerdo")
define ESCALA_DIFICULTAD = ("Muy baja", "Baja", "Adecuada", "Alta", "Muy alta")

init python:
    def guardar_encuesta(fase, clave, valor):
        anotar("encuesta", decision=fase + "." + clave, opcion=str(valor))

    def guardar_bloque(fase, items, respuestas):
        """Guarda una pantalla de matriz en el orden de los ítems."""
        for clave, _texto in items:
            guardar_encuesta(fase, clave, respuestas[clave])

    def paginas_encuesta(items):
        """Reparte los ítems en bloques de ITEMS_POR_PAGINA para la matriz."""
        n = max(1, ITEMS_POR_PAGINA)
        items = list(items)
        return [items[i:i + n] for i in range(0, len(items), n)]

    def bloques_posterior():
        """Pantallas de matriz de la encuesta posterior: (instrucción, ítems, escala)."""
        bloques = []
        for b in paginas_encuesta(ENCUESTA_CONFIANZA):
            bloques.append(("¿Qué seguridad tienes ahora de poder hacer esto?", b, ESCALA_CONFIANZA))
        for b in paginas_encuesta(ENCUESTA_EXPERIENCIA):
            bloques.append(("Indica tu grado de acuerdo.", b, ESCALA_ACUERDO))
        return bloques

    def total_posterior():
        if ENCUESTA_MATRIZ:
            return len(bloques_posterior()) + 1 + len(ENCUESTA_ABIERTAS)
        return len(ENCUESTA_CONFIANZA) + len(ENCUESTA_EXPERIENCIA) + 1 + len(ENCUESTA_ABIERTAS)


label encuesta_previa:
    $ anotar("inicio_encuesta", decision="pre")
    call screen encuesta_intro("Antes de empezar", "Responde con sinceridad: no cuenta para nota. Volverás a responder las mismas preguntas al final para ver tu progreso.")
    $ renpy.dynamic("enc_i", "enc_bloques")
    $ enc_i = 0
    if ENCUESTA_MATRIZ:
        $ enc_bloques = paginas_encuesta(ENCUESTA_CONFIANZA)
        while enc_i < len(enc_bloques):
            call screen encuesta_matriz("Antes del juego", "¿Qué seguridad tienes de poder hacer esto?", enc_bloques[enc_i], ESCALA_CONFIANZA, enc_i + 1, len(enc_bloques))
            $ guardar_bloque("pre", enc_bloques[enc_i], _return)
            $ enc_i += 1
    else:
        while enc_i < len(ENCUESTA_CONFIANZA):
            call screen pregunta_escala("Antes del juego", "¿Qué seguridad tienes de poder hacer esto?", ENCUESTA_CONFIANZA[enc_i][1], ESCALA_CONFIANZA, enc_i + 1, len(ENCUESTA_CONFIANZA))
            $ guardar_encuesta("pre", ENCUESTA_CONFIANZA[enc_i][0], _return)
            $ enc_i += 1
    $ anotar("fin_encuesta", decision="pre")
    return


label encuesta_posterior:
    $ anotar("inicio_encuesta", decision="post")
    call screen encuesta_intro("Antes de terminar", "Unas preguntas rápidas sobre lo que has aprendido y sobre el juego. Las dos últimas son opcionales.")
    $ renpy.dynamic("enc_i", "enc_n", "enc_bloques", "enc_unidad")
    $ enc_n = 0
    $ enc_i = 0
    if ENCUESTA_MATRIZ:
        $ enc_unidad = "Paso"
        $ enc_bloques = bloques_posterior()
        while enc_i < len(enc_bloques):
            $ enc_n += 1
            call screen encuesta_matriz("Después del juego", enc_bloques[enc_i][0], enc_bloques[enc_i][1], enc_bloques[enc_i][2], enc_n, total_posterior())
            $ guardar_bloque("post", enc_bloques[enc_i][1], _return)
            $ enc_i += 1
    else:
        $ enc_unidad = "Pregunta"
        while enc_i < len(ENCUESTA_CONFIANZA):
            $ enc_n += 1
            call screen pregunta_escala("Después del juego", "¿Qué seguridad tienes ahora de poder hacer esto?", ENCUESTA_CONFIANZA[enc_i][1], ESCALA_CONFIANZA, enc_n, total_posterior())
            $ guardar_encuesta("post", ENCUESTA_CONFIANZA[enc_i][0], _return)
            $ enc_i += 1
        $ enc_i = 0
        while enc_i < len(ENCUESTA_EXPERIENCIA):
            $ enc_n += 1
            call screen pregunta_escala("Después del juego", "Indica tu grado de acuerdo.", ENCUESTA_EXPERIENCIA[enc_i][1], ESCALA_ACUERDO, enc_n, total_posterior())
            $ guardar_encuesta("post", ENCUESTA_EXPERIENCIA[enc_i][0], _return)
            $ enc_i += 1
    $ enc_n += 1
    call screen pregunta_escala("Después del juego", "", "¿Cómo valorarías la dificultad del juego?", ESCALA_DIFICULTAD, enc_n, total_posterior(), enc_unidad)
    $ guardar_encuesta("post", "dificultad", _return)
    $ enc_i = 0
    while enc_i < len(ENCUESTA_ABIERTAS):
        $ enc_n += 1
        call screen pregunta_abierta(ENCUESTA_ABIERTAS[enc_i][1], enc_n, total_posterior(), enc_unidad)
        $ guardar_encuesta("post", ENCUESTA_ABIERTAS[enc_i][0], _return)
        $ enc_i += 1
    $ anotar("fin_encuesta", decision="post")
    return


style encuesta_boton is button:
    background Solid("#ffffff")
    hover_background Solid("#d8f0ec")
    xfill True
    xpadding 26
    ypadding 12
style encuesta_boton_text is button_text:
    color "#1d3557"
    hover_color "#1d3557"
    size 28


screen encuesta_intro(titulo, texto):
    modal True
    add Solid("#fdf6ec")
    frame:
        align (0.5, 0.5)
        xsize 1200
        xpadding 50
        ypadding 40
        vbox:
            spacing 26
            text titulo size 46 substitute False
            text texto size 30 substitute False
            textbutton "Empezar" action Return() style "registro_boton"


screen pregunta_escala(fase, instruccion, pregunta, opciones, numero, total, unidad="Pregunta"):
    modal True
    add Solid("#fdf6ec")
    frame:
        align (0.5, 0.5)
        xsize 1300
        xpadding 50
        ypadding 40
        vbox:
            spacing 16
            text "[fase] · [unidad] [numero] de [total]" size 26 color "#2a9d8f"
            if instruccion:
                text instruccion size 28 substitute False
            text pregunta size 34 substitute False
            null height 8
            for valor, etiqueta in enumerate(opciones, 1):
                textbutton "[valor] · [etiqueta]" action Return(valor) style "encuesta_boton"


screen pregunta_abierta(pregunta, numero, total, unidad="Pregunta"):
    modal True
    default respuesta_abierta = ""
    add Solid("#fdf6ec")
    frame:
        align (0.5, 0.5)
        xsize 1300
        xpadding 50
        ypadding 40
        vbox:
            spacing 20
            text "Después del juego · [unidad] [numero] de [total]" size 26 color "#2a9d8f"
            text pregunta size 34 substitute False
            text "Opcional · hasta 500 caracteres" size 24
            frame:
                xfill True
                ysize 200
                xpadding 18
                ypadding 14
                background Solid("#ffffff")
                input value ScreenVariableInputValue("respuesta_abierta") length 500 multiline True size 28 color "#1d3557"
            textbutton "Continuar" action Return(respuesta_abierta.strip()) style "registro_boton"


## ---------- Encuesta en matriz: ítems en filas, escala 1-5 en columnas ----------
## Devuelve {clave: valor}. «Continuar» solo se activa con todas las filas respondidas
## y, hasta pulsarlo, cualquier respuesta se puede cambiar.
## Cada casilla lleva el texto alternativo "<clave> <valor>" (p. ej. "c01 3"): lo lee el
## lector de pantalla y lo usan las pruebas automáticas (click "c01 3").

style matriz_celda is button:
    background Solid("#ffffff")
    hover_background Solid("#d8f0ec")
    selected_background Solid("#2a9d8f")
    selected_hover_background Solid("#21786d")
    xsize 150
    ysize 58
    align (0.5, 0.5)
style matriz_celda_text is button_text:
    color "#1d3557"
    hover_color "#1d3557"
    selected_color "#ffffff"
    selected_hover_color "#ffffff"
    size 28
    bold True
    align (0.5, 0.5)


style matriz_continuar is registro_boton:
    insensitive_background Solid("#b9c6c4")
style matriz_continuar_text is registro_boton_text


screen encuesta_matriz(fase, instruccion, items, escala, numero, total):
    modal True
    default respuestas = {}
    $ faltan = len([1 for it in items if it[0] not in respuestas])
    add Solid("#fdf6ec")
    frame:
        align (0.5, 0.5)
        xsize 1840
        xpadding 40
        ypadding 30
        vbox:
            spacing 8
            text "[fase] · Paso [numero] de [total]" size 26 color "#2a9d8f"
            if instruccion:
                text instruccion size 32 substitute False
            null height 6
            ## Cabecera: niveles de la escala
            hbox:
                null width 844
                for valor, etiqueta in enumerate(escala, 1):
                    vbox:
                        xsize 180
                        text "[valor]" size 26 bold True xalign 0.5 color "#2a9d8f"
                        text etiqueta size 20 xalign 0.5 text_align 0.5 color "#1d3557" substitute False
            ## Filas: un ítem por fila
            for n, it in enumerate(items):
                frame:
                    xfill True
                    xpadding 14
                    ypadding 6
                    background Solid("#f1e7d6" if n % 2 == 0 else "#fbf4e8")
                    hbox:
                        vbox:
                            xsize 830
                            yalign 0.5
                            text it[1] size 26 color "#1d3557" substitute False
                        for valor in range(1, len(escala) + 1):
                            fixed:
                                yalign 0.5
                                xsize 180
                                ysize 66
                                textbutton str(valor):
                                    style "matriz_celda"
                                    action SetDict(respuestas, it[0], valor)
                                    selected respuestas.get(it[0]) == valor
                                    alt it[0] + " " + str(valor)
            null height 10
            hbox:
                spacing 30
                textbutton "Continuar":
                    style "matriz_continuar"
                    action (Return(dict(respuestas)) if faltan == 0 else None)
                if faltan == 1:
                    text "Falta 1 respuesta" size 24 color "#9a6b2f" yalign 0.5
                elif faltan:
                    text "Faltan [faltan] respuestas" size 24 color "#9a6b2f" yalign 0.5
