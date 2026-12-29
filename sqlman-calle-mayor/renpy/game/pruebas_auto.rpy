## pruebas_auto.rpy — partidas automáticas (no afectan al juego normal)
## Ejecutar desde la carpeta del SDK:
##   lib\py3-windows-x86_64\python.exe renpy.py <ruta_proyecto> test partidas
## ADAPTA los textos de los clic a cada juego (búsqueda sin mayúsculas; gana la coincidencia más corta).
## Encuestas en tabla (ENCUESTA_MATRIZ = True): cada casilla se pulsa con "<clave> <valor>",
## p. ej. click "c01 3", y después click "Continuar". Con ENCUESTA_MATRIZ = False se usa
## el texto completo del botón, p. ej. click "3 · Moderada".
## Adaptadas a «SQLman y el robo de la calle Mayor»: dos caminos (todo bien con la ficha completa; fallos, otro orden y vista limitada).

init python:
    def _filas(evento=None, prefijo_decision=None):
        filas = registro_partida.actual.filas
        return [f for f in filas
                if (evento is None or f["evento"] == evento)
                and (prefijo_decision is None or str(f["decision"]).startswith(prefijo_decision))]

testsuite partidas:

    teardown:
        exit

    ## Todo acertado a la primera, casos en orden, decisión ODS: ficha completa
    testcase todo_bien:
        run Start()
        click "Empezar" until not screen "encuesta_intro"
        click "c01 3"
        click "c02 3"
        click "c03 3"
        click "c04 3"
        click "c05 3"
        click "c06 3"
        click "c07 3"
        click "c08 3"
        click "Continuar"
        advance until screen "choice"
        click "Caso 1"
        advance until screen "choice"
        click "Garantizar la integridad"
        advance until screen "choice"
        click "La independencia física"
        advance until screen "choice"
        click "Caso 2"
        advance until screen "choice"
        click "Que se repita la misma pareja"
        advance until screen "choice"
        click "Puede ser nula"
        advance until screen "choice"
        click "Caso 3"
        advance until screen "choice"
        click "UNIQUE"
        advance until screen "choice"
        click "Con un disparador"
        advance until screen "choice"
        click "Caso 4"
        advance until screen "choice"
        click "VARBINARY"
        advance until screen "choice"
        click "Crear un índice sobre la matrícula"
        advance until screen "choice"
        click "Caso 5"
        advance until screen "choice"
        click "IS NULL"
        advance until screen "choice"
        click "LIKE '[M-P]%'"
        advance until screen "choice"
        click "Caso 6"
        advance until screen "choice"
        click "LEFT JOIN"
        advance until screen "choice"
        click "GROUP BY banda HAVING"
        advance until screen "choice"
        click "Caso 7"
        advance until screen "choice"
        click "Permiso de lectura (SELECT) sobre la vista"
        advance until screen "choice"
        click "ALTER TABLE"
        advance until screen "choice"
        click "Caso 8"
        advance until screen "choice"
        click "Agruparlos en una transacción"
        advance until screen "choice"
        click "Un disparador sobre la tabla"
        advance until screen "choice"
        click "Todos los sospechosos"
        advance until screen "encuesta_intro"
        click "Empezar" until not screen "encuesta_intro"
        click "c01 5"
        click "c02 5"
        click "c03 5"
        click "c04 5"
        click "c05 5"
        click "c06 5"
        click "c07 5"
        click "c08 5"
        click "Continuar"
        click "comprension 4"
        click "explicaciones 4"
        click "historia 5"
        click "motivacion 3"
        click "adecuacion 4"
        click "Continuar"
        click "3 · Adecuada"
        type "Nada; todo claro"
        click "Continuar"
        click "Continuar"
        assert screen "exportar_registro" timeout 10.0
        assert eval (registro_partida.actual.estado == "completada")
        assert eval ([f["opcion"] for f in _filas("encuesta", "pre.")] == ["3"] * 8)
        assert eval (len(_filas("encuesta", "post.")) == 16)
        assert eval ([f["opcion"] for f in _filas("encuesta", "post.dudas")] == ["Nada; todo claro"])
        assert eval ([f["opcion"] for f in _filas("encuesta", "post.mejoras")] == [""])
        assert eval ([(f["decision"], f["opcion"], f["correcta"], f["acierto_primera"]) for f in _filas("respuesta")] == [("c01_p1", "A", 1, 1), ("c01_p2", "A", 1, 1), ("c02_p1", "A", 1, 1), ("c02_p2", "A", 1, 1), ("c03_p1", "A", 1, 1), ("c03_p2", "A", 1, 1), ("c04_p1", "A", 1, 1), ("c04_p2", "A", 1, 1), ("c05_p1", "A", 1, 1), ("c05_p2", "A", 1, 1), ("c06_p1", "A", 1, 1), ("c06_p2", "A", 1, 1), ("c07_p1", "A", 1, 1), ("c07_p2", "A", 1, 1), ("c08_p1", "A", 1, 1), ("c08_p2", "A", 1, 1), ("ods_publicacion", "todos", "", "")])
        assert eval (filas_resultados() == [(CONCEPTOS[c], 2, 2) for c in CONCEPTOS])
        assert eval ([f["evento"] for f in registro_partida.actual.filas].index("fin_juego") < [f["evento"] for f in registro_partida.actual.filas].index("inicio_encuesta", 9))
        assert eval (registro_partida.actual.error == "")
        ## Sin copia guardada, «Terminar» avisa antes de salir
        click "Terminar"
        assert screen "confirm" timeout 5.0
        click "No"
        ## Copia en una carpeta elegida (aquí, una de prueba dentro de la carpeta de guardado)
        run Function(guardar_csv_en_carpeta, os.path.join(config.savedir, "prueba_copia"))
        assert eval (copia_csv["error"] == "" and os.path.isfile(copia_csv["ruta"]))
        assert eval (open(copia_csv["ruta"], encoding="utf-8-sig", newline="").read() == registro_partida.actual.contenido())
        click "Terminar"
        advance until screen "main_menu"

    ## Fallos y reintentos, otro orden del tablón, decisión ODS: vista limitada
    testcase con_fallos:
        run Start()
        click "Empezar" until not screen "encuesta_intro"
        click "c01 1"
        click "c02 1"
        click "c03 1"
        click "c04 1"
        click "c05 1"
        click "c06 1"
        click "c07 1"
        click "c08 1"
        click "Continuar"
        advance until screen "choice"
        click "Caso 1"
        advance until screen "choice"
        click "Visualizar la información"
        advance until screen "choice"
        click "técnicas de compresión"
        advance until screen "choice"
        click "La independencia física"
        advance until screen "choice"
        click "Caso 2"
        advance until screen "choice"
        click "Que se repita la misma pareja"
        advance until screen "choice"
        click "Puede ser nula"
        advance until screen "choice"
        click "Caso 5"
        advance until screen "choice"
        click "= NULL"
        advance until screen "choice"
        click "IS NULL"
        advance until screen "choice"
        click "LIKE '[M-P]%'"
        advance until screen "choice"
        click "Caso 6"
        advance until screen "choice"
        click "LEFT JOIN"
        advance until screen "choice"
        click "GROUP BY banda HAVING"
        advance until screen "choice"
        click "Caso 4"
        advance until screen "choice"
        click "VARBINARY"
        advance until screen "choice"
        click "Crear un índice sobre la matrícula"
        advance until screen "choice"
        click "Caso 3"
        advance until screen "choice"
        click "UNIQUE"
        advance until screen "choice"
        click "Con una clave ajena"
        advance until screen "choice"
        click "Con un disparador"
        advance until screen "choice"
        click "Caso 8"
        advance until screen "choice"
        click "Agruparlos en una transacción"
        advance until screen "choice"
        click "Un disparador sobre la tabla"
        advance until screen "choice"
        click "Caso 7"
        advance until screen "choice"
        click "sobre la tabla y confiar"
        advance until screen "choice"
        click "Copiar cada noche"
        advance until screen "choice"
        click "ALTER TABLE"
        advance until screen "choice"
        click "Solo los adultos"
        advance until screen "encuesta_intro"
        click "Empezar" until not screen "encuesta_intro"
        click "c01 2"
        click "c02 2"
        click "c03 2"
        click "c04 2"
        click "c05 2"
        click "c06 2"
        click "c07 2"
        click "c08 2"
        click "Continuar"
        click "comprension 4"
        click "explicaciones 4"
        click "historia 5"
        click "motivacion 3"
        click "adecuacion 4"
        click "Continuar"
        click "3 · Adecuada"
        click "Continuar"
        click "Continuar"
        assert screen "exportar_registro" timeout 10.0
        assert eval (registro_partida.actual.estado == "completada")
        assert eval ([(f["decision"], f["opcion"], f["intento"], f["errores_acumulados"]) for f in _filas("respuesta") if f["decision"] in ("c01_p1", "c05_p1")] == [("c01_p1", "B", 1, 1), ("c01_p1", "C", 2, 2), ("c05_p1", "B", 1, 1), ("c05_p1", "A", 2, 1)])
        assert eval ([f["acierto_primera"] for f in _filas("respuesta") if f["decision"] in ("c01_p1", "c03_p2", "c05_p1", "c07_p1")] == [0, 0, 0, 0, 0, 0, 0, 0])
        assert eval ([f["acierto_primera"] for f in _filas("respuesta") if f["decision"] == "c01_p2"] == [1])
        assert eval ([(f["decision"], f["opcion"], f["correcta"]) for f in _filas("respuesta") if f["decision"].startswith("ods")] == [("ods_publicacion", "adultos", "")])
        assert eval ([f["opcion"] for f in _filas("encuesta", "pre.")] == ["1"] * 8)
        assert eval ([f["opcion"] for f in _filas("encuesta", "post.") if f["decision"].startswith("post.c0")] == ["2"] * 8)
        assert eval (filas_resultados() == [(CONCEPTOS["c01"], 1, 2), (CONCEPTOS["c02"], 2, 2), (CONCEPTOS["c03"], 1, 2), (CONCEPTOS["c04"], 2, 2), (CONCEPTOS["c05"], 1, 2), (CONCEPTOS["c06"], 2, 2), (CONCEPTOS["c07"], 1, 2), (CONCEPTOS["c08"], 2, 2)])
        assert eval (registro_partida.actual.error == "")
