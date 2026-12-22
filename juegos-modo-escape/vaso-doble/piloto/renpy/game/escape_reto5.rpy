# Reto 5 · Todavía cabe uno más, decisión del aviso (ODS 12) y finales (DISENO.md, secciones 2 y 5).
# Diagnóstico: hora a la que se bloquea la máquina con la guarda actual (07:58:40).
# Reparación: when(depositoLleno) frente a guarda, plazo o condición inversa. Sin dígito.

image encargada pensando = Transform("images/encargada-pensativa.webp", xysize=(660, 610), fit="contain")

init python:
    BLOQUEAR = ("bloquearDevoluciones", None, "bloquearDevoluciones()")
    HORA_RETO5 = 7 * 3600 + 58 * 60  # 07:58:00

    def caso_capacidad(nombre, lleno_inicial, eventos, bloqueos, estado):
        return dict(
            nombre=nombre, inicio=HORA_RETO5, fin=HORA_RETO5 + 60,
            variables={"depositoLleno": lleno_inicial}, eventos=eventos,
            espera=dict(acciones={"bloquearDevoluciones": bloqueos}, estado_final=estado),
        )

    def clasificar_reto5(transiciones):
        t = transiciones[0]
        if t["evento"] == "when":
            return None if t["parametro"] == "depositoLleno" else "condicion_inversa"
        return {"llamada": "guarda_sin_evento", "after": "plazo"}[t["evento"]]

    RETOS_ESCAPE[5] = dict(
        estados=["Disponible", "Depósito lleno"],
        inicial="Disponible",
        transiciones=[
            dict(id="t1", origen="Disponible", destino="Depósito lleno", accion=BLOQUEAR),
        ],
        # Defectuoso: la guarda solo se evalúa cuando llega comprobarCapacidad().
        editables={"t1": [
            dict(id="evento", nombre="Evento y guarda", inicial=0, opciones=[
                ({"evento": "llamada", "nombre": "comprobarCapacidad", "parametro": None,
                  "guarda": ("depositoLleno", "==", True)}, "comprobarCapacidad() [depositoLleno]"),
                ({"evento": "when", "parametro": "depositoLleno", "guarda": None}, "when(depositoLleno)"),
                ({"evento": "after", "parametro": 5, "guarda": None}, "after(5 s)"),
                ({"evento": "when", "parametro": "not depositoLleno", "guarda": None}, "when(not depositoLleno)"),
            ]),
        ]},
        casos=[
            caso_capacidad("El sensor pasa a lleno sin que nadie devuelva", False,
                           [(HORA_RETO5 + 10, "cambio", "depositoLleno", True)],
                           [HORA_RETO5 + 10], "Depósito lleno"),
            caso_capacidad("Hay espacio y se comprueba la capacidad", False,
                           [(HORA_RETO5 + 20, "llamada", "comprobarCapacidad", {})],
                           [], "Disponible"),
            caso_capacidad("Se vacía el depósito", True,
                           [(HORA_RETO5 + 10, "cambio", "depositoLleno", False)],
                           [], "Disponible"),
        ],
        clasificar=clasificar_reto5,
        objetivo="Bloquear las devoluciones en cuanto el sensor marque lleno, sin esperar a otro evento.",
        resumen="when(depositoLleno) reacciona en el instante en que el sensor pasa de falso a verdadero, sin esperar a otro evento.",
        diagnostico=dict(
            tipo="hora",
            diagrama_titulo="Control de capacidad instalado anoche",
            material_titulo="Registro del sensor de lleno",
            material=[
                "07:58:10   depositoLleno: falso → verdadero",
                "07:58:25   detectarVaso()",
                "07:58:40   comprobarCapacidad()",
                "           (tras recoger el vaso)",
            ],
            pregunta="Con el diagrama tal como está, ¿a qué hora pasó la máquina a «Depósito lleno»?",
            unidad="",
            correcta="07:58:40",
            errores={"07:58:10": "guarda_como_cambio", "07:58:25": "al_detectar"},
            retro={
                "guarda_como_cambio": "Una guarda no es un evento: solo se comprueba cuando llega el evento de su transición. ¿Qué evento es?",
                "al_detectar": "detectarVaso() no aparece en este diagrama. ¿Qué evento dispara la transición a «Depósito lleno»?",
            },
            retro_otro="Busca en el registro el evento que dispara la transición y comprueba si en ese momento se cumple la guarda.",
            conclusion="La máquina no se bloqueó hasta las 07:58:40, cuando llegó comprobarCapacidad(). Entre tanto aceptó un vaso más con el depósito lleno.",
            siguiente="Ahora cámbialo en el editor del panel técnico.",
        ),
    )

    UMBRALES_AVISO = (50, 80, 95, 100)

# Tras reparar el reto 5: el reloj se detiene y se decide el aviso preventivo.
label cierre:
    $ reloj.detener()
    $ tipo_final = "a_tiempo" if reloj.restante() > 0 else "prorroga"
    hide screen reloj_hud
    hide screen pantalla_maquina
    scene fondo_cafeteria
    show encargada pensando at junto_mostrador
    with dissolve
    encargada "Vale, ya sabe cuándo está lleno. ¿Podemos conseguir que me avise antes de que haya seis personas esperando?"
    call screen configurar_aviso
    call decidir_aviso
    jump final_escape

label decidir_aviso:
    call screen elegir_aviso
    $ umbral_aviso = _return
    $ registro_actual.respuesta("aviso_preventivo", umbral_aviso, reto=5, paso="ods", tipo_respuesta="eleccion")
    call screen consecuencia_aviso(umbral_aviso)
    $ registro_actual.respuesta("confirmacion_aviso", _return, reto=5, paso="ods", tipo_respuesta="eleccion")
    if _return == "revisar":
        jump decidir_aviso
    return

# Abandono voluntario desde el menú de pausa.
label final_abandono:
    $ renpy.set_return_stack([])
    hide screen confirmar_abandono
    hide screen pausa
    hide screen pistas
    hide screen examinar
    $ reloj.detener()
    $ tipo_final = "abandono"
    $ umbral_aviso = None
    hide screen reloj_hud
    hide screen pantalla_maquina
    jump final_escape

label final_escape:
    scene fondo_cafeteria with dissolve
    show encargada hablando at junto_mostrador with dissolve
    if tipo_final == "a_tiempo":
        show encargada contenta at junto_mostrador
        "Son las ocho menos poco. Cuando la encargada sube la persiana, la máquina ya espera el primer vaso."
        encargada "¡Y antes de abrir! Un vaso, un euro, y el depósito avisa cuando se llena. Así da gusto."
    elif tipo_final == "prorroga":
        "Las puertas se abrieron a las ocho con la máquina todavía a medias. Por suerte, el primer café tarda un rato en convertirse en vaso vacío."
        encargada "Hemos abierto con la máquina en obras, pero ya funciona. La cola casi ni se ha enterado."
    else:
        "Dejas el panel como está. A las ocho, la cafetería abre con la máquina fuera de servicio y un cartel escrito a mano."
        encargada "Hoy los vasos, a la bandeja de siempre. Ya llamaré al técnico. Otra vez."
    $ anotar_evento("final", opcion=tipo_final)

    if umbral_aviso is not None:
        "Más tarde, durante el descanso de media mañana, llega el momento de comprobar el aviso."
        if umbral_aviso == 80:
            show encargada contenta at junto_mostrador with dissolve
            "Cuando el depósito alcanza el 80 por ciento de su capacidad, suena el móvil de la encargada. Quedan unos diez minutos de margen al ritmo previsto."
            encargada "Qué detalle. Esta vez me llama antes de montar la cola."
        elif umbral_aviso == 50:
            show encargada pensando at junto_mostrador with dissolve
            "Con el depósito a la mitad llega el aviso. La encargada organiza una revisión con margen."
            encargada "Todavía cabe media cafetería. Bueno, voy organizándome."
        elif umbral_aviso == 95:
            show encargada preocupada at junto_mostrador with dissolve
            "El aviso llega casi al llenarse. La máquina se bloquea antes de que el personal pueda acudir."
            encargada "Me ha avisado. La cola también."
        else:
            show encargada preocupada at junto_mostrador with dissolve
            "El aviso llega con el depósito lleno. Durante los cinco minutos de espera, las devoluciones quedan interrumpidas."
            encargada "El móvil y la cola me lo han dicho a la vez."

    if tipo_final == "abandono":
        call screen tarjeta("Fin de la partida", "Operación Vaso Doble", "La máquina se queda fuera de servicio. Tus respuestas hasta ahora quedan registradas.", "Responder encuesta final", xalign=0.96)
    else:
        call screen tarjeta("Reparación completada", "Operación Vaso Doble", "Reparaste los cinco fallos y configuraste el aviso de capacidad. El circuito de devolución permite lavar los vasos y volver a usarlos.", "Responder encuesta final", xalign=0.96)
    $ registro_actual.cerrar_reto()
    $ registro_actual.anotar("fin_juego")
    call encuesta_posterior
    $ registro_actual.terminar("abandonada" if tipo_final == "abandono" else "completada")
    call screen exportar_registro
    return

default umbral_aviso = None
default tipo_final = ""

screen confirmar_abandono():
    modal True
    zorder 110
    add Solid("#071e22c8")
    frame:
        align (0.5, 0.5)
        xsize 760
        padding (34, 30)
        background Solid("#10292e")
        vbox:
            spacing 18
            text "¿Abandonar la reparación?" size 32
            text "La cafetería abrirá con la máquina fuera de servicio. Lo que has hecho hasta ahora queda registrado y después responderás la encuesta final." size 23
            hbox:
                spacing 16
                textbutton "Seguir intentándolo" action Hide("confirmar_abandono") style "boton"
                textbutton "Sí, abandonar" action Jump("final_abandono") style "boton"
    key "game_menu" action Hide("confirmar_abandono")

screen configurar_aviso():
    modal True
    add Solid("#071e22b8")
    frame:
        align (0.5, 0.5)
        xsize 950
        padding (34, 30)
        background Solid("#10292e")
        vbox:
            spacing 18
            text "Un aviso antes de llegar al límite" size 34
            text "Capacidad: 100 vasos.\nLlegadas durante el descanso: unos 2 vasos/minuto.\nEl personal tarda 5 minutos en acudir." size 25
            text "ODS 12 · Producción y consumo responsables" size 24 color "#a6ead5"
            text "Elige cuándo avisar para mantener el circuito de reutilización y organizar el trabajo del personal. El bloqueo al llenarse sigue activo." size 23
            textbutton "Configurar el aviso" action Return() style "boton"
    key "game_menu" action Show("pausa")

screen elegir_aviso():
    modal True
    add Solid("#071e22b8")
    frame:
        align (0.5, 0.5)
        xsize 1000
        padding (34, 30)
        background Solid("#10292e")
        vbox:
            spacing 16
            text "¿Cuándo debe avisar al personal?" size 34
            text "100 vasos · 2 vasos/minuto · 5 minutos para acudir" size 24
            for umbral in UMBRALES_AVISO:
                textbutton ("Solo al llenarse" if umbral == 100 else "Al %d %%" % umbral) action Return(umbral) style "boton"
    key "game_menu" action Show("pausa")

screen consecuencia_aviso(umbral):
    modal True
    add Solid("#071e22b8")
    frame:
        align (0.5, 0.5)
        xsize 1040
        padding (34, 30)
        background Solid("#10292e")
        vbox:
            spacing 16
            text "Consecuencias de la configuración" size 32
            if umbral == 80:
                text "Margen adecuado para este caso" size 29 color "#a6ead5"
                text "Quedan 20 plazas, unos 10 minutos. El personal llega en 5 minutos, antes del bloqueo." size 24
            elif umbral == 50:
                text "Aviso muy anticipado" size 29 color "#ffcd9a"
                text "Quedan 50 plazas, unos 25 minutos. Hay margen de sobra, pero habrá que revisar y organizar el recambio antes y con más frecuencia si se sustituye a media capacidad." size 24
            elif umbral == 95:
                text "El aviso llega tarde" size 29 color "#ffb1a7"
                text "Quedan 5 plazas, unos 2,5 minutos. El personal tarda 5 minutos: el servicio puede interrumpirse unos 2,5 minutos." size 24
            else:
                text "El aviso coincide con el bloqueo" size 29 color "#ffb1a7"
                text "La máquina ya está llena. Las devoluciones se interrumpen durante los 5 minutos que tarda el personal." size 24
            text "Los tiempos suponen una llegada constante. Si cambia la afluencia o el tiempo de respuesta, hay que revisar el umbral." size 22
            text "Evitar interrupciones facilita que los vasos vuelvan a recogerse, lavarse y reutilizarse." size 23
            hbox:
                spacing 16
                textbutton "Cambiar configuración" action Return("revisar") style "boton"
                textbutton "Mantener configuración" action Return("mantener") style "boton"
    key "game_menu" action Show("pausa")
