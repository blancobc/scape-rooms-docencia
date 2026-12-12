## sistema_preguntas.rpy — preguntas evaluables, registro de cada intento y resumen
## No suele hacer falta tocar este fichero: se configura en configuracion.rpy.
##
## En el CSV cada intento es un evento "respuesta":
##   reto = concepto (c01...), decision = pid de la pregunta,
##   opcion = letra ORIGINAL de la opción (A, B, C... según el orden en historia.rpy,
##   aunque se muestren barajadas) o "NS" para "No lo sé", texto_opcion = su texto.

default resultados = []
default conceptos_vistos = set()
default alias_alumno = "anonimo"

init python:
    import unicodedata

    def letra(i):
        return "NS" if i == -1 else chr(65 + i)

    def marcar_concepto(c):
        """Marca el concepto como visto y abre su 'reto' en el CSV (tiempo por concepto)."""
        store.conceptos_vistos.add(c)
        empezar_reto(c)

    def visto(c):
        return c in store.conceptos_vistos

    def todos_vistos(lista):
        return all(c in store.conceptos_vistos for c in lista)

    def max_intentos():
        if MODO == "evaluacion":
            return 1
        if MODO == "repaso":
            return INTENTOS_REPASO
        return 99

    def texto_feedback(feedback, indice, por_defecto):
        if feedback and 0 <= indice < len(feedback) and feedback[indice]:
            return feedback[indice]
        return por_defecto

    def mostrar_pregunta(quien, enunciado, opciones, orden):
        items = [(opciones[i], i) for i in orden]
        if MODO == "evaluacion":
            items.append((TEXTO_NO_SE, -1))
        ## Con un panel de código a la vista: código a la izquierda y opciones a la derecha
        con_codigo = renpy.get_screen("codigo") is not None
        ocultos = []
        if con_codigo:
            store.codigo_lado = "izquierda"
            ocultos = ocultar_personajes_izquierda()
        try:
            renpy.say(quien, PREFIJO_PREGUNTA + enunciado, interact=False)
            return renpy.display_menu(items, screen="choice_codigo" if con_codigo else "choice")
        finally:
            store.codigo_lado = "centro"
            for tag, atributos, transformaciones in ocultos:
                renpy.show(" ".join((tag,) + tuple(atributos)), at_list=transformaciones)

    def ocultar_personajes_izquierda():
        """Oculta los personajes de la mitad izquierda (donde va el panel de código).
        Devuelve lo necesario para volver a mostrarlos igual (expresión y posición)."""
        ocultos = []
        for tag in renpy.get_showing_tags("master"):
            try:
                caja = renpy.get_image_bounds(tag)
            except Exception:
                caja = None
            if not caja or tag in ("bg", "cg"):
                continue
            x, y, ancho, alto = caja
            if x + ancho / 2.0 < config.screen_width * 0.45:
                ## get_at_list() devuelve [] con posiciones estándar como "left":
                ## se guarda la posición exacta en pantalla para restaurarla igual.
                posicion = Transform(xpos=int(x), ypos=int(y), xanchor=0, yanchor=0)
                ocultos.append((tag, renpy.get_attributes(tag) or (), [posicion]))
                renpy.hide(tag)
        return ocultos

    def registrar_intento(pid, eleccion, opciones, correcta):
        texto = TEXTO_NO_SE if eleccion == -1 else opciones[eleccion]
        ## En el CSV, el texto tal como lo lee el alumno (sin los escapes {{ y [[ de Ren'Py)
        texto = texto.replace("{{", "{").replace("[[", "[")
        registrar_respuesta(pid, letra(eleccion), eleccion == correcta, texto)

    def registrar(pid, concepto, correcto, intentos, respuesta, explicacion=None):
        """Resumen por pregunta para la pantalla final (el detalle va al CSV)."""
        store.resultados = [r for r in store.resultados if r["pregunta"] != pid]
        store.resultados.append({
            "pregunta": pid, "concepto": concepto, "correcta": 1 if correcto else 0,
            "intentos": intentos, "respuesta": respuesta, "explicacion": explicacion or "",
        })

    def normalizar(texto):
        t = unicodedata.normalize("NFKD", texto.strip().lower())
        t = "".join(ch for ch in t if not unicodedata.combining(ch))
        return " ".join(t.replace(",", ".").split())

    def filas_resultados():
        """Lista de tuplas (nombre_concepto, aciertos_a_la_primera, total) en el orden de CONCEPTOS."""
        tabla = dict((c, [0, 0]) for c in CONCEPTOS)
        for r in store.resultados:
            fila = tabla.setdefault(r["concepto"], [0, 0])
            fila[1] += 1
            if r["correcta"] and r["intentos"] == 1:
                fila[0] += 1
        return [(CONCEPTOS.get(c, c), ok, tot) for c, (ok, tot) in tabla.items() if tot]


## ---------------------------------------------------------------------------
## Pregunta de elección múltiple
##   call pregunta(pid="c01_p1", concepto="c01", enunciado="...",
##                 opciones=["A", "B", "C"], correcta=0,
##                 feedback=["...", "...", "..."], pista="...", explicacion="...", quien=xx)
## ---------------------------------------------------------------------------
label pregunta(pid, concepto, enunciado, opciones, correcta, feedback=None, pista=None, explicacion=None, quien=None):
    $ renpy.dynamic("pq_quien", "pq_orden", "pq_intentos", "pq_max", "pq_eleccion")
    $ pq_quien = quien if quien is not None else narrator
    $ pq_orden = list(range(len(opciones)))
    if BARAJAR_OPCIONES:
        $ renpy.random.shuffle(pq_orden)
    $ pq_intentos = 0
    $ pq_max = max_intentos()
    $ marcar_concepto(concepto)

label .intento:
    $ pq_intentos += 1
    $ pq_eleccion = mostrar_pregunta(pq_quien, enunciado, opciones, pq_orden)
    $ registrar_intento(pid, pq_eleccion, opciones, correcta)

    if pq_eleccion == correcta:
        $ registrar(pid, concepto, True, pq_intentos, opciones[correcta], explicacion)
        if MODO == "evaluacion":
            $ renpy.say(pq_quien, MENSAJE_NEUTRO)
        else:
            $ renpy.say(pq_quien, texto_feedback(feedback, correcta, "¡Correcto!"))
        return

    if pq_eleccion == -1 or pq_intentos >= pq_max:
        $ registrar(pid, concepto, False, pq_intentos, TEXTO_NO_SE if pq_eleccion == -1 else opciones[pq_eleccion], explicacion)
        if MODO == "evaluacion":
            $ renpy.say(pq_quien, MENSAJE_NEUTRO)
        else:
            $ renpy.say(pq_quien, texto_feedback(feedback, pq_eleccion, "No es correcto."))
            if explicacion:
                $ renpy.say(pq_quien, explicacion)
            else:
                $ renpy.say(pq_quien, "La respuesta correcta era: " + opciones[correcta])
        return

    ## Fallo con intentos restantes
    $ renpy.say(pq_quien, texto_feedback(feedback, pq_eleccion, "Mmm, no exactamente."))
    if pista:
        $ renpy.say(pq_quien, "{i}Pista:{/i} " + pista)
    $ renpy.say(pq_quien, "Inténtalo otra vez.")
    jump .intento


## ---------------------------------------------------------------------------
## Pregunta de respuesta corta (número o palabra)
##   call pregunta_texto(pid="c02_p2", concepto="c02", enunciado="...",
##                       aceptadas=["40", "40 kwh"], pista="...", explicacion="...", quien=xx)
## En el CSV: opcion = "texto", texto_opcion = lo escrito.
## ---------------------------------------------------------------------------
label pregunta_texto(pid, concepto, enunciado, aceptadas, pista=None, explicacion=None, quien=None):
    $ renpy.dynamic("pt_quien", "pt_intentos", "pt_max", "pt_resp", "pt_ok")
    $ pt_quien = quien if quien is not None else narrator
    $ pt_intentos = 0
    $ pt_max = max_intentos()
    $ marcar_concepto(concepto)

label .intento:
    $ pt_intentos += 1
    $ renpy.say(pt_quien, PREFIJO_PREGUNTA + enunciado, interact=False)
    $ pt_resp = renpy.input("Tu respuesta:", length=40).strip()
    $ pt_ok = normalizar(pt_resp) in [normalizar(a) for a in aceptadas]
    $ registrar_respuesta(pid, "texto", pt_ok, pt_resp)

    if pt_ok:
        $ registrar(pid, concepto, True, pt_intentos, pt_resp, explicacion)
        $ renpy.say(pt_quien, MENSAJE_NEUTRO if MODO == "evaluacion" else "¡Correcto!")
        return

    if pt_intentos >= pt_max:
        $ registrar(pid, concepto, False, pt_intentos, pt_resp, explicacion)
        if MODO == "evaluacion":
            $ renpy.say(pt_quien, MENSAJE_NEUTRO)
        else:
            $ renpy.say(pt_quien, explicacion or ("La respuesta correcta era: " + aceptadas[0]))
        return

    $ renpy.say(pt_quien, "Mmm, no exactamente.")
    if pista:
        $ renpy.say(pt_quien, "{i}Pista:{/i} " + pista)
    jump .intento


## ---------------------------------------------------------------------------
## Resumen final por concepto (antes de la encuesta posterior)
## ---------------------------------------------------------------------------
screen resultados_screen():
    modal True
    frame:
        xalign 0.5
        yalign 0.5
        xpadding 50
        ypadding 40
        vbox:
            spacing 16
            text "Resultados" size 48
            text "Aciertos a la primera por concepto" size 26
            for nombre, ok, tot in filas_resultados():
                hbox:
                    spacing 24
                    text nombre min_width 760 size 26 substitute False
                    text "[ok] / [tot]" min_width 100 size 26
                    bar value StaticValue(ok, tot) xsize 300 ysize 26
            textbutton "Continuar" action Return() xalign 1.0

label mostrar_resultados:
    call screen resultados_screen
    if MODO == "evaluacion":
        python:
            fallos = [r for r in resultados if not r["correcta"] and r["explicacion"]]
            if fallos:
                renpy.say(None, "Repasemos lo que conviene reforzar:")
            for r in fallos:
                renpy.say(None, "{b}" + CONCEPTOS.get(r["concepto"], r["concepto"]) + ":{/b} " + r["explicacion"])
    return
