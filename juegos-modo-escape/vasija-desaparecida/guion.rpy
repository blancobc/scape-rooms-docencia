label presentacion:
    "Son las 21:45. Hace cinco minutos saltó la alarma del museo: ha desaparecido la vasija."
    show profesora preocupada at a_la_izquierda with dissolve
    profesora "SQLman, ¡por fin! Los ladrones se han marchado con ella."
    "SQLman: «No necesito pillarlos con las manos en la masa. Solo necesito las pistas para encontrarlos»."
    profesora "Tenemos testigos, pero sus datos están en notas sueltas. Hay que meterlo todo en una base de datos."
    profesora "La furgoneta saldrá de la ciudad en 45 minutos. Si te atascas, pregúntame."
    hide profesora with dissolve
    "Explora las salas. Lo que todavía no has mirado tiene una marca que destella. Las flechas llevan a otro sitio."
    return

label llegada_museo:
    scene expression fondo_de("museo")
    show tecnico preocupado at a_la_izquierda with dissolve
    tecnico "Yo solo fui a por un café. Bueno, a por dos."
    hide tecnico with dissolve
    return

label decision_final:
    show profesora pensativa at a_la_izquierda with dissolve
    profesora "Caso resuelto. Pero la dirección del museo quiere saber qué hacer con los datos de sus visitantes."
    hide profesora with dissolve
    call decidir("datos", "¿Qué hacéis con los datos de los visitantes del museo?", "La dirección quiere evitar otro robo y la ley obliga a proteger los datos personales.", [
        ("borrar", "Borrar a los 30 días", "Se reduce lo que puede filtrarse. Un robo preparado durante meses dejaría menos rastro."),
        ("guardar", "Guardar 2 años", "La policía tendrá más con qué investigar. Habrá que proteger los datos de miles de personas."),
        ("anonimos", "Solo datos anónimos", "Casi no hay riesgo para los visitantes. Si vuelve a pasar, habrá que buscar las pistas en otro sitio."),
    ], ods=16, datos=[
        ["", "30 días", "2 años", "Anónimos"],
        ["Ayuda ante otro robo", "Si es reciente", "Alta", "Muy baja"],
        ["Riesgo si hay una brecha", "Medio", "Alto", "Muy bajo"],
        ["Coste anual", "1.000 €", "4.000 €", "1.500 €"],
    ])
    return

label final_a_tiempo:
    show profesora contenta at a_la_izquierda with dissolve
    profesora "La patrulla ha detenido la furgoneta en el último semáforo. La vasija iba dentro, envuelta en una manta."
    profesora "Buen trabajo, SQLman."
    return

label final_prorroga:
    show profesora contenta at a_la_izquierda with dissolve
    profesora "La furgoneta ya había salido, pero con el nombre la han parado en la autopista. La vasija vuelve al museo."
    profesora "Más vale tarde, SQLman."
    return

label final_abandono:
    show profesora preocupada at a_la_izquierda with dissolve
    profesora "El caso queda abierto. La vitrina sigue vacía."
    return
