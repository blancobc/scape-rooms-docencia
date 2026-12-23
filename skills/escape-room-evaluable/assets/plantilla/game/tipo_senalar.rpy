# Tipo `senalar`: se pulsa una línea, una celda o una zona del material, a la izquierda.
# A la derecha se ve lo que se ha señalado. Hasta «Comprobar» se puede cambiar.

init python:
    def marcado(paso, identificador):
        return respuesta_paso.get(paso["marca"]) == identificador

    def pulsables(paso):
        return {p["id"]: p["texto"] for p in paso["pulsables"]}

screen respuesta_senalar(paso):
    $ elegida = respuesta_paso.get(paso["marca"])
    if elegida:
        text "Has señalado:" size 19 color COLOR_ACENTO
        frame:
            xmaximum 610
            padding (14, 10)
            background Solid("#173b41")
            text tx_o_codigo(pulsables(paso)[elegida], paso["codigo"]) size 20 font (FUENTE_CODIGO if paso["codigo"] else "DejaVuSans.ttf")
    else:
        text "Pulsa en el material de la izquierda." size 19 color COLOR_ACENTO

# Una línea de texto o de código, o una celda. Todas las que se pulsan miden al menos 32 px de alto.
screen parte_pulsable(paso, identificador, texto, ancho, tamano, tinta, letra, numero="", partir=True, negrita=False):
    $ elegida = marcado(paso, identificador)
    $ se_pulsa = identificador in pulsables(paso)
    button:
        id ("marca_" + identificador)
        xsize ancho
        yminimum medidas_material.ALTO_PULSABLE
        padding (0, 0)
        background (Solid(COLOR_ACENTO) if elegida else (Solid("#31676026") if se_pulsa else None))
        hover_background Solid(COLOR_ACENTO if elegida else "#31676070")
        insensitive_background None
        action SetDict(respuesta_paso, paso["marca"], identificador)
        sensitive se_pulsa
        hbox:
            yalign 0.5
            # La flecha indica lo señalado sin depender del color.
            fixed:
                xysize (medidas_material.ANCHO_NUMERO, 20)
                yalign 0.5
                text ("►" if elegida else numero) size 13 color (COLOR_FONDO if elegida else tinta) align (0.5, 0.5)
            text tx_o_codigo(texto, letra == FUENTE_CODIGO):
                size tamano
                font letra
                bold negrita
                color (COLOR_FONDO if elegida else tinta)
                layout ("tex" if partir else "nobreak")
                yalign 0.5

screen lineas_pulsables(paso, material, ancho, tinta):
    $ codigo = material["tipo"] == "codigo"
    vbox:
        spacing (0 if codigo else 5)
        for numero, linea in enumerate(material["lineas"], 1):
            use parte_pulsable(paso, str(numero), linea, ancho, medidas_material.TAMANO_CODIGO if codigo else material.get("tamano_texto", 20), tinta,
                FUENTE_CODIGO if codigo else "DejaVuSans.ttf", str(numero) if codigo else "", not codigo)

screen tabla_pulsable(paso, material, ancho, tinta):
    $ ancho_columna = ancho // len(material["filas"][0])
    vbox:
        spacing 5
        for numero_fila, fila in enumerate(material["filas"]):
            hbox:
                spacing 5
                for numero_columna, celda in enumerate(fila, 1):
                    use parte_pulsable(paso, "f%dc%d" % (numero_fila, numero_columna), celda, ancho_columna - 5, material.get("tamano_texto", 18), tinta,
                        "DejaVuSans.ttf", "", True, numero_fila == 0)

screen imagen_pulsable(paso, material):
    $ ancho_imagen, alto_imagen, escala = medidas_material.imagen(material)
    fixed:
        xysize (ancho_imagen, alto_imagen)
        add Transform("images/" + material["imagen"], xysize=(ancho_imagen, alto_imagen))
        for zona in paso["zonas"]:
            $ x, y, ancho_zona, alto_zona = [int(n * escala) for n in zona["area"]]
            $ elegida = marcado(paso, zona["id"])
            button:
                id ("marca_" + zona["id"])
                pos (x, y)
                xysize (ancho_zona, alto_zona)
                padding (0, 0)
                background contorno(ancho_zona, alto_zona, 6 if elegida else 2, "#0b1d21")
                foreground contorno(ancho_zona, alto_zona, 4 if elegida else 1, COLOR_ACENTO)
                hover_foreground contorno(ancho_zona, alto_zona, 4, COLOR_ACENTO)
                action SetDict(respuesta_paso, paso["marca"], zona["id"])
                if elegida:
                    frame:
                        align (0.0, 0.0)
                        padding (5, 2)
                        background Solid(COLOR_ACENTO)
                        text "►" size 13 color COLOR_FONDO
                else:
                    null
