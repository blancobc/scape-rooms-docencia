label presentacion:
    "Empieza la prueba."
    return
# La decisión de Signatura perdida, con su tabla, para probar que cabe.
label decision_final:
    call decidir("equipos", "¿Qué hacéis con el programa y los 20 ordenadores?", "El programa va justo de memoria. De lo que decidáis depende cuánto se gasta y cuántos equipos que aún funcionan se tiran.", [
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
    "Fin."
    return
label final_abandono:
    "Abandono."
    return
