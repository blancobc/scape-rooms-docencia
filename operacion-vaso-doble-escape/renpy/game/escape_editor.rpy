# Editor de transiciones, banco de pruebas y diagnóstico con respuesta construida.
# Genérico: cada reto se registra en RETOS_ESCAPE desde su propio archivo (escape_reto1.rpy…).
#
# Estructura de un reto:
#   estados, inicial, transiciones (diagrama defectuoso, ver maquina_estados.py),
#   editables: {id de transición: [ranura, …]}, con ranura = dict(id, nombre, opciones, inicial)
#              y cada opción = (cambios sobre la transición, texto de la pieza),
#   casos: casos del banco de pruebas, clasificar: función que da el error previsto,
#   resumen: texto al superar la reparación, diagnostico: ver evaluar_diagnostico().

init -5 python:
    import maquina_estados

    RETOS_ESCAPE = {}

    NOMBRES_RANURA = {
        "origen": "Estado de origen",
        "evento": "Tipo de evento",
        "parametro": "Parámetro",
        "guarda": "Guarda",
        "accion": "Acción",
    }

    def config_inicial(n):
        return {
            tid: {ranura["id"]: ranura["inicial"] for ranura in ranuras}
            for tid, ranuras in RETOS_ESCAPE[n]["editables"].items()
        }

    def preparar_edicion(n):
        if n not in ediciones:
            ediciones[n] = config_inicial(n)

    def transiciones_efectivas(n, config=None):
        datos = RETOS_ESCAPE[n]
        if config is None:
            config = ediciones.get(n) or config_inicial(n)
        salida = []
        for base in datos["transiciones"]:
            t = dict(base)
            for ranura in datos["editables"].get(t["id"], ()):
                t.update(ranura["opciones"][config[t["id"]][ranura["id"]]][0])
            salida.append(t)
        return salida

    def elegir_pieza(n, tid, ranura, indice):
        ediciones[n][tid][ranura] = indice
        ultimo_banco.pop(n, None)

    def codigo_config(n):
        config = ediciones[n]
        return ",".join(
            "%s.%s=%d" % (tid, ranura, config[tid][ranura])
            for tid in sorted(config) for ranura in sorted(config[tid])
        )

    def texto_config(n):
        editables = RETOS_ESCAPE[n]["editables"]
        return "; ".join(
            "%s → %s: %s" % (t["origen"], t["destino"], maquina_estados.etiqueta(t, 1))
            for t in transiciones_efectivas(n) if t["id"] in editables
        )

    def probar_reparacion(n):
        datos = RETOS_ESCAPE[n]
        transiciones = transiciones_efectivas(n)
        casos = maquina_estados.ejecutar_banco(transiciones, datos["inicial"], datos["casos"])
        correcta = all(ok for _nombre, ok, _motivo in casos)
        error = "" if correcta else (datos["clasificar"](transiciones) or "otro")
        registro_actual.respuesta(
            "reparacion", codigo_config(n), correcta, reto=n, paso="reparacion",
            tipo_respuesta="construida", respuesta_texto=texto_config(n), error_tipo=error,
        )
        ultimo_banco[n] = dict(correcta=correcta, casos=casos)
        if correcta:
            retos_resueltos.add(n)

    def leer_numero(texto):
        texto = texto.strip().replace("€", "").replace(" ", "").replace(",", ".")
        try:
            valor = float(texto)
        except ValueError:
            return None
        return int(valor) if valor.is_integer() else valor

    def evaluar_diagnostico(n, texto):
        """Registra la respuesta y devuelve (correcta, aviso para el jugador)."""
        dg = RETOS_ESCAPE[n]["diagnostico"]
        valor = leer_numero(texto)
        if valor is None:
            return False, "Escribe un número."
        correcta = valor == dg["correcta"]
        error = "" if correcta else dg["errores"].get(valor, "otro")
        registro_actual.respuesta(
            "diagnostico", valor, correcta, reto=n, paso="diagnostico",
            tipo_respuesta="construida", respuesta_texto=texto.strip(), error_tipo=error,
        )
        if correcta:
            diagnosticos.add(n)
            return True, ""
        return False, dg["retro"].get(error, dg["retro_otro"])

    def retos_en_editor():
        return [n for n in sorted(RETOS_ESCAPE) if n in diagnosticos]

    def estado_reto(n):
        if n in retos_resueltos:
            return "Reparado · dígito %d (%s)" % (DIGITOS[n], DESCRIPCION_DIGITO[n])
        if n in diagnosticos:
            return "Diagnosticado · falta la reparación"
        return "Sin diagnosticar"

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
        return d

default diagnosticos = set()
default ediciones = {}
default ultimo_banco = {}
default transicion_elegida = None

# Diagrama dibujado con pantallas. Con «editables», las transiciones con piezas se pueden pulsar.
screen diagrama(estados, transiciones, editables=None, ancho=1180):
    $ d = dibujo_diagrama(estados, transiciones, ancho)
    fixed:
        xysize (ancho, d["alto"])
        for lx, ly, lw, lh in d["lineas"]:
            add Solid("#a6ead5") pos (lx, ly) xysize (lw, lh)
        for glifo, fx, fy, fxa, fya in d["flechas"]:
            text glifo pos (fx, fy) anchor (fxa, fya) size 18 color "#a6ead5"
        for cx, cy, cw, ch, nombre in d["cajas"]:
            frame:
                pos (cx, cy)
                xysize (cw, ch)
                padding (2, 2)
                background Solid("#a6ead5")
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
                    selected (transicion_elegida == tid)
                    action SetVariable("transicion_elegida", tid)
                    text texto size 18 textalign 0.5 substitute False color ("#10292e" if transicion_elegida == tid else "#fff6e5")
            else:
                frame:
                    pos (ex, ey)
                    anchor (0.5, 1.0)
                    padding (6, 2)
                    background Solid("#10292e")
                    text texto size 18 textalign 0.5 substitute False

screen editor_transiciones(n):
    modal True
    $ datos = RETOS_ESCAPE[n]
    $ resuelto = n in retos_resueltos
    $ banco = ultimo_banco.get(n)
    add Solid("#0b1d21")
    text ("Editor de transiciones · " + RETOS[n]) xpos 50 ypos 18 size 28
    vbox:
        xpos 50
        ypos 70
        xsize 1180
        spacing 12
        use diagrama(datos["estados"], transiciones_efectivas(n), (None if resuelto else datos["editables"]))
        frame:
            xfill True
            padding (20, 12)
            background Solid("#10292e")
            if resuelto:
                text "Reparación superada. El banco de pruebas la marca en verde." size 21 color "#a6ead5"
            elif transicion_elegida in datos["editables"]:
                vbox:
                    spacing 8
                    for ranura in datos["editables"][transicion_elegida]:
                        hbox:
                            spacing 10
                            text ranura["nombre"] size 20 min_width 170 yalign 0.5
                            for indice, opcion in enumerate(ranura["opciones"]):
                                button:
                                    id ("pieza_%s_%s_%d" % (transicion_elegida, ranura["id"], indice))
                                    padding (14, 7)
                                    background Solid("#173b41")
                                    hover_background Solid("#316760")
                                    selected_background Solid("#a6ead5")
                                    selected (ediciones[n][transicion_elegida][ranura["id"]] == indice)
                                    action Function(elegir_pieza, n, transicion_elegida, ranura["id"], indice)
                                    text opcion[1] size 19 substitute False color ("#10292e" if ediciones[n][transicion_elegida][ranura["id"]] == indice else "#fff6e5")
            else:
                text "Pulsa una transición resaltada para ver y cambiar sus piezas." size 20
        if banco:
            frame:
                xfill True
                padding (20, 12)
                background Solid("#10292e")
                vbox:
                    spacing 6
                    text ("Solución correcta" if banco["correcta"] else "Solución incorrecta") size 28 color ("#7ee0a1" if banco["correcta"] else "#ff8f80")
                    for nombre_caso, ok, motivo in banco["casos"]:
                        hbox:
                            spacing 10
                            text ("✓" if ok else "✗") size 21 color ("#7ee0a1" if ok else "#ff8f80")
                            text (nombre_caso if ok else nombre_caso + ": " + motivo) size 20 substitute False
                    if banco["correcta"]:
                        text ("Dígito del candado: %d · %s" % (DIGITOS[n], DESCRIPCION_DIGITO[n])) size 22 color "#ffcd9a"
        hbox:
            spacing 14
            if not resuelto:
                textbutton "Probar en el banco de pruebas" action Function(probar_reparacion, n) style "boton"
                textbutton "Llamar a la encargada" action Show("pistas") style "boton"
            textbutton "Cerrar el editor" action Return() style "boton"
    key "game_menu" action Show("pausa")

screen elegir_reto_editor(retos):
    modal True
    add Solid("#071e22c8")
    frame:
        align (0.5, 0.5)
        xsize 760
        padding (34, 30)
        background Solid("#10292e")
        vbox:
            spacing 14
            text "Editor de transiciones" size 32
            text "¿Qué diagrama quieres abrir?" size 22 color "#a6ead5"
            for n in retos:
                textbutton (RETOS[n] + " · " + estado_reto(n)) action Return(n) style "boton" text_size 21 xfill True
            textbutton "Cerrar" action Return(False) style "boton"
    key "game_menu" action Show("pausa")

screen tablero_banco():
    modal True
    add Solid("#071e22c8")
    frame:
        align (0.5, 0.5)
        xsize 860
        padding (34, 30)
        background Solid("#10292e")
        vbox:
            spacing 14
            text "Banco de pruebas" size 32
            text "Resultado de las reparaciones. Cada reparación superada da un dígito del candado." size 21 color "#a6ead5"
            for n in (1, 2, 3, 4):
                hbox:
                    spacing 14
                    text ("✓" if n in retos_resueltos else "·") size 24 color ("#7ee0a1" if n in retos_resueltos else "#a6ead5") min_width 24
                    text RETOS[n] size 23 min_width 290
                    text estado_reto(n) size 21 color ("#ffcd9a" if n in retos_resueltos else "#fff6e5")
            textbutton "Cerrar" action Return() style "boton"
    key "game_menu" action Show("pausa")

screen diagnostico(n, aviso):
    modal True
    default respuesta = ""
    $ datos = RETOS_ESCAPE[n]
    $ dg = datos["diagnostico"]
    add Solid("#0b1d21")
    text ("Diagnóstico · " + RETOS[n]) xpos 50 ypos 18 size 28
    vbox:
        xpos 50
        ypos 66
        spacing 10
        text dg["diagrama_titulo"] size 19 color "#a6ead5"
        use diagrama(datos["estados"], transiciones_efectivas(n, config_inicial(n)))
        hbox:
            spacing 30
            frame:
                xsize 470
                padding (22, 14)
                background Solid("#f3ead8")
                vbox:
                    spacing 2
                    text dg["material_titulo"] size 19 bold True color "#3a2f25" substitute False
                    for linea in dg["material"]:
                        text linea size 18 color "#2b2520" substitute False
            vbox:
                xsize 680
                spacing 14
                text dg["pregunta"] size 24 substitute False
                hbox:
                    spacing 12
                    frame:
                        xsize 180
                        padding (14, 6)
                        background Solid("#173b41")
                        input:
                            id "respuesta_diagnostico"
                            value ScreenVariableInputValue("respuesta")
                            length 6
                            allow "0123456789,."
                            size 30
                    text dg["unidad"] size 28 yalign 0.5
                if aviso:
                    text aviso size 21 color "#ffb1a7" substitute False
                hbox:
                    spacing 14
                    textbutton "Comprobar" action Return(respuesta) style "boton"
                    textbutton "Llamar a la encargada" action Show("pistas") style "boton"
                    textbutton "Volver" action Return(False) style "boton"
    key "game_menu" action Show("pausa")

label diagnosticar(n):
    $ aviso_diagnostico = ""
    while True:
        call screen diagnostico(n, aviso_diagnostico)
        if _return is False:
            return
        $ acierto, aviso_diagnostico = evaluar_diagnostico(n, _return)
        if acierto:
            call screen tarjeta("Diagnóstico · " + RETOS[n], "Diagnóstico correcto", RETOS_ESCAPE[n]["diagnostico"]["explicacion"], "Seguir", acento="#a6ead5")
            return

label editar_reto(n):
    $ preparar_edicion(n)
    $ transicion_elegida = None
    $ resuelto_antes = n in retos_resueltos
    call screen editor_transiciones(n)
    if n in retos_resueltos and not resuelto_antes:
        call screen tarjeta("Reto %d resuelto" % n, RETOS[n], RETOS_ESCAPE[n]["resumen"] + " Dígito del candado: %d (%s)." % (DIGITOS[n], DESCRIPCION_DIGITO[n]), "Seguir", acento="#a6ead5")
    return
