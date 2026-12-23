label presentacion:
    "Empieza."
    return

label premio:
    show tecnico neutro at a_la_izquierda
    tecnico "Ya tienes otro dígito."
    return

label decision_final:
    "Decides."
    return

label final_a_tiempo:
    "A tiempo."
    return

label final_prorroga:
    show tecnico neutro at a_la_izquierda
    tecnico "En la prórroga."
    return

label final_abandono:
    show tecnico neutro at a_la_izquierda
    tecnico "Abandono."
    return
