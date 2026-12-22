# Resumen de resultados, después de la encuesta final. El contenido sale de resumen_partida.py.

define COLOR_SUPERADO = "#7ee0a1"
define MARCAS_ESTADO = {"superado": ("✓", COLOR_SUPERADO), "no_superado": ("✗", COLOR_AVISO), "sin_terminar": ("○", COLOR_ACENTO)}

init python:
    def concepto_inicial(conceptos):
        """Se abre por lo primero que hay que repasar."""
        return next((n for n, c in enumerate(conceptos) if c["estado"] != "superado"), 0)

screen marca_estado(estado, tamano=26):
    $ marca, color_marca = MARCAS_ESTADO[estado]
    text marca size tamano color color_marca min_width 26 yalign 0.5

screen resumen_final(conceptos):
    modal True
    default elegido = concepto_inicial(conceptos)
    add Solid("#10292ef5")
    frame:
        id "marco_resumen"
        align (0.5, 0.5)
        xsize (1220 if partida.repaso else 860)
        padding (28, 22)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 14
            vbox:
                spacing 2
                text "Resumen de tu partida" size 32
                text ("Pulsa cada concepto para ver tus errores y las soluciones." if partida.repaso else "Cómo te ha ido con cada concepto.") size 20 color COLOR_ACENTO
            if partida.repaso:
                hbox:
                    spacing 22
                    viewport:
                        id "lista_conceptos"
                        xysize (370, 510)
                        mousewheel True
                        vbox:
                            spacing 8
                            for n, concepto in enumerate(conceptos):
                                button:
                                    id ("concepto_%d" % n)
                                    xsize 370
                                    padding (14, 10)
                                    background Solid("#316760" if n == elegido else "#173b41")
                                    hover_background Solid("#316760")
                                    action [SetScreenVariable("elegido", n), Function(al_principio)]
                                    use fila_concepto(concepto, 290)
                    use detalle_concepto(conceptos[elegido])
            else:
                vbox:
                    spacing 8
                    for concepto in conceptos:
                        frame:
                            xfill True
                            padding (16, 10)
                            background Solid("#173b41")
                            use fila_concepto(concepto, 700)
            textbutton "Seguir" id "cerrar_resumen" action Return() style "boton" xalign 1.0
    key "game_menu" action Show("pausa")

init python:
    def al_principio():
        panel = renpy.get_widget("resumen_final", "detalle_concepto")
        if panel is not None:
            panel.yadjustment.change(0)

screen fila_concepto(concepto, ancho):
    hbox:
        spacing 10
        use marca_estado(concepto["estado"])
        vbox:
            text tx(concepto["nombre"]) size 21 xmaximum ancho
            text concepto["detalle"] size 17 color COLOR_ACENTO

screen detalle_concepto(concepto):
    viewport:
        id "detalle_concepto"
        xysize (772, 510)
        mousewheel True
        draggable True
        scrollbars "vertical"
        vscrollbar_xsize 10
        vscrollbar_base_bar Solid("#173b41")
        vscrollbar_thumb Solid(COLOR_ACENTO)
        vscrollbar_unscrollable "hide"
        vbox:
            xsize 748
            spacing 14
            for reto in concepto["retos"]:
                hbox:
                    spacing 10
                    use marca_estado(reto["estado"], 24)
                    text ("%s · %s" % (tx(reto["titulo"]), resumen_partida.ESTADOS[reto["estado"]])) size 24 yalign 0.5
                for fallado in reto["pasos"]:
                    use paso_fallado(fallado)
                vbox:
                    spacing 4
                    text "Solución razonada" size 19 color COLOR_ACENTO
                    text tx(reto["solucion"]) size 21

screen paso_fallado(fallado):
    frame:
        xfill True
        padding (18, 14)
        background Solid("#173b41")
        vbox:
            spacing 14
            text ((("Paso %d · " % fallado["numero"]) if fallado["de"] > 1 else "") + tx(fallado["paso"]["pregunta"])) size 19 color COLOR_ACENTO
            for error in fallado["errores"]:
                vbox:
                    spacing 6
                    text error["titulo"] size 17 color COLOR_AVISO
                    for dada in error["respuestas"]:
                        use respuesta_enmarcada(fallado["paso"], dada["texto"], dada["respuesta"], dada["mal"])
                    text tx(error["explicacion"]) size 20
            if fallado["agotado"]:
                vbox:
                    spacing 6
                    text "Respuesta correcta" size 17 color COLOR_SUPERADO
                    use respuesta_enmarcada(fallado["paso"], fallado["paso"]["texto_correcto"], fallado["paso"].get("correctas", [None])[0])

screen respuesta_enmarcada(paso, texto, respuesta, mal=()):
    frame:
        xfill True
        padding (12, 8)
        background Solid(COLOR_FONDO)
        use respuesta_escrita(paso, texto, respuesta, 680, 19, mal)
