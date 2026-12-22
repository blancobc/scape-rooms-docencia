# Tipo `tabla`: una opción en cada fila. Las medidas están en medidas_material.py.

screen respuesta_tabla(paso):
    $ medidas = medidas_material.medidas_tabla(paso, partida.repaso)
    if medidas_material.opciones_en_linea(paso) or medidas_material.filas_cortas(paso):
        $ ancho_texto = 440 if medidas_material.opciones_en_linea(paso) else medidas_material.ancho_filas_cortas(paso)
        vbox:
            spacing 8
            for numero_fila, fila in enumerate(paso["filas"]):
                hbox:
                    spacing 14
                    use texto_fila(paso, fila, ancho_texto)
                    use opciones_fila(paso, numero_fila, fila, medidas)
    else:
        vbox:
            spacing medidas["entre_filas"]
            for numero_fila, fila in enumerate(paso["filas"]):
                vbox:
                    spacing medidas["bajo_texto"]
                    use texto_fila(paso, fila, medidas_material.ANCHO_TABLA)
                    use opciones_fila(paso, numero_fila, fila, medidas)

screen texto_fila(paso, fila, ancho):
    text tx_o_codigo(fila["texto"], paso.get("codigo")) size 20 font (FUENTE_CODIGO if paso.get("codigo") else "DejaVuSans.ttf") min_width ancho xmaximum ancho yalign 0.5

screen opciones_fila(paso, numero_fila, fila, medidas):
    hbox:
        box_wrap True
        spacing medidas_material.SEPARACION_OPCIONES
        box_wrap_spacing medidas_material.SEPARACION_LINEAS_OPCIONES
        for numero_opcion, opcion in enumerate(paso["opciones"]):
            textbutton tx(opcion):
                id ("fila_%d_%d" % (numero_fila, numero_opcion))
                style "casilla"
                padding (medidas_material.MARGEN_OPCION, medidas["margen_opcion"])
                text_size medidas_material.tamano_opcion(paso)
                selected respuesta_paso.get(fila["id"]) == opcion
                action SetDict(respuesta_paso, fila["id"], opcion)
