# Tipo `completar`: piezas en los huecos de un texto, un código o una imagen.
# Se pulsa un hueco y después una pieza.

init python:
    def poner_pieza(paso, hueco, pieza):
        """Con una lista común, cada pieza se usa una vez: al ponerla en otro hueco, se mueve."""
        if paso.get("comunes") and not paso.get("repetir"):
            for otro in paso["huecos"]:
                if respuesta_paso.get(otro["id"]) == pieza:
                    respuesta_paso[otro["id"]] = None
        respuesta_paso[hueco] = pieza

    def hueco_siguiente(paso, actual):
        """El siguiente que sigue vacío; si no queda ninguno, el mismo."""
        ids = [h["id"] for h in paso["huecos"]]
        n = ids.index(actual)
        return next((i for i in ids[n + 1:] + ids[:n] if respuesta_paso.get(i) is None), actual)

    def pulsar_pieza(paso, hueco, pieza):
        # Al pasar a otro hueco cambian las piezas: la segunda pulsación de un doble clic no debe usarlas.
        if hueco_siguiente(paso, hueco) != hueco:
            guarda.nueva_pantalla()
        poner_pieza(paso, hueco, pieza)

    def texto_pieza(pieza, es_codigo=False):
        return tx_o_codigo(pieza, es_codigo) if pieza else "nada"

    def sin_partir(texto, es_codigo):
        """Los espacios del principio y del final de un trozo tienen que ocupar su sitio."""
        return tx_o_codigo(texto, es_codigo).replace(" ", "\u00a0")

screen hueco(paso, datos, activo, tamano, ancho, veces=0):
    $ puesta = respuesta_paso.get(datos["id"])
    $ elegido = activo == datos["id"]
    $ mal = esta_mal(paso, datos["id"])
    $ fondo_elegido = COLOR_MAL_ACTIVO if mal else COLOR_ACENTO
    button:
        id ("hueco_" + datos["id"] + ("_%d" % veces if veces else ""))
        xminimum ancho
        xmaximum medidas_material.ANCHO_MAXIMO_HUECO
        yminimum medidas_material.ALTO_HUECO
        padding (medidas_material.MARGEN_HUECO, 3)
        background Solid(fondo_elegido if elegido else COLOR_MAL if mal else "#316760")
        hover_background Solid(fondo_elegido if elegido else "#a84040" if mal else "#3f8077")
        foreground (sello_mal(paso, datos["id"], COLOR_FONDO if elegido else COLOR_TEXTO) if mal else None)
        action SetVariable("hueco_activo", datos["id"])
        if puesta is None:
            text "?" size tamano color (COLOR_FONDO if elegido else COLOR_TEXTO) align (0.5, 0.5)
        else:
            text (sin_partir(puesta, True) if paso["codigo"] and puesta else texto_pieza(puesta)):
                size tamano
                color (COLOR_FONDO if elegido else COLOR_TEXTO)
                font (FUENTE_CODIGO if paso["codigo"] else "DejaVuSans.ttf")
                italic (not puesta)
                layout ("nobreak" if paso["codigo"] else "tex")
                align (0.5, 0.5)

screen respuesta_completar(paso):
    $ activo = hueco_activo or paso["huecos"][0]["id"]
    $ huecos = {h["id"]: h for h in paso["huecos"]}
    if paso.get("imagen"):
        $ ancho_imagen, alto_imagen, escala = medidas_material.ajustar(paso["tamano"], medidas_material.ANCHO_PLANTILLA, medidas_material.ALTO_IMAGEN_PLANTILLA)
        fixed:
            xysize (ancho_imagen, alto_imagen)
            add Transform("images/" + paso["imagen"], xysize=(ancho_imagen, alto_imagen))
            for datos in paso["huecos"]:
                fixed:
                    pos (int(datos["x"] * escala), int(datos["y"] * escala))
                    anchor (0.5, 0.5)
                    fit_first True
                    use hueco(paso, datos, activo, 17, 44)
    else:
        $ tamano = medidas_material.plantilla_codigo(paso)[0] if paso["codigo"] else 21
        $ vistos = {}
        vbox:
            spacing (2 if paso["codigo"] else 8)
            for linea in paso["plantilla"]:
                if not linea:
                    null height 16
                hbox:
                    box_wrap not paso["codigo"]
                    box_wrap_spacing 4
                    for palabra in linea:
                        hbox:
                            yminimum (medidas_material.ALTO_HUECO - 6 if paso["codigo"] else medidas_material.ALTO_HUECO)
                            for clase, valor in palabra:
                                if clase == "hueco":
                                    $ vistos[valor] = vistos.get(valor, -1) + 1
                                    use hueco(paso, huecos[valor], activo, tamano, medidas_material.ancho_hueco(huecos[valor]["piezas"], tamano) if paso["codigo"] else medidas_material.ANCHO_MINIMO_HUECO, vistos[valor])
                                else:
                                    text sin_partir(valor, paso["codigo"]) size tamano font (FUENTE_CODIGO if paso["codigo"] else "DejaVuSans.ttf") layout "nobreak" yalign 0.5
    if len(paso["huecos"]) > 1:
        text "Pulsa un hueco y después la pieza que va en él." size medidas_material.TAMANO_AYUDA color COLOR_ACENTO
    hbox:
        box_wrap True
        spacing medidas_material.SEPARACION_PIEZAS
        box_wrap_spacing medidas_material.SEPARACION_PIEZAS
        for numero, pieza in enumerate(huecos[activo]["piezas"]):
            $ usada = paso.get("comunes") and not paso.get("repetir") and pieza in [respuesta_paso.get(h) for h in huecos if h != activo]
            button:
                id ("pieza_%d" % numero)
                style "casilla"
                xmaximum medidas_material.ANCHO_MAXIMO_PIEZA
                selected respuesta_paso.get(activo) == pieza
                action [Function(pulsar_pieza, paso, activo, pieza), SetVariable("hueco_activo", hueco_siguiente(paso, activo))]
                text texto_pieza(pieza, paso["codigo"]):
                    style "casilla_text"
                    size 20
                    color ("#8fa5a3" if usada else (COLOR_FONDO if respuesta_paso.get(activo) == pieza else COLOR_TEXTO))
                    font (FUENTE_CODIGO if paso["codigo"] and pieza else "DejaVuSans.ttf")
                    italic (not pieza)
