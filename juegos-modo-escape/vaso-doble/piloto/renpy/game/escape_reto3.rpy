# Reto 3 · Cinco segundos (DISENO.md, sección 5).
# Diagnóstico: segundo en que se cierra la compuerta con after(0 s) (07:12:06).
# Reparación: estado de origen y plazo del after: desde «Esperando vaso», after(5 s).
# Dígito: 5 (segundos de espera).

init python:
    ABRIR = ("abrirCompuerta", None, "abrirCompuerta()")
    CERRAR = ("cerrarCompuerta", None, "cerrarCompuerta()")
    HORA_RETO3 = 7 * 3600 + 12 * 60  # 07:12:00, la máquina queda en «Disponible»

    def clasificar_reto3(transiciones):
        t = transiciones[2]
        if t["origen"] != "Esperando vaso":
            return "origen_desde_" + {"Disponible": "disponible", "Validando vaso": "validando"}[t["origen"]]
        return None if t["parametro"] == 5 else "plazo_%d_s" % t["parametro"]

    RETOS_ESCAPE[3] = dict(
        estados=["Disponible", "Esperando vaso", "Validando vaso"],
        inicial="Disponible",
        transiciones=[
            dict(id="t1", origen="Disponible", destino="Esperando vaso", evento="llamada",
                 nombre="iniciarDevolucion", accion=ABRIR),
            dict(id="t2", origen="Esperando vaso", destino="Validando vaso", evento="llamada", nombre="detectarVaso"),
            dict(id="t3", origen="Esperando vaso", destino="Disponible", evento="after", accion=CERRAR),
        ],
        # Defectuoso: after(0 s) desde «Esperando vaso»: la compuerta se cierra al abrirse.
        editables={"t3": [
            dict(id="origen", nombre="Estado de origen", inicial=1, opciones=[
                ({"origen": "Disponible"}, "Disponible"),
                ({"origen": "Esperando vaso"}, "Esperando vaso"),
                ({"origen": "Validando vaso"}, "Validando vaso"),
            ]),
            dict(id="plazo", nombre="Plazo", inicial=0, opciones=[
                ({"parametro": 0}, "0 s"),
                ({"parametro": 3}, "3 s"),
                ({"parametro": 5}, "5 s"),
                ({"parametro": 8}, "8 s"),
            ]),
        ]},
        casos=[
            dict(
                nombre="Abrir la compuerta y no meter ningún vaso",
                inicio=HORA_RETO3, fin=HORA_RETO3 + 30,
                eventos=[(HORA_RETO3 + 6, "llamada", "iniciarDevolucion", {})],
                espera=dict(acciones={"cerrarCompuerta": [HORA_RETO3 + 11]}, estado_final="Disponible"),
            ),
            dict(
                nombre="Meter el vaso 3 s después de abrir",
                inicio=HORA_RETO3, fin=HORA_RETO3 + 30,
                eventos=[(HORA_RETO3 + 6, "llamada", "iniciarDevolucion", {}),
                         (HORA_RETO3 + 9, "llamada", "detectarVaso", {})],
                espera=dict(acciones={"cerrarCompuerta": []}, estado_final="Validando vaso"),
            ),
        ],
        clasificar=clasificar_reto3,
        objetivo="La compuerta espera 5 s desde que se abre; si llega un vaso antes, pasa a validarlo.",
        resumen="El plazo empieza al entrar en «Esperando vaso»: la compuerta espera cinco segundos desde que se abre.",
        diagnostico=dict(
            tipo="numero",
            diagrama_titulo="Temporizador instalado anoche",
            material_titulo="Pantalla · Última devolución",
            material=[
                "07:12:00   Máquina en «Disponible»",
                "07:12:06   iniciarDevolucion()",
                "07:12:08   detectarVaso()",
                "",
                "Mensaje: «Tiempo agotado.",
                "Gracias por tu paciencia»",
            ],
            pregunta="Según el diagrama instalado, ¿en qué segundo se cerró la compuerta? (07:12:__)",
            unidad="s",
            correcta=6,
            errores={11: "plazo_previsto", 5: "cuenta_desde_disponible", 8: "al_detectar"},
            retro={
                "plazo_previsto": "Esos serían los cinco segundos que debería esperar. Mira qué plazo tiene el after instalado.",
                "cuenta_desde_disponible": "after(...) cuenta desde que se entra en su estado de origen. ¿Cuál es el origen de la transición con after?",
                "al_detectar": "detectarVaso() solo tiene efecto si la máquina sigue en «Esperando vaso». ¿Seguía ahí a las 07:12:08?",
            },
            retro_otro="Sigue el registro sobre el diagrama: ¿cuándo entra la máquina en «Esperando vaso» y cuándo vence el after?",
            conclusion="La compuerta se cerró en el segundo 6, el mismo en que se abrió: el after tiene un plazo de 0 s.",
            siguiente="Ahora corrige el temporizador en el editor del panel técnico.",
        ),
    )
