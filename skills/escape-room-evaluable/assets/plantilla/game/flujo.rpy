# Recorrido de la partida: presentación, exploración, cierre y encuestas.
# Lo propio de cada juego está en datos_juego.json y en guion.rpy.

init python:
    def decir(textos):
        """Muestra uno o varios textos. Un texto puede ser {personaje: frase}."""
        for quien, frase in estado_partida.frases(textos):
            renpy.say(getattr(store, quien) if quien else None, tx(frase))

    def hay_guion(etiqueta):
        return bool(etiqueta) and renpy.has_label(etiqueta)

    def mostrar_fondo(principal=False):
        """Fondo de donde está el jugador. Con `principal`, el de la sala aunque esté en una
        vista cercana, para que los personajes no aparezcan delante de un primer plano."""
        sala = partida.kit(partida.sala) if principal else partida.sala
        renpy.scene()
        renpy.show("fondo_sala", what=fondo_de(sala))
        cambia = store.fondo_visible != sala
        store.fondo_visible = sala
        if cambia:
            renpy.with_statement(dissolve)

    def recoger(objeto):
        if partida.obtener(objeto):
            anunciar_objeto(objeto)

    def anunciar_objeto(objeto):
        anotar_evento("recoger", objeto=objeto)
        renpy.notify("Al inventario: " + marcas.sin_marcas(JUEGO["objetos"][objeto]["nombre"]))

    def penalizar(segundos, motivo, **datos):
        if reloj.activo and segundos:
            reloj.penalizar(segundos)
            anotar_evento("penalizacion", decision=motivo, opcion=segundos, **datos)

    def pedir_pista(reto):
        nivel = partida.pedir_pista(reto)
        if nivel:
            anotar_evento("pista", reto=reto, pista_nivel=nivel)
            penalizar(AJUSTES["coste_pista_s"][nivel - 1], "pista", reto=reto, pista_nivel=nivel)

    def comprobar_reloj():
        if reloj is not None and reloj.comprobar_agotado():
            anotar_evento("reloj_agotado")

    def registrar_decision(decision, opcion, texto):
        """Decisión sin una única respuesta buena, como la del ODS."""
        registro_actual.sala = partida.sala
        registro_actual.respuesta("ods", decision, opcion, None, tipo_respuesta="eleccion", respuesta_texto=marcas.sin_marcas(texto))

label start:
    $ partida = estado_partida.Partida(JUEGO)
    $ fondo_visible = None
    $ reloj = reloj_partida.Reloj(AJUSTES["limite_s"])
    $ iniciar_registro()
    if AJUSTES["alias"]:
        call screen pedir_alias
        $ registro_actual.poner_alias(_return)
    call encuesta_previa
    $ anotar_evento("inicio_juego")
    $ mostrar_fondo()
    call presentacion
    python:
        for _objeto in JUEGO["objetos_iniciales"]:
            recoger(_objeto)
    # La cuenta atrás empieza cuando el jugador toma el control.
    $ registro_actual.cuenta_atras = reloj
    $ reloj.iniciar()
    $ jugando = True
    if reloj.activo:
        $ anotar_evento("inicio_reloj")
        show screen reloj_hud
    jump explorar

label explorar:
    while not partida.terminada():
        $ comprobar_reloj()
        $ mostrar_fondo()
        call screen sala(partida.sala)
        if _return[0] == "salida":
            $ anotar_evento("explorar", objeto="salida", opcion=_return[1])
            $ partida.ir_a(_return[1])
        elif _return[0] == "zona":
            call pulsar_zona(_return[1])
        elif _return[0] == "reto":
            call estudiar_reto(_return[1])
    jump cierre

label pulsar_zona(zona_id):
    $ zona_pulsada = partida.zona(partida.sala, zona_id)
    $ anotar_evento("explorar", objeto=zona_pulsada["clave"])
    $ partida.visitar(zona_pulsada)
    $ mostrar_fondo()
    if zona_pulsada.get("da") and zona_pulsada["da"] in partida.obtenidos:
        $ decir(zona_pulsada.get("despues") or "Aquí ya no queda nada que necesites.")
    else:
        $ decir(zona_pulsada.get("texto"))
        if zona_pulsada.get("guion"):
            call expression zona_pulsada["guion"]
        if zona_pulsada.get("da"):
            $ recoger(zona_pulsada["da"])
            $ mostrar_fondo()
    if zona_pulsada.get("cerradura"):
        call abrir_cerradura(zona_pulsada["cerradura"])
    if zona_pulsada.get("pasos"):
        call elegir_paso(zona_pulsada["clave"], zona_pulsada["pasos"])
    if zona_pulsada.get("reto"):
        call estudiar_reto(zona_pulsada["reto"])
    if zona_pulsada.get("va_a"):
        $ partida.ir_a(zona_pulsada["va_a"])
    return

# Cierre. `final_abandono` llega desde el menú de pausa.

label cierre:
    $ jugando = False
    $ comprobar_reloj()
    $ reloj.detener()
    $ resultado_final = "completado" if not reloj.activo else ("prorroga" if reloj.en_prorroga else "a_tiempo")
    hide screen reloj_hud
    hide screen notify
    $ mostrar_fondo(principal=True)
    if hay_guion("decision_final"):
        call expression "decision_final"
    jump desenlace

label abandonar_partida:
    $ jugando = False
    $ reloj.detener()
    $ resultado_final = "abandono"
    hide screen reloj_hud
    hide screen pausa
    hide screen confirmar_abandono
    hide screen examinar
    hide screen pistas
    hide screen cuaderno
    jump desenlace

label desenlace:
    hide screen notify
    $ anotar_evento("final", opcion=resultado_final)
    $ mostrar_fondo(principal=True)
    if resultado_final == "abandono":
        call expression "final_abandono"
    elif resultado_final == "prorroga":
        call expression "final_prorroga"
    else:
        call expression "final_a_tiempo"
    if resultado_final == "abandono":
        call screen tarjeta("Fin de la partida", JUEGO["titulo"], JUEGO["final"]["abandonada"], "Responder encuesta final", xalign=0.94)
    else:
        call screen tarjeta("Partida completada", JUEGO["titulo"], JUEGO["final"]["completada"], "Responder encuesta final", xalign=0.94)
    $ anotar_evento("fin_juego")
    call encuesta_posterior
    $ registro_actual.terminar("abandonada" if resultado_final == "abandono" else "completada")
    # Después de la encuesta, para que no influya en la confianza declarada.
    call screen resumen_final(resumen_partida.resumen(partida))
    call screen exportar_registro
    $ MainMenu(confirm=False)()
    return
