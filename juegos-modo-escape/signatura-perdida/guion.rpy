# Guion de Signatura perdida: presentación, conserje, decisión del ODS y desenlaces.

label presentacion:
    "Son las 13:30. La biblioteca está vacía, y eso que mañana hay examen."
    show profesora preocupada at a_la_izquierda with dissolve
    profesora "¡Menos mal! A las 14:00 el programa de préstamos nuevo procesa todas las fichas, y las está mezclando."
    profesora "Esta mañana ha prestado un libro que no existe. Tres veces."
    show profesora pensativa at a_la_izquierda
    profesora "El técnico lo instaló ayer y dejó sus notas repartidas por aquí. Dice que los punteros «son como las signaturas»."
    hide profesora with dissolve
    "Una signatura no es el libro: dice dónde está. Con esa idea vas a tener que arreglar el programa."
    show profesora neutra at a_la_izquierda with dissolve
    profesora "Si te atascas, pregunta al conserje. Conoce este sitio mejor que nadie."
    hide profesora with dissolve
    "Explora la biblioteca. Lo que todavía no has mirado tiene una marca que destella. Las flechas llevan a otro sitio."
    return

# Al completar el archivo. La llave la da la recompensa de la sala.
label llave_del_conserje:
    show conserje neutro at a_la_izquierda with dissolve
    if partida.superado("tomos") and partida.superado("fichas-sin-libro"):
        conserje "Veo que ya sabes leer las notas del chico. Esto se lo dejó en mi mesa."
    else:
        conserje "Las notas del chico no hay quien las entienda a la primera. Esto se lo dejó en mi mesa."
    "Te da una llave pequeña."
    show conserje pensativo at a_la_izquierda
    conserje "Treinta años guardando llaves, y todavía me preguntan si la llave es la puerta."
    hide conserje with dissolve
    return

label decision_final:
    if partida.no_superados:
        "El técnico llega y corrige lo que quedaba mal."
    show profesora pensativa at a_la_izquierda with dissolve
    profesora "El programa ya funciona, pero la biblioteca tiene 20 ordenadores de hace diez años y va justo de memoria."
    hide profesora
    show tecnico pensativo at a_la_izquierda
    with dissolve
    tecnico "Copia estructuras enteras en cada llamada. Se puede arreglar… o cambiamos los ordenadores y listo."
    hide tecnico
    show profesora neutra at a_la_izquierda
    with dissolve
    profesora "Decide tú. ¿Qué hacemos?"
    hide profesora with dissolve
    call decidir("ordenadores", "¿Qué hacéis con el programa y los 20 ordenadores?", "El programa va justo de memoria. De lo que decidáis depende cuánto se gasta y cuántos equipos que aún funcionan se tiran.", [
        ("optimizar", "Optimizar el programa", "Los ordenadores siguen en uso y no se genera basura electrónica. A cambio, son tres semanas que no se dedican a otras mejoras, y habrá que renovarlos dentro de un par de años."),
        ("renovar", "Renovar los ordenadores", "La biblioteca gana equipos para años y el programa va rápido desde el primer día. A cambio, se retiran 20 ordenadores que funcionaban y el programa sigue gastando memoria de más."),
        ("servidor", "Llevarlo a un servidor", "Los ordenadores actuales bastan y el programa se actualiza en un solo sitio. A cambio, hay un gasto fijo, un servidor siempre encendido y dependencia de la red."),
    ], ods=12, datos=[
        ["", "Optimizar el programa", "Renovar los ordenadores", "Llevarlo a un servidor"],
        ["Coste", "Tres semanas de trabajo de una persona", "9.000 €", "2.500 €, y 400 € al año"],
        ["Plazo", "Tres semanas", "Una semana", "Dos semanas"],
        ["Residuos", "Ninguno", "20 ordenadores que aún funcionan", "Ninguno"],
        ["A futuro", "Los equipos aguantan unos dos años más", "Equipos para unos ocho años", "Los equipos aguantan, pero sin red no hay préstamos"],
    ])
    return

label final_a_tiempo:
    "A las 14:00 el programa arranca. Cada ficha lleva a su libro."
    show tecnico contento at a_la_izquierda with dissolve
    tecnico "¡Funciona! Sabía que era cosa de un asterisco."
    hide tecnico
    show profesora contenta at a_la_izquierda
    with dissolve
    profesora "De un asterisco, de un `&` y de alguien que ha hecho tu trabajo."
    return

label final_prorroga:
    "El programa arranca a las 14:00 con las fichas mezcladas. Cuando terminas la corrección, el conserje ya ha atendido once reclamaciones."
    show conserje neutro at a_la_izquierda with dissolve
    conserje "Doce. Acaba de llamar uno al que le hemos prestado la fotocopiadora."
    hide conserje
    show profesora contenta at a_la_izquierda
    with dissolve
    profesora "Pero ya está arreglado. Eso es lo que cuenta."
    return

label final_abandono:
    "Dejas las notas sobre la mesa. A las 14:00, la biblioteca vuelve a las fichas de papel."
    show conserje pensativo at a_la_izquierda with dissolve
    conserje "Esas no fallan. Se pierden, pero no fallan."
    return
