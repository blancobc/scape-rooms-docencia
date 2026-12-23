# Guion del juego de muestra: presentación, decisión final y desenlaces.

default lista_compartida = ""

label presentacion:
    "Son las 13:45. El edificio cierra a las 14:00 y en la biblioteca ya no queda casi nadie."
    show alumna preocupada at a_la_izquierda with dissolve
    alumna "¡Menos mal que vienes! El trabajo del grupo se entrega hoy a las dos y nos lo han devuelto: «Faltan citas»."
    alumna "Hay que terminarlo en la sala de ordenadores. La tarjeta para entrar está en el fichero, en un cajón que ya no recuerdo."
    hide alumna
    show conserje neutro at a_la_izquierda
    with dissolve
    conserje "En un cuarto de hora cierro. Si os atascáis, preguntadme, pero mientras os lo explico el reloj no se para."
    hide conserje with dissolve
    "Explora las salas y termina el trabajo antes del cierre. Lo que todavía no has mirado tiene una marca que destella. Las flechas llevan a otro sitio."
    return

label decision_final:
    show alumna contenta at a_la_izquierda with dissolve
    alumna "¡Ya cuadra todo! Nos ha costado encontrar buenas fuentes sobre este tema. ¿Qué hacemos con la lista?"
    hide alumna with dissolve
    call decidir("lista", "¿Qué hacéis con la lista de fuentes?", "Otros grupos trabajarán el mismo tema el curso que viene. De lo que decidáis depende que partan de buenas fuentes o de cero.", [
        ("compartir", "Compartirla con toda la clase", "Más gente parte de fuentes ya revisadas. Alguien tiene que mantenerla al día, y habrá quien no busque más allá."),
        ("comentar", "Compartirla con un comentario de cada fuente", "Quien la use sabrá para qué sirve cada obra. A cambio, os lleva una tarde más de trabajo."),
        ("guardar", "Guardarla para el grupo", "No os da más trabajo y cada grupo aprende a buscar. Los demás tendrán que empezar de cero."),
    ], ods=4, datos=[
        ["", "Compartirla", "Con comentarios", "Guardarla"],
        ["Trabajo para el grupo", "Mantenerla al día", "Una tarde más", "Ninguno"],
        ["Quién parte de buenas fuentes", "Toda la clase", "Toda la clase", "Solo vuestro grupo"],
        ["Riesgo", "Que nadie busque más allá", "Que se lean los comentarios y no las obras", "Que los demás empiecen de cero"],
    ])
    $ lista_compartida = _return
    return

label final_a_tiempo:
    show conserje contento at a_la_izquierda with dissolve
    conserje "Las dos menos poco. Esto sí que es puntualidad."
    call cierre_lista
    return

label final_prorroga:
    show conserje neutro at a_la_izquierda with dissolve
    conserje "Hace un rato que tenía que haber cerrado. Venga, enviadlo y a comer."
    call cierre_lista
    return

label cierre_lista:
    hide conserje
    show alumna contenta at a_la_izquierda
    with dissolve
    if lista_compartida == "guardar":
        alumna "Trabajo enviado. La lista se queda en nuestra carpeta."
    else:
        alumna "Trabajo enviado. Y la lista, en el foro de la clase."
    return

label final_abandono:
    show alumna preocupada at a_la_izquierda with dissolve
    alumna "Lo entrego como está y pido una prórroga. Gracias por intentarlo."
    return
