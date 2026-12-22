# Extensión `diagrama-estados`: diagramas de estados UML que se leen, se reparan pieza a pieza y
# se prueban en un simulador. Sale del editor de transiciones del piloto.
#
# Una sola pantalla, `reto_diagrama_estados`, sirve para los dos pasos: con un paso de los tipos
# comunes, el diagrama va arriba y se contesta debajo; con uno de esta extensión, se edita.

init -40 python:
    import diagrama_estados
    import maquina_estados

init python:
    def dibujo_diagrama(estados, transiciones, ancho, caja=(200, 54)):
        """Coloca los estados en fila. Las transiciones al estado siguiente van en línea;
        el resto, por carriles bajo los estados. Devuelve las piezas que dibuja la pantalla."""
        w, h = caja
        indice = {e: i for i, e in enumerate(estados)}
        paso = (ancho - w) / max(1, len(estados) - 1)
        x = {e: int(i * paso) for i, e in enumerate(estados)}
        arriba, abajo = 58, 58 + h
        centro = arriba + h // 2
        d = dict(cajas=[(x[e], arriba, w, h, e) for e in estados], lineas=[], flechas=[], etiquetas=[])
        directas, carriles = set(), []
        for t in transiciones:
            par = (t["origen"], t["destino"])
            if indice[t["destino"]] == indice[t["origen"]] + 1 and par not in directas:
                directas.add(par)
                x1, x2 = x[t["origen"]] + w, x[t["destino"]]
                d["lineas"].append((x1, centro - 1, x2 - x1 - 8, 2))
                d["flechas"].append(("►", x2, centro, 1.0, 0.5))
                d["etiquetas"].append((t["id"], (x1 + x2) // 2, arriba - 6, maquina_estados.etiqueta(t, 2)))
            else:
                carriles.append(t)
        total = len(carriles)
        geometria = []
        for k, t in enumerate(carriles):
            desvio = int((k - (total - 1) / 2.0) * 36)
            if t["origen"] == t["destino"]:
                xs, xd = x[t["origen"]] + w // 2 - 50, x[t["origen"]] + w // 2 + 50
            else:
                xs = x[t["origen"]] + w // 2 + desvio
                xd = x[t["destino"]] + w // 2 - desvio
            geometria.append((t, xs, xd, abajo + 42 + k * 48))
        for k, (t, xs, xd, y) in enumerate(geometria):
            d["lineas"].append((xs - 1, abajo, 2, y - abajo))
            d["lineas"].append((min(xs, xd), y - 1, abs(xd - xs) + 2, 2))
            d["lineas"].append((xd - 1, abajo + 12, 2, y - abajo - 12))
            d["flechas"].append(("▲", xd, abajo - 2, 0.5, 0.0))
            # La etiqueta va en el hueco más ancho del tramo que no cruzan los carriles inferiores.
            izquierda, derecha = min(xs, xd), max(xs, xd)
            cortes = sorted(v for _t, a, b, _y in geometria[k + 1:] for v in (a, b) if izquierda < v < derecha)
            bordes = [izquierda] + cortes + [derecha]
            hueco = max(zip(bordes, bordes[1:]), key=lambda par: par[1] - par[0])
            d["etiquetas"].append((t["id"], (hueco[0] + hueco[1]) // 2, y - 4, maquina_estados.etiqueta(t, 1)))
        d["alto"] = abajo + (42 + (total - 1) * 48 + 14 if total else 14)
        # Ninguna etiqueta se sale del diagrama (anchura estimada a 18 px).
        ajustadas = []
        for tid, ex, ey, texto in d["etiquetas"]:
            mitad = max(len(linea) for linea in texto.split("\n")) * 5 + 12
            ajustadas.append((tid, max(mitad, min(ancho - mitad, ex)), ey, texto))
        d["etiquetas"] = ajustadas
        return d

    def abrir_pieza(datos, indice):
        """Texto de una pieza en la pantalla."""
        return tx(datos["opciones"][indice][1])

    def estado_reparacion(reto):
        if reto in partida.retos:
            recompensa = JUEGO["retos"][reto].get("recompensa", {})
            digitos = " y ".join(str(d) for d in recompensa.get("digitos", ()))
            return ("Reparado" if partida.superado(reto) else "No superado") + (" · dígito %s (%s)" % (digitos, recompensa.get("descripcion", "")) if digitos else "")
        return "Diagnosticado · falta la reparación" if partida.paso_actual(reto) else "Sin diagnosticar"

# Diagrama dibujado con pantallas. Las transiciones que están en «editables» se pueden pulsar.
screen diagrama_estados(estados, transiciones, editables=None, ancho=1180):
    $ d = dibujo_diagrama(estados, transiciones, ancho)
    fixed:
        xysize (ancho, d["alto"])
        for lx, ly, lw, lh in d["lineas"]:
            add Solid(COLOR_ACENTO) pos (lx, ly) xysize (lw, lh)
        for glifo, fx, fy, fxa, fya in d["flechas"]:
            text glifo pos (fx, fy) anchor (fxa, fya) size 18 color COLOR_ACENTO
        for cx, cy, cw, ch, nombre in d["cajas"]:
            frame:
                pos (cx, cy)
                xysize (cw, ch)
                padding (2, 2)
                background Solid(COLOR_ACENTO)
                frame:
                    xfill True
                    yfill True
                    padding (0, 0)
                    background Solid("#173b41")
                    text nombre align (0.5, 0.5) size 20 substitute False
        for tid, ex, ey, texto in d["etiquetas"]:
            if editables and tid in editables:
                button:
                    id ("transicion_" + tid)
                    pos (ex, ey)
                    anchor (0.5, 1.0)
                    padding (8, 3)
                    background Solid("#21645e")
                    hover_background Solid("#316760")
                    selected_background Solid("#ffcd9a")
                    selected (hueco_activo == tid)
                    action SetVariable("hueco_activo", tid)
                    text texto size 18 textalign 0.5 substitute False color ("#10292e" if hueco_activo == tid else "#fff6e5")
            else:
                frame:
                    pos (ex, ey)
                    anchor (0.5, 1.0)
                    padding (6, 2)
                    background Solid(COLOR_FONDO)
                    text texto size 18 textalign 0.5 substitute False

# Papel con el texto del material: un registro, una nota…
screen papel_diagrama(papel):
    frame:
        xsize 470
        padding (22, 14)
        background Solid("#f3ead8")
        vbox:
            spacing 2
            if papel["titulo"]:
                text tx(papel["titulo"]) size 19 bold True color "#3a2f25"
            for linea in papel["lineas"]:
                text tx(linea) size 18 color "#2b2520"

screen reto_diagrama_estados(reto_id, indice, aviso, superado=False):
    modal True
    $ datos = JUEGO["retos"][reto_id]
    $ paso = datos["pasos"][indice]
    add Solid("#0b1d21")
    if paso["tipo"] == diagrama_estados.TIPO:
        use editor_diagrama(reto_id, datos, indice, paso, aviso, superado)
    else:
        use lectura_diagrama(reto_id, datos, indice, paso, aviso)
    key "game_menu" action Show("pausa")

screen lectura_diagrama(reto_id, datos, indice, paso, aviso):
    $ material = datos["material"]
    $ diagrama = material["diagrama"]
    # Entre el título y el diagrama queda libre la franja de los avisos del reloj.
    $ arriba = 110 + dibujo_diagrama(diagrama["estados"], diagrama["transiciones"], 1180)["alto"] + 10
    text tx(datos["titulo"]) xpos 50 ypos 10 size 28
    text progreso_paso(reto_id, indice) xpos 1080 xanchor 1.0 ypos 20 size 21 color COLOR_ACENTO
    text tx(material["titulo"]) xpos 50 ypos 46 size 19 color COLOR_ACENTO
    fixed:
        pos (50, 110)
        use diagrama_estados(diagrama["estados"], diagrama["transiciones"])
    fixed:
        pos (50, arriba)
        fit_first True
        use papel_diagrama(material["papel"])
    viewport:
        id "panel_paso"
        pos (550, arriba)
        xysize (690, 626 - arriba)
        mousewheel True
        scrollbars "vertical"
        vscrollbar_xsize 10
        vscrollbar_base_bar Solid("#173b41")
        vscrollbar_thumb Solid(COLOR_ACENTO)
        vscrollbar_unscrollable "hide"
        vbox:
            xsize 670
            spacing 12
            text tx(paso["pregunta"]) size 24
            if aviso:
                use aviso_respuesta(aviso, paso)
            use expression ("respuesta_" + paso["tipo"]) pass (paso)
    hbox:
        pos (550, 640)
        spacing 14
        textbutton "Comprobar" action Return(True) style "boton"
        textbutton AJUSTES["texto_pistas"] action Show("pistas", reto_actual=reto_id) style "boton"
        textbutton "Volver" action Return(False) style "boton"

screen editor_diagrama(reto_id, datos, indice, paso, aviso, superado):
    text ("Editor de transiciones · " + tx(datos["titulo"])) xpos 50 ypos 18 size 28
    if partida.repaso and not superado:
        text progreso_paso(reto_id, indice) xpos 1080 xanchor 1.0 ypos 24 size 21 color COLOR_ACENTO
    window:
        id "marco_editor"
        style "empty"
        pos (50, 116)
        xsize 1180
        vbox:
            spacing 10
            text ("Objetivo: " + tx(paso["pregunta"])) size 20 color "#ffcd9a"
            use diagrama_estados(paso["diagrama"]["estados"], diagrama_estados.transiciones(paso, respuesta_paso), None if superado else paso["piezas"])
            frame:
                xfill True
                padding (20, 10)
                background Solid(COLOR_FONDO)
                if superado:
                    text "Reparación superada. El banco de pruebas la marca en verde." size 21 color COLOR_ACENTO
                elif hueco_activo in paso["piezas"]:
                    vbox:
                        spacing 8
                        for ranura in paso["piezas"][hueco_activo]:
                            $ clave = hueco_activo + "." + ranura["id"]
                            hbox:
                                spacing 10
                                text tx(ranura["nombre"]) size 20 min_width 170 yalign 0.5
                                for numero in range(len(ranura["opciones"])):
                                    button:
                                        id ("pieza_%s_%s_%d" % (hueco_activo, ranura["id"], numero))
                                        padding (14, 7)
                                        background Solid("#173b41")
                                        hover_background Solid("#316760")
                                        selected_background Solid(COLOR_ACENTO)
                                        selected (respuesta_paso[clave] == numero)
                                        action SetDict(respuesta_paso, clave, numero)
                                        text abrir_pieza(ranura, numero) size 19 color (COLOR_FONDO if respuesta_paso[clave] == numero else COLOR_TEXTO)
                else:
                    text "Pulsa una transición resaltada para ver y cambiar sus piezas." size 20
            if partida.repaso and not superado and aviso:
                use banco_sin_casos(aviso)
            else:
                use banco_pruebas(datos, paso, superado)
            hbox:
                spacing 14
                if not superado:
                    textbutton "Probar en el banco de pruebas" action Return(True) style "boton" text_size 21
                textbutton "Ver el material" action Show("material_diagrama", reto_id=reto_id) style "boton" text_size 21
                if not superado:
                    textbutton AJUSTES["texto_pistas"] action Show("pistas", reto_actual=reto_id) style "boton" text_size 21
                textbutton "Cerrar el editor" action Return(False) style "boton" text_size 21

# En repaso, tras un fallo no se ven los casos ni sus motivos, porque son la explicación: están
# en el resumen final.
screen banco_sin_casos(aviso):
    frame:
        xfill True
        padding (20, 10)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 8
            text "Banco de pruebas" size 22 color COLOR_ACENTO
            use aviso_respuesta(aviso)

# Los casos se ven desde el principio; al probar, cada uno se marca. Si después se cambia una
# pieza, los resultados quedan apagados, como los avisos de los demás tipos.
screen banco_pruebas(datos, paso, superado):
    $ anterior = respuesta_corregida is not None and respuesta_corregida != respuesta_paso
    $ apagado = COLOR_AVISO_ANTERIOR if anterior else None
    frame:
        xfill True
        padding (20, 10)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 5
            if respuesta_corregida is None:
                text "Banco de pruebas · Casos que se comprobarán" size 22 color COLOR_ACENTO
                for caso in paso["casos"]:
                    hbox:
                        spacing 10
                        text "·" size 20 color COLOR_ACENTO
                        text tx(caso["nombre"]) size 19
            else:
                if superado:
                    text "Solución correcta" size 26 color "#7ee0a1"
                else:
                    text ("Respuesta anterior: solución incorrecta" if anterior else "Solución incorrecta") size 26 color (apagado or "#ff8f80")
                for nombre_caso, bien, motivo in diagrama_estados.probar(paso, respuesta_corregida):
                    hbox:
                        spacing 10
                        text ("✓" if bien else "✗") size 20 color (apagado or ("#7ee0a1" if bien else "#ff8f80"))
                        text tx(nombre_caso if bien else nombre_caso + ": " + motivo) size 19 color (apagado or COLOR_TEXTO)
                if superado and datos.get("recompensa", {}).get("digitos"):
                    text tx(texto_recompensa(datos["recompensa"])) size 22 color "#ffcd9a"

# Material del primer paso y su conclusión, para consultarlos desde el editor.
screen material_diagrama(reto_id):
    modal True
    zorder 75
    $ datos = JUEGO["retos"][reto_id]
    add Solid("#071e22d8")
    frame:
        align (0.5, 0.5)
        xsize 980
        padding (34, 28)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 16
            text ("Material · " + tx(datos["titulo"])) size 30
            hbox:
                spacing 28
                use papel_diagrama(datos["material"]["papel"])
                if partida.agotado(reto_id, 0):
                    # En repaso y sin acertar: la respuesta, pero no la conclusión, que la explica.
                    vbox:
                        xsize 420
                        spacing 10
                        text "Respuesta correcta del paso 1" size 22 color COLOR_ACENTO
                        text tx(datos["pasos"][0]["texto_correcto"]) size 21
                elif datos["pasos"][0].get("conclusion"):
                    vbox:
                        xsize 420
                        spacing 10
                        text "Lo que averiguaste" size 22 color COLOR_ACENTO
                        text tx(datos["pasos"][0]["conclusion"]) size 21
            textbutton "Volver al editor" action Hide("material_diagrama") style "boton"
    key "game_menu" action Hide("material_diagrama")

# Resumen de las reparaciones, para una zona con `guion`: call screen tablero_banco(["reto1", "reto2"])
screen tablero_banco(retos):
    modal True
    add Solid("#071e22c8")
    frame:
        align (0.5, 0.5)
        xsize 860
        padding (34, 30)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 14
            text "Banco de pruebas" size 32
            text ("Resultado de las reparaciones. Cada reparación %s da un dígito del candado." % ("terminada" if partida.repaso else "superada")) size 21 color COLOR_ACENTO
            for reto in retos:
                $ reparado = partida.superado(reto)
                hbox:
                    spacing 14
                    text ("✓" if reparado else "·") size 24 color ("#7ee0a1" if reparado else COLOR_ACENTO) min_width 24
                    text tx(JUEGO["retos"][reto]["titulo"]) size 23 min_width 290
                    text tx(estado_reparacion(reto)) size 21 color ("#ffcd9a" if reparado else COLOR_TEXTO)
            textbutton "Cerrar" action Return() style "boton"
    key "game_menu" action Show("pausa")
