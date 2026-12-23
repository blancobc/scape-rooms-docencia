# Guion de Operación Vaso Doble: presentación, encargada, puesta en servicio, decisión y finales.

default umbral_aviso = None

# Texto de la pantalla de la máquina. Va detrás de las demás pantallas.
init python:
    config.overlay_screens.append("pantalla_maquina")

screen pantalla_maquina():
    zorder -1
    if partida is not None and fondo_visible == "maquina":
        $ en_servicio = "candado" in partida.cerraduras
        # En servicio la pantalla se enciende en verde menta: el texto pasa a oscuro.
        text ("Inserta el vaso" if en_servicio else "Fuera de servicio"):
            pos (872, 195)
            anchor (0.5, 0.5)
            xmaximum 190
            textalign 0.5
            size 19
            color ("#103c3b" if en_servicio else "#b5fff0")

label presentacion:
    "Son las 07:30. La cafetería de la facultad abre a las 08:00 y todavía no hay nadie en las mesas."
    "Anoche, el técnico instaló una actualización del controlador de la máquina de devolución de vasos y se marchó sin probarla. Desde entonces circula por el grupo de clase el vídeo «Cómo financiar el café de todo el cuatrimestre»: la máquina abona dos euros por cada vaso."
    "Antes del cierre, varios estudiantes estuvieron devolviendo los mismos vasos una y otra vez. El depósito ha amanecido lleno."
    show encargada neutra at a_la_izquierda with dissolve
    encargada "Menos mal que llegas. Necesito la máquina en servicio antes de abrir. Como se corra más la voz, hoy nos van a salir caros los cafés."
    show encargada preocupada at a_la_izquierda with dissolve
    "Te entrega la llave del panel técnico."
    encargada "Y ya que estás, deja programada la revisión semanal para mañana. Te he dejado los detalles en el mostrador."
    hide encargada with dissolve
    "Tienes media hora. Explora la cafetería, encuentra lo que necesitas y deja la máquina en servicio antes de que abran las puertas."
    "Si te atascas, puedes llamar a la encargada, pero cada pista te costará tiempo. Cada código erróneo en un candado, también."
    "Lo que todavía no has mirado tiene una marca que destella. Las flechas llevan a otro sitio. Si no encuentras algo, pulsa «Ver zonas» o la tecla Z."
    return

label encargada_nota:
    show encargada neutra at a_la_izquierda with dissolve
    encargada "La revisión semanal tiene que quedar programada para mañana a las ocho en punto. Te lo he apuntado aquí."
    encargada "Que no se ponga a revisar en plena cola, que ya nos conocemos."
    hide encargada with dissolve
    return

label encargada_charla:
    show encargada neutra at a_la_izquierda with dissolve
    if "candado" in partida.cerraduras:
        encargada "¡Ya devuelve vasos! Mira el depósito, que anoche lo dejaron hasta arriba."
    elif reloj.restante() <= 300:
        encargada "Ya hay gente esperando en la puerta. ¿Cómo lo llevas?"
    else:
        encargada "Si te atascas, llámame. Eso sí, mientras te lo explico, el reloj no se para."
    hide encargada with dissolve
    return

label ver_banco:
    call screen tablero_banco(["r1", "r2", "r3", "r4"])
    return

label puesta_en_servicio:
    $ partida.ir_a("maquina")
    $ mostrar_fondo()
    "Levantas el interruptor y la máquina arranca con un pitido. La compuerta se abre."
    "Para probarla, devuelves un vaso de la bandeja. La máquina lo acepta, aunque el depósito ya estaba lleno con los vasos de anoche."
    "Merece la pena mirar el depósito por la rejilla."
    return

label decision_final:
    show encargada pensativa at a_la_izquierda with dissolve
    encargada "Vale, ya sabe cuándo está lleno. ¿Podemos conseguir que me avise antes de que haya seis personas esperando?"
    call decidir("aviso_preventivo", "¿Cuándo debe avisar al personal?", "Capacidad: 100 vasos.\nLlegadas durante el descanso: unos 2 vasos/minuto.\nEl personal tarda 5 minutos en acudir.\n\nElige cuándo avisar para mantener el circuito de reutilización y organizar el trabajo del personal. El bloqueo al llenarse sigue activo.", [
        ("50", "Al 50 %", "Aviso muy anticipado. Quedan 50 plazas, unos 25 minutos. Hay margen de sobra, pero habrá que revisar y organizar el recambio antes y con más frecuencia si se sustituye a media capacidad.\n\nLos tiempos suponen una llegada constante. Si cambia la afluencia o el tiempo de respuesta, hay que revisar el umbral.\n\nEvitar interrupciones facilita que los vasos vuelvan a recogerse, lavarse y reutilizarse."),
        ("80", "Al 80 %", "Margen adecuado para este caso. Quedan 20 plazas, unos 10 minutos. El personal llega en 5 minutos, antes del bloqueo.\n\nLos tiempos suponen una llegada constante. Si cambia la afluencia o el tiempo de respuesta, hay que revisar el umbral.\n\nEvitar interrupciones facilita que los vasos vuelvan a recogerse, lavarse y reutilizarse."),
        ("95", "Al 95 %", "El aviso llega tarde. Quedan 5 plazas, unos 2,5 minutos. El personal tarda 5 minutos: el servicio puede interrumpirse unos 2,5 minutos.\n\nLos tiempos suponen una llegada constante. Si cambia la afluencia o el tiempo de respuesta, hay que revisar el umbral.\n\nEvitar interrupciones facilita que los vasos vuelvan a recogerse, lavarse y reutilizarse."),
        ("100", "Solo al llenarse", "El aviso coincide con el bloqueo. La máquina ya está llena. Las devoluciones se interrumpen durante los 5 minutos que tarda el personal.\n\nLos tiempos suponen una llegada constante. Si cambia la afluencia o el tiempo de respuesta, hay que revisar el umbral.\n\nEvitar interrupciones facilita que los vasos vuelvan a recogerse, lavarse y reutilizarse."),
    ], ods=12)
    $ umbral_aviso = int(_return)
    return

label final_a_tiempo:
    show encargada contenta at a_la_izquierda with dissolve
    "Son las ocho menos poco. Cuando la encargada sube la persiana, la máquina ya espera el primer vaso."
    encargada "¡Y antes de abrir! Un vaso, un euro, y el depósito avisa cuando se llena. Así da gusto."
    call final_aviso
    return

label final_prorroga:
    show encargada neutra at a_la_izquierda with dissolve
    "Las puertas se abrieron a las ocho con la máquina todavía a medias. Por suerte, el primer café tarda un rato en convertirse en vaso vacío."
    encargada "Hemos abierto con la máquina en obras, pero ya funciona. La cola casi ni se ha enterado."
    call final_aviso
    return

label final_abandono:
    show encargada neutra at a_la_izquierda with dissolve
    "Dejas el panel como está. A las ocho, la cafetería abre con la máquina fuera de servicio y un cartel escrito a mano."
    encargada "Hoy los vasos, a la bandeja de siempre. Ya llamaré al técnico. Otra vez."
    return

label final_aviso:
    "Más tarde, durante el descanso de media mañana, llega el momento de comprobar el aviso."
    if umbral_aviso == 80:
        show encargada contenta at a_la_izquierda with dissolve
        "Cuando el depósito alcanza el 80 por ciento de su capacidad, suena el móvil de la encargada. Quedan unos diez minutos de margen al ritmo previsto."
        encargada "Qué detalle. Esta vez me llama antes de montar la cola."
    elif umbral_aviso == 50:
        show encargada pensativa at a_la_izquierda with dissolve
        "Con el depósito a la mitad llega el aviso. La encargada organiza una revisión con margen."
        encargada "Todavía cabe media cafetería. Bueno, voy organizándome."
    elif umbral_aviso == 95:
        show encargada preocupada at a_la_izquierda with dissolve
        "El aviso llega casi al llenarse. La máquina se bloquea antes de que el personal pueda acudir."
        encargada "Me ha avisado. La cola también."
    else:
        show encargada preocupada at a_la_izquierda with dissolve
        "El aviso llega con el depósito lleno. Durante los cinco minutos de espera, las devoluciones quedan interrumpidas."
        encargada "El móvil y la cola me lo han dicho a la vez."
    return
