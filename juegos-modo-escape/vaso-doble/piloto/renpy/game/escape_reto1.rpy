# Reto 1 · Un vaso, dos euros (DISENO.md, sección 5).
# Diagnóstico: euros abonados en la secuencia del ticket con el diagrama defectuoso (4 €).
# Reparación: dejar / abonar(1 €) solo en confirmarRecogida(). Dígito: 1 (€ por vaso).

init python:
    ABONO = ("abonar", 1, "abonar(1 €)")
    OPCIONES_ABONO = [({"accion": None}, "Sin acción"), ({"accion": ABONO}, "/ abonar(1 €)")]

    def ranura_abono(inicial):
        return [dict(id="accion", nombre="Acción", opciones=OPCIONES_ABONO, inicial=inicial)]

    ERRORES_REPARACION_1 = {
        frozenset(["t3"]): None,
        frozenset(["t2", "t3"]): "sin_cambios",
        frozenset(["t2"]): "abono_al_validar",
        frozenset(["t1"]): "abono_al_iniciar",
        frozenset(["t4"]): "abono_al_retirar",
        frozenset(): "sin_abono",
    }

    def clasificar_reto1(transiciones):
        con_abono = frozenset(t["id"] for t in transiciones if t.get("accion") and t["accion"][0] == "abonar")
        return ERRORES_REPARACION_1.get(con_abono, "varios_abonos")

    def llamadas(*secuencia):
        return [(t, "llamada", nombre, {}) for t, nombre in secuencia]

    RETOS_ESCAPE[1] = dict(
        estados=["Disponible", "Esperando vaso", "Vaso validado"],
        inicial="Disponible",
        transiciones=[
            dict(id="t1", origen="Disponible", destino="Esperando vaso", evento="llamada", nombre="iniciarDevolucion"),
            dict(id="t2", origen="Esperando vaso", destino="Vaso validado", evento="llamada", nombre="validarVaso"),
            dict(id="t3", origen="Vaso validado", destino="Disponible", evento="llamada", nombre="confirmarRecogida"),
            dict(id="t4", origen="Vaso validado", destino="Esperando vaso", evento="llamada", nombre="retirarVaso"),
        ],
        # El diagrama defectuoso abona al validar y al confirmar la recogida.
        editables={"t1": ranura_abono(0), "t2": ranura_abono(1), "t3": ranura_abono(1), "t4": ranura_abono(0)},
        casos=[
            dict(
                nombre="Devolución normal",
                eventos=llamadas((0, "iniciarDevolucion"), (2, "validarVaso"), (3, "confirmarRecogida")),
                espera=dict(abonado=1, estado_final="Disponible"),
            ),
            dict(
                nombre="El truco del vídeo (validar y retirar dos veces)",
                eventos=llamadas((0, "iniciarDevolucion"), (2, "validarVaso"), (3, "retirarVaso"),
                                 (6, "validarVaso"), (7, "retirarVaso"), (9, "validarVaso"), (11, "confirmarRecogida")),
                espera=dict(abonado=1, estado_final="Disponible"),
            ),
            dict(
                nombre="Abrir la compuerta y marcharse sin vaso",
                eventos=llamadas((0, "iniciarDevolucion")),
                espera=dict(abonado=0),
            ),
        ],
        clasificar=clasificar_reto1,
        objetivo="Un vaso, un euro: abonar 1 € solo cuando el vaso cae al depósito, y nada si se retira o no se mete.",
        resumen="El abono está solo en la transición que confirma que el vaso ha caído al depósito: un vaso, un euro.",
        diagnostico=dict(
            diagrama_titulo="Diagrama instalado anoche",
            material_titulo="DEV-02 · Registro de eventos · 12/12",
            material=[
                "21:47:03   iniciarDevolucion()",
                "21:47:05   validarVaso()",
                "21:47:06   retirarVaso()",
                "21:47:09   validarVaso()",
                "21:47:10   retirarVaso()",
                "21:47:12   validarVaso()",
                "21:47:14   confirmarRecogida()",
                "Vasos recogidos: 1",
            ],
            pregunta="Sigue el ticket sobre el diagrama tal como está. ¿Cuántos euros abonó la máquina en esta secuencia?",
            unidad="€",
            correcta=4,
            errores={1: "esperado", 2: "una_pasada", 3: "solo_validar", 7: "todos_eventos"},
            retro={
                "esperado": "Ese sería el abono correcto: un vaso, un euro. La pregunta es cuánto abonó la máquina defectuosa, con el diagrama tal como está.",
                "una_pasada": "validarVaso() aparece varias veces en el ticket. Cada vez que se dispara esa transición, se ejecuta su acción.",
                "solo_validar": "Revisa también la transición que confirma la recogida: ¿lleva alguna acción?",
                "todos_eventos": "No todos los eventos abonan dinero. Solo suman las transiciones que llevan / abonar(1 €).",
            },
            retro_otro="No coincide. Recorre el ticket evento a evento sobre el diagrama y suma 1 € cada vez que se dispare una transición con / abonar(1 €).",
            conclusion="La máquina abonó 4 €: 1 € en cada una de las tres validaciones y otro al confirmar la recogida, por un solo vaso.",
            siguiente="Ahora repara el diagrama en el editor de transiciones del panel técnico.",
        ),
    )
