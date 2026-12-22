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
        return maquina_estados.aplicar_piezas(datos["transiciones"], datos["editables"], config)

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
            registro_actual.terminar_reto_libre(n)

    def leer_numero(texto):
        texto = texto.strip().replace("€", "").replace(" ", "").replace(",", ".")
        try:
            valor = float(texto)
        except ValueError:
            return None
        return int(valor) if valor.is_integer() else valor

    def leer_hora(texto):
        """"7:58:40" -> "07:58:40"; "15.35" -> "15:35"; los segundos a cero se omiten."""
        partes = texto.strip().replace(".", ":").split(":")
        try:
            numeros = [int(p) for p in partes]
        except ValueError:
            return None
        if len(numeros) == 2:
            numeros.append(0)
        if len(numeros) != 3 or not (0 <= numeros[0] < 24 and 0 <= numeros[1] < 60 and 0 <= numeros[2] < 60):
            return None
        h, m, sg = numeros
        return "%02d:%02d" % (h, m) + (":%02d" % sg if sg else "")

    AVISOS_VACIO = {
        "numero": "Escribe un número.",
        "hora": "Escribe una hora, por ejemplo 09:15 o 09:15:30.",
        "tabla": "Elige una opción en cada fila.",
    }

    def evaluar_diagnostico(n, respuesta):
        """Registra la respuesta construida y devuelve (correcta, aviso para el jugador).
        Tipos: "numero" y "hora" (respuesta escrita) o "tabla" (una opción por fila)."""
        dg = RETOS_ESCAPE[n]["diagnostico"]
        tipo = dg.get("tipo", "numero")
        if tipo == "tabla":
            valor = None if None in respuesta else tuple(dg["opciones"][i] for i in respuesta)
            texto = "" if valor is None else " | ".join(valor)
        else:
            texto = respuesta.strip()
            valor = leer_numero(texto) if tipo == "numero" else leer_hora(texto)
        if valor is None:
            return False, AVISOS_VACIO[tipo]
        if "clasificar" in dg:
            error = dg["clasificar"](valor)
        else:
            error = None if valor == dg["correcta"] else dg["errores"].get(valor, "otro")
        correcta = error is None
        registro_actual.respuesta(
            "diagnostico", texto if tipo == "tabla" else valor, correcta, reto=n, paso="diagnostico",
            tipo_respuesta="construida", respuesta_texto=texto, error_tipo=error or "",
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
        ypos 62
        xsize 1180
        spacing 10
        text ("Objetivo: " + datos["objetivo"]) size 20 color "#ffcd9a" substitute False
        use diagrama(datos["estados"], transiciones_efectivas(n), (None if resuelto else datos["editables"]))
        frame:
            xfill True
            padding (20, 10)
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
        # Los casos del banco se ven desde el principio; al probar, cada uno se marca en verde o rojo.
        frame:
            xfill True
            padding (20, 10)
            background Solid("#10292e")
            vbox:
                spacing 5
                if banco:
                    text ("Solución correcta" if banco["correcta"] else "Solución incorrecta") size 26 color ("#7ee0a1" if banco["correcta"] else "#ff8f80")
                    for nombre_caso, ok, motivo in banco["casos"]:
                        hbox:
                            spacing 10
                            text ("✓" if ok else "✗") size 20 color ("#7ee0a1" if ok else "#ff8f80")
                            text (nombre_caso if ok else nombre_caso + ": " + motivo) size 19 substitute False
                    if banco["correcta"] and n in DIGITOS:
                        text ("Dígito del candado: %d · %s" % (DIGITOS[n], DESCRIPCION_DIGITO[n])) size 22 color "#ffcd9a"
                else:
                    text "Banco de pruebas · Casos que se comprobarán" size 22 color "#a6ead5"
                    for caso in datos["casos"]:
                        hbox:
                            spacing 10
                            text "·" size 20 color "#a6ead5"
                            text caso["nombre"] size 19 substitute False
        hbox:
            spacing 14
            if not resuelto:
                textbutton "Probar en el banco de pruebas" action Function(probar_reparacion, n) style "boton" text_size 21
            textbutton "Ver el material" action Show("material_reto", n=n) style "boton" text_size 21
            if not resuelto:
                textbutton "Llamar a la encargada" action Show("pistas") style "boton" text_size 21
            textbutton "Cerrar el editor" action Return() style "boton" text_size 21
    key "game_menu" action Show("pausa")

# Material del diagnóstico y conclusión, para consultarlos desde el editor.
screen material_reto(n):
    modal True
    zorder 75
    $ dg = RETOS_ESCAPE[n]["diagnostico"]
    add Solid("#071e22d8")
    frame:
        align (0.5, 0.5)
        xsize 980
        padding (34, 28)
        background Solid("#10292e")
        vbox:
            spacing 16
            text ("Material · " + RETOS[n]) size 30
            hbox:
                spacing 28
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
                    xsize 420
                    spacing 10
                    text "Lo que averiguaste" size 22 color "#a6ead5"
                    text dg["conclusion"] size 21 substitute False
            textbutton "Volver al editor" action Hide("material_reto") style "boton"
    key "game_menu" action Hide("material_reto")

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

screen diagnostico(n, aviso, previa=None):
    modal True
    # Tras un error se conserva la respuesta anterior para que se pueda corregir.
    default respuesta = previa if isinstance(previa, str) else ""
    default seleccion = list(previa) if isinstance(previa, (list, tuple)) else [None] * len(RETOS_ESCAPE[n]["diagnostico"].get("filas", ()))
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
                if dg.get("tipo", "numero") == "tabla":
                    for fila, etiqueta_fila in enumerate(dg["filas"]):
                        hbox:
                            spacing 8
                            text etiqueta_fila size 20 min_width 150 yalign 0.5 substitute False
                            for indice, opcion in enumerate(dg["opciones"]):
                                textbutton opcion:
                                    id ("fila_%d_%d" % (fila, indice))
                                    padding (12, 7)
                                    background Solid("#173b41")
                                    hover_background Solid("#316760")
                                    selected_background Solid("#a6ead5")
                                    text_selected_color "#10292e"
                                    text_size 18
                                    selected seleccion[fila] == indice
                                    action SetScreenVariable("seleccion", seleccion[:fila] + [indice] + seleccion[fila + 1:])
                else:
                    hbox:
                        spacing 12
                        frame:
                            xsize 200
                            padding (14, 6)
                            background Solid("#173b41")
                            input:
                                id "respuesta_diagnostico"
                                value ScreenVariableInputValue("respuesta")
                                length 8
                                allow ("0123456789:." if dg.get("tipo") == "hora" else "0123456789,.")
                                size 30
                        text dg.get("unidad", "") size 28 yalign 0.5
                if aviso:
                    text aviso size 21 color "#ffb1a7" substitute False
                hbox:
                    spacing 14
                    textbutton "Comprobar" action Return(seleccion if dg.get("tipo") == "tabla" else respuesta) style "boton"
                    textbutton "Llamar a la encargada" action Show("pistas") style "boton"
                    textbutton "Volver" action Return(False) style "boton"
    key "game_menu" action Show("pausa")

label diagnosticar(n):
    $ registro_actual.empezar_reto_libre(n)
    $ aviso_diagnostico = ""
    $ respuesta_previa = None
    while True:
        call screen diagnostico(n, aviso_diagnostico, respuesta_previa)
        if _return is False:
            return
        $ respuesta_previa = _return
        $ acierto, aviso_diagnostico = evaluar_diagnostico(n, _return)
        if acierto:
            $ dg_resuelto = RETOS_ESCAPE[n]["diagnostico"]
            call screen tarjeta("Diagnóstico · " + RETOS[n], "Diagnóstico correcto", dg_resuelto["conclusion"] + " " + dg_resuelto["siguiente"], "Seguir", acento="#a6ead5")
            return

label editar_reto(n):
    $ preparar_edicion(n)
    $ transicion_elegida = None
    $ resuelto_antes = n in retos_resueltos
    call screen editor_transiciones(n)
    if n in retos_resueltos and not resuelto_antes:
        $ texto_resuelto = RETOS_ESCAPE[n]["resumen"]
        if n in DIGITOS:
            $ texto_resuelto += " Dígito del candado: %d (%s)." % (DIGITOS[n], DESCRIPCION_DIGITO[n])
        call screen tarjeta("Reto %d resuelto" % n, RETOS[n], texto_resuelto, "Seguir", acento="#a6ead5")
    return
