## pruebas_auto.rpy — partidas automáticas de «DataLupa: la estafa de las entradas»
## Ejecutar desde la carpeta del SDK:
##   lib\py3-windows-x86_64\python.exe renpy.py <ruta_proyecto> test partidas
## click "texto": sin mayúsculas, gana la coincidencia más corta.
## Encuestas en tabla: "<clave> <valor>" y después "Continuar" (5 ítems por pantalla).

init python:
    def _filas(evento=None, prefijo_decision=None):
        filas = registro_partida.actual.filas
        return [f for f in filas
                if (evento is None or f["evento"] == evento)
                and (prefijo_decision is None or str(f["decision"]).startswith(prefijo_decision))]

    def _respuestas():
        return [(f["decision"], f["opcion"], f["correcta"], f["intento"]) for f in _filas("respuesta")]

testsuite partidas:

    teardown:
        exit

    ## Camino 1: pistas en orden 1-2-3, todo acertado a la primera, volcado completo
    testcase todo_bien_volcado:
        run Start()
        click "Empezar" until not screen "encuesta_intro"
        click "c01 3"
        click "c02 2"
        click "c03 2"
        click "c04 4"
        click "c05 3"
        click "Continuar"
        click "c06 1"
        click "c07 2"
        click "c08 1"
        click "Continuar"
        ## Escena 2 (c01)
        advance until screen "choice" or screen "choice_codigo"
        click "Solo la de Iván"
        advance until screen "choice" or screen "choice_codigo"
        click "genera automáticamente"
        ## Escena 3 (c05)
        advance until screen "choice" or screen "choice_codigo"
        click "Colección movimientos aparte"
        advance until screen "choice" or screen "choice_codigo"
        click "Embebidos como array"
        ## Hub -> pista 1 (c02, c06)
        advance until screen "choice"
        click "Pista 1"
        advance until screen "choice" or screen "choice_codigo"
        click "fecha: 1, _id: 0})"
        advance until screen "choice" or screen "choice_codigo"
        click "Solo se marca"
        advance until screen "choice" or screen "choice_codigo"
        click "índice sobre destino"
        advance until screen "choice" or screen "choice_codigo"
        click "Elena:"
        ## Hub -> pista 2 (c03, c04)
        advance until screen "choice"
        click "Pista 2"
        advance until screen "choice" or screen "choice_codigo"
        click "un movimiento distinto"
        advance until screen "choice" or screen "choice_codigo"
        click "movimientos.concepto"
        advance until screen "choice" or screen "choice_codigo"
        click "descendente"
        advance until screen "choice" or screen "choice_codigo"
        click "$lookup"
        ## Hub -> pista 3 (ODS, c07)
        advance until screen "choice"
        click "Pista 3"
        advance until screen "choice"
        click "volcado completo"
        advance until screen "choice" or screen "choice_codigo"
        click "GeoJSON exige"
        advance until screen "choice" or screen "choice_codigo"
        click "$geoWithin con el polígono"
        advance until screen "choice" or screen "choice_codigo"
        click "primera etapa y un distanceField"
        ## Puerta -> festival (c08)
        advance until screen "choice" or screen "choice_codigo"
        click "eligen un nuevo primario"
        advance until screen "choice" or screen "choice_codigo"
        click "hash sobre"
        advance until screen "resultados_screen"
        assert eval (len(_respuestas()) == 18)
        assert eval (all(r[2] == 1 and r[3] == 1 for r in _respuestas() if r[0] != "ods_volcado"))
        assert eval (("ods_volcado", "volcado", "", 1) in _respuestas() or [f["opcion"] for f in _filas("respuesta", "ods")] == ["volcado"])
        assert eval (store.ods == "volcado")
        assert eval (all(ok == tot for (_n, ok, tot) in filas_resultados()))
        assert eval (len(filas_resultados()) == 8)
        click "Continuar"
        click "Empezar" until not screen "encuesta_intro"
        click "c01 5"
        click "c02 4"
        click "c03 4"
        click "c04 4"
        click "c05 5"
        click "Continuar"
        click "c06 4"
        click "c07 4"
        click "c08 3"
        click "Continuar"
        click "comprension 4"
        click "explicaciones 5"
        click "historia 5"
        click "motivacion 4"
        click "adecuacion 5"
        click "Continuar"
        click "3 · Adecuada"
        type "El sharding; todavia me cuesta"
        click "Continuar"
        click "Continuar"
        assert screen "exportar_registro" timeout 10.0
        assert eval (registro_partida.actual.estado == "completada")
        assert eval ([f["opcion"] for f in _filas("encuesta", "pre.")] == ["3", "2", "2", "4", "3", "1", "2", "1"])
        assert eval ([f["decision"] for f in _filas("encuesta", "pre.")] == ["pre.c01", "pre.c02", "pre.c03", "pre.c04", "pre.c05", "pre.c06", "pre.c07", "pre.c08"])
        assert eval (len(_filas("encuesta", "post.")) == 16)
        assert eval ([f["opcion"] for f in _filas("encuesta", "post.dudas")] == ["El sharding; todavia me cuesta"])
        assert eval (registro_partida.actual.error == "")
        run Function(guardar_csv_en_carpeta, os.path.join(config.savedir, "prueba_copia"))
        assert eval (copia_csv["error"] == "" and os.path.isfile(copia_csv["ruta"]))
        click "Terminar"
        advance until screen "main_menu"

    ## Camino 2: pistas en orden 3-2-1, orden judicial, fallos y reintentos
    testcase fallos_orden_judicial:
        run Start()
        click "Empezar" until not screen "encuesta_intro"
        click "c01 1"
        click "c02 1"
        click "c03 1"
        click "c04 1"
        click "c05 1"
        click "Continuar"
        click "c06 1"
        click "c07 1"
        click "c08 1"
        click "Continuar"
        ## c01_p1: falla una vez y acierta
        advance until screen "choice" or screen "choice_codigo"
        click "La de Iván y la de Sonia"
        advance until screen "choice" or screen "choice_codigo"
        click "Solo la de Iván"
        advance until screen "choice" or screen "choice_codigo"
        click "genera automáticamente"
        ## c05_p1: falla dos veces (se explica y se continúa)
        advance until screen "choice" or screen "choice_codigo"
        click "Array movimientos embebido"
        advance until screen "choice" or screen "choice_codigo"
        click "Array con los _id"
        advance until screen "choice" or screen "choice_codigo"
        click "Embebidos como array"
        ## Hub -> pista 3 (ODS con orden judicial, c07)
        advance until screen "choice"
        click "Pista 3"
        advance until screen "choice"
        click "orden judicial"
        advance until screen "choice" or screen "choice_codigo"
        click "Falta el índice 2dsphere"
        advance until screen "choice" or screen "choice_codigo"
        click "GeoJSON exige"
        advance until screen "choice" or screen "choice_codigo"
        click "$geoWithin con el polígono"
        advance until screen "choice" or screen "choice_codigo"
        click "primera etapa y un distanceField"
        ## Hub -> pista 2 (c03, c04)
        advance until screen "choice"
        click "Pista 2"
        advance until screen "choice" or screen "choice_codigo"
        click "un movimiento distinto"
        advance until screen "choice" or screen "choice_codigo"
        click "movimientos.concepto"
        advance until screen "choice" or screen "choice_codigo"
        click "descendente"
        advance until screen "choice" or screen "choice_codigo"
        click "$lookup"
        ## Hub -> pista 1 (c02, c06)
        advance until screen "choice"
        click "Pista 1"
        advance until screen "choice" or screen "choice_codigo"
        click "fecha: 1})"
        advance until screen "choice" or screen "choice_codigo"
        click "fecha: 1, _id: 0})"
        advance until screen "choice" or screen "choice_codigo"
        click "Solo se marca"
        advance until screen "choice" or screen "choice_codigo"
        click "índice sobre destino"
        advance until screen "choice" or screen "choice_codigo"
        click "Elena:"
        ## Festival (c08)
        advance until screen "choice" or screen "choice_codigo"
        click "eligen un nuevo primario"
        advance until screen "choice" or screen "choice_codigo"
        click "rangos sobre la fecha"
        advance until screen "choice" or screen "choice_codigo"
        click "hash sobre"
        advance until screen "resultados_screen"
        assert eval (store.ods == "orden")
        assert eval ([f["opcion"] for f in _filas("respuesta", "ods")] == ["orden"])
        assert eval ([(f["opcion"], f["intento"], f["correcta"]) for f in _filas("respuesta", "c01_p1")] == [("B", 1, 0), ("A", 2, 1)])
        assert eval ([(f["opcion"], f["intento"], f["correcta"]) for f in _filas("respuesta", "c05_p1")] == [("B", 1, 0), ("C", 2, 0)])
        assert eval ([f["opcion"] for f in _filas("respuesta", "c02_p1")] == ["B", "A"])
        assert eval ([f["opcion"] for f in _filas("respuesta", "c08_p2")] == ["B", "A"])
        assert eval ([f["reto"] for f in _filas("inicio_reto")][:5] == ["c01", "c05", "ods", "c07", "c03"])
        click "Continuar"
        click "Empezar" until not screen "encuesta_intro"
        click "c01 2"
        click "c02 2"
        click "c03 2"
        click "c04 2"
        click "c05 2"
        click "Continuar"
        click "c06 2"
        click "c07 2"
        click "c08 2"
        click "Continuar"
        click "comprension 3"
        click "explicaciones 3"
        click "historia 3"
        click "motivacion 3"
        click "adecuacion 3"
        click "Continuar"
        click "4 · Alta"
        click "Continuar"
        click "Continuar"
        assert screen "exportar_registro" timeout 10.0
        assert eval (registro_partida.actual.estado == "completada")
        assert eval (registro_partida.actual.error == "")
        run Function(guardar_csv_en_carpeta, os.path.join(config.savedir, "prueba_copia"))
        click "Terminar"
        advance until screen "main_menu"
