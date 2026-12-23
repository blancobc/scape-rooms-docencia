# Tipo `ordenar`: se pulsan los elementos en orden y ocupan los puestos de arriba. La lista
# de abajo no cambia de sitio al usarla: un doble clic no coloca también el siguiente.
# Cuando están todos colocados se oculta, porque ya no se puede pulsar nada en ella.

init python:
    def puesto_de(elemento):
        return next((n for n, e in respuesta_paso.items() if e == elemento), None)

    def primer_puesto(paso):
        return next((n for n in range(1, len(paso["elementos"]) + 1) if not respuesta_paso.get(n)), None)

    def colocar_elemento(paso, elemento):
        puesto = primer_puesto(paso)
        if puesto and puesto_de(elemento) is None:
            respuesta_paso[puesto] = elemento
            if primer_puesto(paso) is None:
                # La lista de abajo desaparece: la segunda pulsación de un doble clic no debe tocar otra cosa.
                guarda.nueva_pantalla()

screen respuesta_ordenar(paso):
    $ letra = FUENTE_CODIGO if paso["codigo"] else "DejaVuSans.ttf"
    $ tamano = 16 if paso["codigo"] else 19
    $ alto_fila = medidas_material.alto_fila_orden(paso)
    $ textos = {e["id"]: e["texto"] for e in paso["elementos"]}
    vbox:
        spacing medidas_material.SEPARACION_ORDEN
        vbox:
            spacing 4
            for n in range(1, len(paso["elementos"]) + 1):
                $ puesta = respuesta_paso.get(n)
                $ mal = bool(puesta) and esta_mal(paso, puesta)
                $ tinta = COLOR_TEXTO if mal else COLOR_FONDO
                button:
                    id ("puesto_%d" % n)
                    xsize 610
                    yminimum alto_fila
                    padding (12, 4)
                    background Solid(COLOR_MAL if mal else COLOR_ACENTO)
                    hover_background Solid("#a84040" if mal else "#c9f5e8")
                    foreground (sello_mal(paso, puesta) if mal else None)
                    insensitive_background Solid("#173b4188")
                    action SetDict(respuesta_paso, n, None)
                    sensitive bool(puesta)
                    hbox:
                        spacing 12
                        yalign 0.5
                        text ("%d." % n) size 19 color (tinta if puesta else COLOR_ACENTO) min_width 24 yalign 0.5
                        if puesta:
                            text tx_o_codigo(textos[puesta], paso["codigo"]) size tamano font letra color tinta yalign 0.5
        # Tras un error ya se sabe cómo funciona, y el aviso necesita ese sitio.
        if not aviso_paso:
            text "Pulsa los elementos en orden. Para quitar uno, púlsalo arriba." size medidas_material.TAMANO_AYUDA color COLOR_ACENTO
        if primer_puesto(paso) is not None:
            vbox:
                spacing 4
                for elemento in paso["elementos"]:
                    $ puesto = puesto_de(elemento["id"])
                    button:
                        id ("elemento_" + elemento["id"])
                        xsize 610
                        yminimum alto_fila
                        padding (12, 4)
                        background Solid("#173b41")
                        hover_background Solid("#316760")
                        insensitive_background Solid("#12282d")
                        action Function(colocar_elemento, paso, elemento["id"])
                        sensitive puesto is None
                        text tx_o_codigo(elemento["texto"], paso["codigo"]) size tamano font letra color ("#7d8d8f" if puesto else COLOR_TEXTO) yalign 0.5
