# Cerraduras: `codigo`, `llave` y `colocar`.

init python:
    def girar_digito(digitos, posicion, paso):
        nuevos = list(digitos)
        nuevos[posicion] = (nuevos[posicion] + paso) % 10
        return nuevos

    def segundos_en_palabras(segundos):
        minutos, resto = divmod(segundos, 60)
        return " ".join(["%d min" % minutos] * bool(minutos) + ["%d s" % resto] * bool(resto or not minutos))

    def probar_cerradura(cerradura, codigo=None):
        """Prueba y registra. `correcta` indica si el código o el objeto son los buenos."""
        resultado = partida.probar(cerradura, codigo)
        anotar_evento("cerradura", objeto=cerradura, decision=resultado,
                      opcion=codigo or JUEGO["cerraduras"][cerradura].get("objeto", ""),
                      correcta=int(resultado in ("abierta", "pendiente")),
                      intento=partida.intentos_cerradura[cerradura])
        return resultado

    def titulos_pendientes(cerradura):
        return ", ".join("«" + JUEGO["retos"][r]["titulo"] + "»" for r in partida.retos_pendientes(cerradura))

    def con_pendientes(textos, cerradura):
        """«{pendientes}» se cambia por los títulos de los retos que faltan."""
        return [{quien: frase.replace("{pendientes}", titulos_pendientes(cerradura))} if quien else frase.replace("{pendientes}", titulos_pendientes(cerradura))
                for quien, frase in estado_partida.frases(textos)]

label abrir_cerradura(cerradura):
    $ datos_cerradura = JUEGO["cerraduras"][cerradura]
    if cerradura in partida.cerraduras:
        if datos_cerradura.get("lleva_a"):
            $ partida.ir_a(datos_cerradura["lleva_a"])
        else:
            $ decir(datos_cerradura.get("texto_abierta") or "Ya está abierto.")
        return
    if datos_cerradura["tipo"] == "codigo":
        $ codigo_probado = "0" * len(datos_cerradura["codigo"])
        $ aviso_cerradura = ""
        $ resultado_cerradura = "codigo_erroneo"
        hide screen notify
        while resultado_cerradura == "codigo_erroneo":
            call screen cerradura_codigo(cerradura, codigo_probado, aviso_cerradura)
            if _return is False:
                return
            $ codigo_probado = _return
            $ resultado_cerradura = probar_cerradura(cerradura, codigo_probado)
            if resultado_cerradura == "codigo_erroneo":
                $ penalizar(AJUSTES["penalizacion_codigo_s"], "codigo", objeto=cerradura)
                $ aviso_cerradura = "No se abre con " + codigo_probado + "."
    else:
        $ resultado_cerradura = probar_cerradura(cerradura)
    if resultado_cerradura == "sin_objeto":
        $ decir(datos_cerradura.get("texto_cerrada") or "Está cerrado. Te falta algo para abrirlo.")
    elif resultado_cerradura == "pendiente":
        $ decir(con_pendientes(datos_cerradura.get("texto_pendiente") or "Encaja, pero todavía no se abre. Antes tienes que resolver: {pendientes}.", cerradura))
    else:
        $ mostrar_fondo()
        $ decir(datos_cerradura.get("texto_abre") or "Se abre.")
        if datos_cerradura.get("guion"):
            call expression datos_cerradura["guion"]
        python:
            for _objeto in datos_cerradura.get("da", ()):
                anunciar_objeto(_objeto)
        if datos_cerradura.get("lleva_a"):
            $ partida.ir_a(datos_cerradura["lleva_a"])
    return

screen cerradura_codigo(cerradura, codigo, aviso):
    modal True
    default digitos = [int(c) for c in codigo]
    $ datos = JUEGO["cerraduras"][cerradura]
    add Solid("#071e22c8")
    frame:
        align (0.5, 0.5)
        xsize 780
        padding (34, 30)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 18
            text tx(datos["nombre"]) size 32
            if datos.get("texto"):
                text tx(datos["texto"]) size 22
            hbox:
                xalign 0.5
                spacing 18
                for posicion in range(len(digitos)):
                    vbox:
                        spacing 6
                        textbutton "▲" id ("subir_%d" % posicion) action SetScreenVariable("digitos", girar_digito(digitos, posicion, 1)) style "boton" xsize 86 text_xalign 0.5
                        frame:
                            xsize 86
                            ysize 86
                            background Solid("#173b41")
                            text str(digitos[posicion]) size 52 align (0.5, 0.5)
                        textbutton "▼" id ("bajar_%d" % posicion) action SetScreenVariable("digitos", girar_digito(digitos, posicion, -1)) style "boton" xsize 86 text_xalign 0.5
            if aviso:
                text tx(aviso) size 23 color COLOR_AVISO
            if reloj.activo and AJUSTES["penalizacion_codigo_s"]:
                text ("Cada código erróneo resta " + segundos_en_palabras(AJUSTES["penalizacion_codigo_s"]) + ".") size 20 color COLOR_ACENTO
            hbox:
                spacing 16
                textbutton "Probar el código" action Return("".join(str(d) for d in digitos)) style "boton"
                textbutton "Cuaderno" action Show("cuaderno") style "boton"
                textbutton "Cerrar" action Return(False) style "boton"
    key "game_menu" action Show("pausa")
