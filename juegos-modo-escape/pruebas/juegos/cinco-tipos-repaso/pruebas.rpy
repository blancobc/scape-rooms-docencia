# Lo que en la muestra no sale: código e imágenes al enseñar la respuesta correcta y en el resumen.
# Las pantallas se abren directamente, con fallos inventados en todos los pasos.

init python:
    def respuesta_mala(paso):
        """Una respuesta completa cualquiera, para que el resumen tenga algo que enseñar."""
        if paso["tipo"] == "completar":
            return {h["id"]: h["piezas"][-1] for h in paso["huecos"]}
        if paso["tipo"] == "ordenar":
            return {n: e["id"] for n, e in enumerate(paso["elementos"], 1)}
        if paso["tipo"] == "senalar":
            return {paso["marca"]: paso["pulsables"][0]["id"]}
        return {c["id"]: "x" for c in paso["campos"]}

    def fallar_todo():
        for reto, datos in JUEGO["retos"].items():
            for n, paso in enumerate(datos["pasos"]):
                for opcion in ("a", "b"):
                    partida.anotar_fallo(reto, n, respuesta_mala(paso), opcion, "otro")
                partida.dejar_paso(reto)

testcase default:
    $ guarda.sin_espera = True
    click "Empezar"
    click id "item_0_3"
    click "Siguiente"
    advance until screen "sala"
    run Show("respuesta_correcta", reto="recuento", indice=0, siguiente="")
    assert screen "respuesta_correcta" timeout 2.0
    pause 0.3
    screenshot "01-correcta-codigo.png"
    run Hide("respuesta_correcta")
    run Show("respuesta_correcta", reto="funcion", indice=0, siguiente="")
    assert screen "respuesta_correcta" timeout 2.0
    pause 0.3
    screenshot "02-correcta-funcion.png"
    assert eval (0 < renpy.get_widget("respuesta_correcta", "marco_respuesta").window_size[1] <= 700)
    run Hide("respuesta_correcta")
    $ fallar_todo()
    $ conceptos_prueba = resumen_partida.resumen(partida)
    run Show("resumen_final", conceptos=conceptos_prueba)
    assert screen "resumen_final" timeout 2.0
    pause 0.3
    screenshot "03-resumen.png"
    python:
        _panel = renpy.get_widget("resumen_final", "detalle_concepto").yadjustment
        _panel.change(_panel.range * 0.2)
    pause 0.3
    screenshot "04-resumen.png"
    python:
        _panel = renpy.get_widget("resumen_final", "detalle_concepto").yadjustment
        _panel.change(_panel.range * 0.4)
    pause 0.3
    screenshot "05-resumen.png"
    python:
        _panel = renpy.get_widget("resumen_final", "detalle_concepto").yadjustment
        _panel.change(_panel.range * 1)
    pause 0.3
    screenshot "06-resumen-imagen.png"
    # Se ha dibujado cada paso de cada reto.
    assert eval (sum(len(r["pasos"]) for c in conceptos_prueba for r in c["retos"]) == sum(len(r["pasos"]) for r in JUEGO["retos"].values()))
    assert eval (_panel.range > 500)
