# Reto 4 · Revisión programada (DISENO.md, sección 5).
# Diagnóstico: hora de inicio si se usara after(8 h) guardando a las 07:35 (15:35).
# Reparación: tipo de evento temporal y parámetro: at(mañana 08:00).
# Dígito: 8 (hora de la revisión).

init python:
    INICIAR_DIAGNOSTICO = ("iniciarDiagnostico", None, "iniciarDiagnostico()")
    MANANA_8 = 86400 + 8 * 3600

    def caso_guardar(hora_guardado, nombre):
        return dict(
            nombre=nombre, fin=2 * 86400,
            eventos=[(hora_guardado, "llamada", "programarDiagnostico", {})],
            espera=dict(acciones={"iniciarDiagnostico": [MANANA_8]}),
        )

    def clasificar_reto4(transiciones):
        t = transiciones[1]
        if t["evento"] == "at" and t["parametro"] == MANANA_8:
            return None
        return {"completion": "sin_evento", "after": "after_como_hora", "at": "at_hoy"}[t["evento"]]

    RETOS_ESCAPE[4] = dict(
        estados=["Disponible", "Programado", "En diagnóstico"],
        inicial="Disponible",
        transiciones=[
            dict(id="t1", origen="Disponible", destino="Programado", evento="llamada",
                 nombre="programarDiagnostico", argumento="fechaHora"),
            dict(id="t2", origen="Programado", destino="En diagnóstico", accion=INICIAR_DIAGNOSTICO),
            dict(id="t3", origen="En diagnóstico", destino="Disponible", evento="llamada", nombre="finalizarDiagnostico"),
        ],
        # Defectuoso: t2 no tiene evento, así que se dispara en cuanto se guarda la programación.
        editables={"t2": [
            dict(id="evento", nombre="Evento", inicial=0, opciones=[
                ({"evento": "completion", "parametro": 0}, "Sin evento"),
                ({"evento": "after", "parametro": 8 * 3600}, "after(8 h)"),
                ({"evento": "at", "parametro": 8 * 3600}, "at(08:00)"),
                ({"evento": "at", "parametro": MANANA_8}, "at(mañana 08:00)"),
            ]),
        ]},
        casos=[
            caso_guardar(7 * 3600 + 35 * 60, "Guardar la programación a las 07:35"),
            caso_guardar(16 * 3600, "Guardar la programación a las 16:00"),
        ],
        clasificar=clasificar_reto4,
        objetivo="La revisión empieza mañana a las 08:00, guardes cuando guardes la programación.",
        resumen="La revisión empieza en la fecha y hora programadas, guardes cuando guardes la programación.",
        diagnostico=dict(
            tipo="hora",
            diagrama_titulo="Programación instalada anoche",
            material_titulo="Nota de la encargada",
            material=[
                "Revisión semanal:",
                "mañana a las 08:00 en punto.",
                "Ni antes ni después.",
                "",
                "Pantalla:",
                "07:35  Programación guardada",
                "07:35  Autodiagnóstico en curso",
            ],
            pregunta="La encargada propone: «Ponle un after(8 h), que de aquí a mañana hay tiempo». Si guardas a las 07:35, ¿a qué hora empezaría la revisión?",
            unidad="",
            correcta="15:35",
            errores={"08:00": "after_como_hora", "07:35": "en_el_acto"},
            retro={
                "after_como_hora": "after(8 h) no indica una hora del reloj: es un plazo que empieza a contar al entrar en «Programado».",
                "en_el_acto": "Eso es lo que pasa ahora, con la transición sin evento. Calcula qué pasaría con after(8 h).",
            },
            retro_otro="after(8 h) cuenta ocho horas desde que la máquina entra en «Programado», es decir, desde que guardas.",
            conclusion="Con after(8 h) la revisión empezaría a las 15:35, en plena hora de comer. La hora depende de cuándo se guarde.",
            siguiente="Ahora elige el evento adecuado en el editor del panel técnico.",
        ),
    )
