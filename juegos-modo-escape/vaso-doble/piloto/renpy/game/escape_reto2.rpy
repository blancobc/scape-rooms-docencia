# Reto 2 · Le falta un milímetro (DISENO.md, sección 5).
# Diagnóstico: salida de cada vaso de prueba con las guardas actuales [≥ 8] y [≤ 8].
# Reparación: operador y valor de cada guarda: [altura ≥ 8] acepta, [altura < 8] rechaza.
# Dígito: 2 (vasos de prueba aceptados).

init python:
    OPCIONES_OPERADOR = [
        ({"guarda_operador": ">"}, ">"),
        ({"guarda_operador": ">="}, "≥"),
        ({"guarda_operador": "<"}, "<"),
        ({"guarda_operador": "<="}, "≤"),
    ]
    OPCIONES_VALOR = [
        ({"guarda_valor": 7.9}, "7,9"),
        ({"guarda_valor": 8.0}, "8"),
        ({"guarda_valor": 8.1}, "8,1"),
    ]

    def ranuras_guarda(operador, valor):
        return [
            dict(id="operador", nombre="Operador", opciones=OPCIONES_OPERADOR, inicial=operador),
            dict(id="valor", nombre="Valor (cm)", opciones=OPCIONES_VALOR, inicial=valor),
        ]

    def cm(altura):
        """7.9 -> "7,9"; 8.0 -> "8,0"; 7.95 -> "7,95"."""
        texto = ("%.2f" % altura).rstrip("0")
        return (texto + "0" if texto.endswith(".") else texto).replace(".", ",")

    def caso_altura(altura, destino):
        return dict(
            nombre="Vaso de %s cm" % cm(altura),
            eventos=[(0, "llamada", "validarVaso", {"altura": altura})],
            espera=dict(estado_final=destino),
        )

    def clasificar_diagnostico_reto2(respuesta):
        menor, limite, mayor = respuesta
        if respuesta == ("Rechazado", "Las dos", "Aceptado"):
            return None
        if (menor, mayor) != ("Rechazado", "Aceptado"):
            return "lectura_guardas"
        return {"Rechazado": "limite_rechazado", "Aceptado": "solo_primera_guarda", "Ninguna": "limite_ninguna"}.get(limite, "otro")

    def clasificar_reto2(transiciones):
        guardas = {t["id"]: t["guarda"] for t in transiciones}
        acepta, rechaza = guardas["ta"], guardas["tr"]
        if acepta[1:] == (">=", 8.0) and rechaza[1:] == ("<=", 8.0):
            return "sin_cambios"
        if acepta[1:] == (">", 8.0) and rechaza[1:] == ("<=", 8.0):
            return "limite_en_rechazo"
        if acepta[1:] == (">", 8.0) and rechaza[1:] == ("<", 8.0):
            return "limite_sin_salida"
        if acepta[1:] == (">=", 8.0) and rechaza[1:] == ("<", 8.0):
            return None
        if acepta[2] != rechaza[2]:
            return "valores_distintos"
        return "operadores"

    RETOS_ESCAPE[2] = dict(
        estados=["Esperando vaso", "Vaso validado", "Vaso rechazado"],
        inicial="Esperando vaso",
        transiciones=[
            dict(id="ta", origen="Esperando vaso", destino="Vaso validado", evento="llamada",
                 nombre="validarVaso", argumento="altura", guarda_variable="altura"),
            dict(id="tr", origen="Esperando vaso", destino="Vaso rechazado", evento="llamada",
                 nombre="validarVaso", argumento="altura", guarda_variable="altura"),
        ],
        # Defectuoso: [altura ≥ 8] y [altura ≤ 8]; con 8,0 cm se cumplen las dos.
        editables={"ta": ranuras_guarda(1, 1), "tr": ranuras_guarda(3, 1)},
        casos=[
            caso_altura(7.9, "Vaso rechazado"),
            caso_altura(7.95, "Vaso rechazado"),
            caso_altura(8.0, "Vaso validado"),
            caso_altura(8.1, "Vaso validado"),
        ],
        clasificar=clasificar_reto2,
        objetivo="Aceptar los vasos de 8 cm o más y rechazar el resto; cada altura debe tener una sola salida.",
        resumen="Las guardas se excluyen entre sí y cubren el límite: el vaso de 8 cm se acepta y ninguna medida activa las dos salidas.",
        diagnostico=dict(
            tipo="tabla",
            diagrama_titulo="Validación instalada anoche",
            material_titulo="Vasos de prueba del técnico",
            material=[
                "Cinta roja ······ 7,9 cm",
                "Cinta amarilla ·· 8,0 cm",
                "Cinta verde ····· 8,1 cm",
                "",
                "Especificación: se aceptan",
                "los vasos de 8 cm o más.",
            ],
            pregunta="Con las guardas tal como están, ¿por qué salida va cada vaso?",
            filas=["7,9 cm", "8,0 cm", "8,1 cm"],
            opciones=["Aceptado", "Rechazado", "Las dos", "Ninguna"],
            clasificar=clasificar_diagnostico_reto2,
            retro={
                "lectura_guardas": "Revisa los vasos de 7,9 y 8,1 cm: compara cada altura con las dos guardas, una por una.",
                "limite_rechazado": "Ese es el síntoma que vio el técnico, pero evalúa las dos guardas con 8,0 cm: ¿cuántas se cumplen?",
                "solo_primera_guarda": "Con 8,0 cm se cumple [altura ≥ 8], pero no te quedes ahí: comprueba también la otra guarda.",
                "limite_ninguna": "≥ y ≤ incluyen el valor límite. Comprueba de nuevo qué pasa con 8,0 cm.",
            },
            retro_otro="Compara cada altura con las dos guardas, incluidos los valores límite.",
            conclusion="Con 8,0 cm se cumplen las dos guardas a la vez, así que la máquina no sabe qué salida tomar.",
            siguiente="Ahora corrige las guardas en el editor del panel técnico.",
        ),
    )
