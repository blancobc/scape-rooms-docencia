# Un reto: material a la izquierda y el paso en curso a la derecha.
# Cada tipo de paso aporta una pantalla `respuesta_<tipo>` que rellena `respuesta_paso`.

init python:
    import medidas_material

    def imagen_soporte(material, ancho, alto):
        soporte = material.get("soporte")
        return Transform("images/" + soporte["archivo"], xysize=(ancho, alto)) if soporte else Solid("#173b41")

    def corregir_paso(reto, indice):
        """Corrige y registra. Devuelve (resultado, aviso). El resultado es "acierto", "agotado",
        si en repaso no quedan intentos, o "", si se sigue en el paso."""
        paso = JUEGO["retos"][reto]["pasos"][indice]
        try:
            r = correccion.corregir(paso, respuesta_paso)
        except correccion.RespuestaNoValida as aviso:
            store.respuesta_corregida = store.marcas_paso = None
            return "", str(aviso)
        store.respuesta_corregida = dict(respuesta_paso)
        store.marcas_paso = None if r["correcta"] else correccion.marcas_de_fallo(paso, respuesta_paso, partida.repaso)
        if marcas_paso:
            store.hueco_activo = marcas_paso["foco"][0]
        if partida.repetida(reto, indice, r["opcion"]):
            return "", correccion.AVISO_REPETIDA
        registro_actual.sala = partida.sala
        registro_actual.respuesta(reto, indice + 1, r["opcion"], r["correcta"], tipo_respuesta=paso["tipo"],
                                  respuesta_texto=r["texto"], error_tipo=r["error"])
        if r["correcta"]:
            return "acierto", ""
        partida.anotar_fallo(reto, indice, respuesta_paso, r["opcion"], r["error"])
        if partida.agotado(reto, indice):
            return "agotado", ""
        return "", correccion.aviso_de_fallo(paso, r["error"], marcas_paso, partida.repaso)

    def esta_mal(paso, parte):
        return correccion.sigue_marcada(paso, marcas_paso, parte, respuesta_paso, respuesta_corregida)

    def sello_mal(paso, parte, color=COLOR_TEXTO):
        """Lo que se dibuja encima de una parte que está mal: una ✗ en la esquina y, si el mensaje
        habla de ella y no de todas, un borde. No ocupa sitio, así que nada cambia de tamaño."""
        piezas = []
        con_borde = marcas_paso["borde"] and parte in marcas_paso["foco"]
        if con_borde:
            for grosor, tono in ((4, COLOR_FONDO), (3, COLOR_BORDE)):
                piezas += [Transform(Solid(tono), ysize=grosor, yalign=y) for y in (0.0, 1.0)]
                piezas += [Transform(Solid(tono), xsize=grosor, xalign=x) for x in (0.0, 1.0)]
        piezas.append(Text("✗", size=14, bold=True, color=color, align=(1.0, 0.0), offset=((-4, 1) if con_borde else (-1, -2))))
        return Fixed(*piezas)

    def con_marcas(texto):
        """Las partes que `legible` ha señalado, con una ✗ y en otro color."""
        return texto.replace(correccion.ABRE_MAL, "{color=%s}✗\u00a0" % COLOR_AVISO).replace(correccion.CIERRA_MAL, "{/color}")

    def aviso_al_entrar(reto, indice):
        """Los intentos gastados siguen contando al salir y volver."""
        return correccion.QUEDA_UNO if partida.repaso and partida.intentos_restantes(reto, indice) == 1 else ""

    def progreso_paso(reto, indice):
        """«Paso 1 de 2 · Intento 1 de 2», con lo que haga falta."""
        total = len(JUEGO["retos"][reto]["pasos"])
        partes = ["Paso %d de %d" % (indice + 1, total)] if total > 1 else []
        if partida.repaso:
            maximo = estado_partida.INTENTOS_REPASO
            # Mientras se sale de la pantalla tras el último fallo, no hay un intento más.
            partes.append("Intento %d de %d" % (min(maximo, maximo - partida.intentos_restantes(reto, indice) + 1), maximo))
        return " · ".join(partes)

    RETO_TERMINADO = "Este reto ya está terminado. Al final de la partida verás la solución."

    def texto_recompensa(recompensa):
        partes = []
        if recompensa.get("texto"):
            partes.append(recompensa["texto"])
        if recompensa.get("digitos"):
            digitos = " y ".join(str(d) for d in recompensa["digitos"])
            descripcion = " (%s)" % recompensa["descripcion"] if recompensa.get("descripcion") else ""
            partes.append(("Dígitos" if len(recompensa["digitos"]) > 1 else "Dígito") + ": " + digitos + descripcion + ".")
        if recompensa.get("informacion"):
            partes.append(recompensa["informacion"])
        for objeto in recompensa.get("objetos", ()):
            partes.append("Consigues: " + JUEGO["objetos"][objeto]["nombre"] + ".")
        return "\n".join(partes)

    def empezar_paso(reto, indice):
        """Respuesta de partida: vacía, la que trae el paso o, si la conserva, la que se dejó a medias."""
        paso = JUEGO["retos"][reto]["pasos"][indice]
        store.hueco_activo = None
        store.respuesta_corregida = store.marcas_paso = None
        # Los campos de texto necesitan un valor inicial.
        store.respuesta_paso = dict(paso.get("inicial") or {c["id"]: "" for c in paso.get("campos", ())})
        if (reto, indice) in partida.borradores:
            respuesta, corregida = partida.borradores[reto, indice]
            store.respuesta_paso = dict(respuesta)
            store.respuesta_corregida = corregida

    def guardar_borrador(reto, indice):
        if JUEGO["retos"][reto]["pasos"][indice].get("conserva"):
            partida.borradores[reto, indice] = (dict(respuesta_paso), respuesta_corregida)

    def pantalla_paso(reto, indice):
        """Una extensión puede traer la suya: recibe (reto, índice, aviso, superado)."""
        return JUEGO["retos"][reto]["pasos"][indice].get("pantalla", "reto")

    def aviso_otra_zona(reto):
        paso = JUEGO["retos"][reto]["pasos"][partida.paso_actual(reto)]
        sala, zona = paso["zona"].split(".")
        return paso.get("texto_otra_zona") or "Este reto sigue en otro sitio: %s." % JUEGO["salas"][sala]["zonas"][zona]["etiqueta"]

    def estado_en_zona(reto, textos):
        """Lo que se lee junto a cada reto en la lista de una zona."""
        if reto not in partida.retos:
            return textos["pendiente"]
        superado = textos["superado" if partida.superado(reto) else "no_superado"]
        digitos = JUEGO["retos"][reto].get("recompensa", {}).get("digitos")
        if not digitos:
            return superado
        descripcion = JUEGO["retos"][reto]["recompensa"].get("descripcion")
        return "%s · %s %s" % (superado, "dígitos" if len(digitos) > 1 else "dígito", " y ".join(str(d) for d in digitos)) + (" (%s)" % descripcion if descripcion else "")

# `zona` es la zona pulsada cuando el paso no se hace donde se estudia el reto.
label estudiar_reto(reto, zona=None):
    if reto in partida.retos:
        $ decir("Ya has superado este reto." if partida.superado(reto) else RETO_TERMINADO)
        return
    if partida.sigue_en_otra_zona(reto, zona):
        $ decir(aviso_otra_zona(reto))
        return
    $ registro_actual.sala = partida.sala
    $ registro_actual.empezar_reto(reto)
    hide screen notify
    $ datos_reto = JUEGO["retos"][reto]
    while reto not in partida.retos and not partida.sigue_en_otra_zona(reto, zona):
        $ indice_paso = partida.paso_actual(reto)
        $ paso_reto = datos_reto["pasos"][indice_paso]
        $ empezar_paso(reto, indice_paso)
        $ aviso_paso = aviso_al_entrar(reto, indice_paso)
        $ resultado_paso = ""
        while not resultado_paso:
            call screen expression pantalla_paso(reto, indice_paso) pass (reto, indice_paso, aviso_paso)
            if _return is False:
                $ guardar_borrador(reto, indice_paso)
                return
            $ resultado_paso, aviso_paso = corregir_paso(reto, indice_paso)
        $ guardar_borrador(reto, indice_paso)
        $ acierto_paso = resultado_paso == "acierto"
        $ ganadas = partida.superar_paso(reto) if acierto_paso else partida.dejar_paso(reto)
        if acierto_paso and paso_reto.get("ver_acierto"):
            call screen expression pantalla_paso(reto, indice_paso) pass (reto, indice_paso, "", True)
        # La conclusión explica la respuesta: si no se ha acertado, espera al resumen final.
        $ conclusion_paso = " ".join(t for t in (paso_reto.get("conclusion") if acierto_paso else "", paso_reto.get("siguiente")) if t)
        if reto not in partida.retos and not acierto_paso:
            call screen respuesta_correcta(reto, indice_paso, paso_reto.get("siguiente", ""))
        elif reto not in partida.retos:
            call screen tarjeta("%s · Paso %d de %d" % (datos_reto["titulo"], indice_paso + 1, len(datos_reto["pasos"])), "Correcto", conclusion_paso, "Seguir", COLOR_ACENTO)
    if reto not in partida.retos:
        return
    $ registro_actual.terminar_reto(reto, partida.superado(reto))
    $ recompensa_reto = "\n".join(texto_recompensa(r) for origen, _t, r in ganadas if origen == reto)
    if partida.superado(reto):
        call screen tarjeta("Reto superado", datos_reto["titulo"], "\n\n".join(t for t in (conclusion_paso, recompensa_reto) if t), "Seguir", COLOR_ACENTO)
    else:
        $ resultado_ultimo = "Este paso sí es correcto. " + conclusion_paso if acierto_paso else "No es correcto y no quedan intentos."
        call screen tarjeta("Reto no superado", datos_reto["titulo"], "\n\n".join(t for t in (resultado_ultimo.strip(), recompensa_reto, "La partida sigue. Al final verás la explicación.") if t), "Seguir")
    call entregar_recompensas(reto, ganadas)
    return

# Zona en la que se hace el segundo paso de uno o varios retos.
label elegir_paso(clave, textos):
    if not partida.retos_en(clave):
        $ decir(textos["vacio"])
        return
    call screen lista_pasos(clave, textos)
    if _return is False:
        return
    if _return not in partida.retos:
        call estudiar_reto(_return, clave)
        return
    if not partida.superado(_return):
        $ decir(RETO_TERMINADO)
        return
    $ reto_revisado = _return
    $ indice_revisado = next(n for n, p in enumerate(JUEGO["retos"][reto_revisado]["pasos"]) if p.get("zona") == clave)
    $ empezar_paso(reto_revisado, indice_revisado)
    call screen expression pantalla_paso(reto_revisado, indice_revisado) pass (reto_revisado, indice_revisado, "", True)
    return

screen lista_pasos(clave, textos):
    modal True
    add Solid("#071e22c8")
    frame:
        align (0.5, 0.5)
        xsize 860
        padding (34, 30)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 14
            text tx(textos["titulo"]) size 32
            text tx(textos["pregunta"]) size 22 color COLOR_ACENTO
            for reto in partida.retos_en(clave):
                textbutton tx(JUEGO["retos"][reto]["titulo"] + " · " + estado_en_zona(reto, textos)):
                    id ("paso_" + reto)
                    action Return(reto)
                    style "boton"
                    text_size 21
                    xfill True
            textbutton "Cerrar" action Return(False) style "boton"
    key "game_menu" action Show("pausa")

label entregar_recompensas(reto, ganadas):
    while ganadas:
        $ origen_recompensa, titulo_recompensa, datos_recompensa = ganadas[0]
        $ ganadas = ganadas[1:]
        if datos_recompensa.get("guion"):
            $ mostrar_fondo(principal=True)
            call expression datos_recompensa["guion"]
        if origen_recompensa != reto:
            call screen tarjeta("Sala completada", titulo_recompensa, texto_recompensa(datos_recompensa), "Seguir", COLOR_ACENTO)
        python:
            for _objeto in datos_recompensa.get("objetos", ()):
                anunciar_objeto(_objeto)
    if not partida.terminada():
        $ mostrar_fondo()
    return

# Una respuesta para leerla: la correcta, o la que dio el jugador. En `completar` con imagen se
# dibujan las piezas en su sitio; en los demás tipos basta con el texto.
screen respuesta_escrita(paso, texto, respuesta=None, ancho=680, tamano=21, mal=()):
    if paso["tipo"] == "completar" and paso.get("imagen") and respuesta:
        $ ancho_imagen, alto_imagen, escala = medidas_material.ajustar(paso["tamano"], min(ancho, medidas_material.ANCHO_PLANTILLA), medidas_material.ALTO_IMAGEN_PLANTILLA)
        fixed:
            xysize (ancho_imagen, alto_imagen)
            add Transform("images/" + paso["imagen"], xysize=(ancho_imagen, alto_imagen))
            for datos in paso["huecos"]:
                frame:
                    pos (int(datos["x"] * escala), int(datos["y"] * escala))
                    anchor (0.5, 0.5)
                    padding (8, 4)
                    background Solid(COLOR_MAL if datos["id"] in mal else "#316760")
                    text (("✗\u00a0" if datos["id"] in mal else "") + texto_pieza(respuesta[datos["id"]])) size 17
    else:
        text con_marcas(tx_o_codigo(texto, paso.get("codigo") or paso["tipo"] == "escribir")):
            size (16 if paso.get("codigo") else tamano)
            font (FUENTE_CODIGO if paso.get("codigo") else "DejaVuSans.ttf")
            xmaximum ancho

# En repaso, al agotar los intentos de un paso que no es el último: el siguiente suele partir de
# la respuesta. No se explica.
screen respuesta_correcta(reto, indice, siguiente):
    modal True
    $ datos = JUEGO["retos"][reto]
    $ paso = datos["pasos"][indice]
    add Solid("#071e227c")
    frame:
        id "marco_respuesta"
        align (0.5, 0.5)
        xsize 780
        padding (38, 30)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 16
            text ("%s · Paso %d de %d" % (tx(datos["titulo"]), indice + 1, len(datos["pasos"]))) color COLOR_ACENTO size 22
            text "No quedan intentos" size 34
            text "La respuesta correcta es:" size 23
            frame:
                xfill True
                padding (18, 14)
                background Solid("#173b41")
                use respuesta_escrita(paso, paso["texto_correcto"], paso.get("correctas", [None])[0], 660)
            text ("La explicación la verás al final de la partida." + (" " + tx(siguiente) if siguiente else "")) size 22
            textbutton "Seguir" action [Function(registrar_boton, "Seguir"), Return()] style "boton"
    key "game_menu" action Show("pausa")

screen material_reto(material, paso):
    $ se_senala = paso["tipo"] == "senalar"
    if se_senala:
        $ material = medidas_material.para_senalar(material)
    $ ancho, alto, margen = medidas_material.caja(material)
    $ ancho_texto, alto_texto = ancho - margen[0] - margen[2], alto - margen[1] - margen[3]
    $ tinta = "#2b2520" if material.get("soporte") else COLOR_TEXTO
    $ ancho_contenido = ancho_texto
    $ margen_marca = medidas_material.ANCHO_NUMERO if se_senala and material["tipo"] != "imagen" else 0
    if material["tipo"] == "codigo":
        $ tamano_codigo = medidas_material.TAMANO_CODIGO if se_senala else medidas_material.codigo(material)[0]
        $ ancho_contenido = max(ancho_texto, medidas_material.ancho_codigo(material["texto"], tamano_codigo))
    fixed:
        xysize (ancho, alto)
        add imagen_soporte(material, ancho, alto)
        viewport:
            id "panel_material"
            # Al señalar, el número de línea y la marca ocupan parte del margen.
            pos (margen[0] - margen_marca, margen[1])
            xysize (ancho_texto + margen_marca, alto_texto)
            child_size (ancho_contenido + margen_marca, None)
            mousewheel True
            draggable True
            vbox:
                spacing 10
                if material.get("titulo"):
                    text tx(material["titulo"]) size 20 bold True color tinta xoffset margen_marca
                if se_senala and material["tipo"] == "imagen":
                    use imagen_pulsable(paso, material)
                    if material.get("texto"):
                        text tx(material["texto"]) size 18 color tinta
                elif se_senala and material["tipo"] == "tabla":
                    use tabla_pulsable(paso, material, ancho_texto + margen_marca, tinta)
                    if material.get("texto"):
                        text tx(material["texto"]) size 18 color tinta xoffset margen_marca xmaximum ancho_texto
                elif se_senala:
                    use lineas_pulsables(paso, material, ancho_contenido + margen_marca, tinta)
                elif material["tipo"] == "codigo":
                    text tal_cual(material["texto"]) size tamano_codigo color tinta font FUENTE_CODIGO layout "nobreak"
                elif material["tipo"] == "texto":
                    text tx(material["texto"]) size material.get("tamano_texto", 20) color tinta
                elif material["tipo"] == "imagen":
                    add Transform("images/" + material["imagen"], xsize=ancho_texto, ysize=alto_texto - 60, fit="contain")
                    if material.get("texto"):
                        text tx(material["texto"]) size 18 color tinta
                elif material["tipo"] == "tabla":
                    $ columnas = len(material["filas"][0])
                    $ ancho_columna = (ancho_texto) // columnas
                    for numero_fila, fila in enumerate(material["filas"]):
                        hbox:
                            for celda in fila:
                                fixed:
                                    xsize ancho_columna
                                    yfit True
                                    text tx(celda) size material.get("tamano_texto", 18) color tinta bold (numero_fila == 0) xmaximum ancho_columna - 12
                    if material.get("texto"):
                        text tx(material["texto"]) size 18 color tinta
        # Las barras van en los márgenes, para no quitar sitio al texto, y solo se ven si hacen falta.
        vbar:
            value YScrollValue("panel_material")
            pos (ancho - 8, margen[1])
            xanchor 1.0
            xysize (10, alto_texto)
            base_bar Solid("#173b41")
            thumb Solid(COLOR_ACENTO)
            unscrollable "hide"
        bar:
            value XScrollValue("panel_material")
            pos (margen[0], alto - 8)
            yanchor 1.0
            xysize (ancho_texto, 10)
            base_bar Solid("#173b41")
            thumb Solid(COLOR_ACENTO)
            unscrollable "hide"

# Si la respuesta ya no es la que se corrigió, el aviso lo dice: si no, parece que habla de la nueva.
# Va con letra más pequeña, para ocupar lo mismo, y se reserva el sitio del mayor de los dos
# textos: nada se mueve al contestar.
screen aviso_respuesta(aviso, paso=None):
    $ anterior = respuesta_corregida is not None and respuesta_paso != respuesta_corregida
    $ texto_anterior = tx(correccion.aviso_anterior(aviso, partida.repaso))
    frame:
        padding (16, medidas_material.MARGEN_AVISO)
        background Solid("#1c2b2f" if anterior else "#3a2626")
        fixed:
            xsize medidas_material.ANCHO_AVISO
            yfit True
            if anterior:
                text tx(aviso) size medidas_material.TAMANO_AVISO color "#0000"
                $ aviso_corto = correccion.aviso_sin_marca(paso, marcas_paso, aviso, respuesta_paso, respuesta_corregida)
                text tx(correccion.aviso_anterior(aviso_corto, partida.repaso)) size medidas_material.TAMANO_AVISO_ANTERIOR color COLOR_AVISO_ANTERIOR
            else:
                text tx(aviso) id "aviso_actual" size medidas_material.TAMANO_AVISO color COLOR_AVISO
                if respuesta_corregida is not None:
                    text texto_anterior size medidas_material.TAMANO_AVISO_ANTERIOR color "#0000"

screen reto(reto_id, indice, aviso):
    modal True
    $ datos = JUEGO["retos"][reto_id]
    $ paso = datos["pasos"][indice]
    add Solid("#0b1d21")
    # Entre el título y el contenido queda libre la franja de los avisos del reloj.
    text tx(datos["titulo"]) xpos 30 ypos 14 size 28
    text progreso_paso(reto_id, indice) xpos 1080 xanchor 1.0 ypos 20 size 21 color COLOR_ACENTO
    fixed:
        pos (30, 116)
        # Un paso puede traer su propio material.
        use material_reto(paso.get("material") or datos["material"], paso)
    viewport:
        id "panel_paso"
        pos (610, 116)
        xysize (640, medidas_material.ALTO_PASO)
        mousewheel True
        scrollbars "vertical"
        vscrollbar_xsize 10
        vscrollbar_base_bar Solid("#173b41")
        vscrollbar_thumb Solid(COLOR_ACENTO)
        vscrollbar_unscrollable "hide"
        # Al fallar, el aviso queda arriba para que se vea sin desplazarse.
        vbox:
            xsize medidas_material.ANCHO_PASO
            spacing medidas_material.SEPARACION_PASO
            text tx(paso["pregunta"]) size 24
            if aviso:
                use aviso_respuesta(aviso, paso)
            use expression ("respuesta_" + paso["tipo"]) pass (paso)
    hbox:
        pos (610, 636)
        spacing 14
        textbutton "Comprobar" action Return(True) style "boton"
        textbutton AJUSTES["texto_pistas"] action Show("pistas", reto_actual=reto_id) style "boton"
        textbutton "Volver" action Return(False) style "boton"
    key "game_menu" action Show("pausa")
