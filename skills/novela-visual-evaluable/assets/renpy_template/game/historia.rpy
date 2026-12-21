## historia.rpy — DEMO de la plantilla (generado por twee_a_renpy.py: se sobrescribe sin preguntar)
## Sustitúyelo con:  python scripts/twee_a_renpy.py 03_estructura.twee -o game/historia.rpy

define CONCEPTOS = {
    "c01": "Concepto de ejemplo 1",
    "c02": "Concepto de ejemplo 2",
}

label historia:
    scene bg cafeteria with fade
    show marta normal at left with dissolve
    ma "¡Por fin llegas! Tenemos un problema con la factura del piso."
    jump hub

label hub:
    scene bg cafeteria
    if todos_vistos(["c01", "c02"]):
        jump final
    menu:
        "¿Con quién hablas primero?"
        "Con Marta" if not visto("c01"):
            jump zona_c01
        "Con Dani" if not visto("c02"):
            jump zona_c02

label zona_c01:
    $ marcar_concepto("c01")
    show marta feliz at left
    ma "Mira, esto se explica con el concepto 1."
    call pregunta(
        pid="c01_p1",
        concepto="c01",
        enunciado="¿Cuál es la respuesta correcta de ejemplo?",
        opciones=["La correcta", "Un error frecuente", "Otro error frecuente"],
        correcta=0,
        feedback=["¡Eso es!", "Ese es un error típico porque...", "Tampoco, porque..."],
        pista="Fíjate en la definición.",
        explicacion="Explicación breve y rigurosa del concepto 1.",
        quien=ma,
    )
    jump hub

label zona_c02:
    $ marcar_concepto("c02")
    hide marta
    show dani normal at right with dissolve
    da "Lo mío va del concepto 2."
    call pregunta_texto(
        pid="c02_p1",
        concepto="c02",
        enunciado="Escribe el número de ejemplo (es 40).",
        aceptadas=["40"],
        explicacion="Era 40 porque...",
        quien=da,
    )
    jump hub

label final:
    "Con todo resuelto, queda decidir qué hacer con el dinero ahorrado."
    ## Decisión de criterio (p. ej. ODS): no tiene respuesta correcta; va al CSV con correcta vacía
    menu:
        "Invertirlo en bombillas LED para todo el piso":
            $ decision_narrativa("ods", "ods_ahorro", "led")
        "Repartirlo entre los compañeros de piso":
            $ decision_narrativa("ods", "ods_ahorro", "repartir")
    "El grupo celebra que la factura ha bajado."
    jump resultados_finales
