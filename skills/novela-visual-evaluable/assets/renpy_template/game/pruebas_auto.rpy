## pruebas_auto.rpy — partidas automáticas (no afectan al juego normal)
## Ejecutar desde la carpeta del SDK:
##   lib\py3-windows-x86_64\python.exe renpy.py <ruta_proyecto> test partidas
## ADAPTA los textos de los clic a cada juego (búsqueda sin mayúsculas; gana la coincidencia más corta).
## Encuestas en tabla (ENCUESTA_MATRIZ = True): cada casilla se pulsa con "<clave> <valor>",
## p. ej. click "c01 3", y después click "Continuar". Con ENCUESTA_MATRIZ = False se usa
## el texto completo del botón, p. ej. click "3 · Moderada".
## Esta versión prueba la historia de DEMO de la plantilla.

init python:
    def _filas(evento=None, prefijo_decision=None):
        filas = registro_partida.actual.filas
        return [f for f in filas
                if (evento is None or f["evento"] == evento)
                and (prefijo_decision is None or str(f["decision"]).startswith(prefijo_decision))]

testsuite partidas:

    teardown:
        exit

    ## Todo acertado, encuestas respondidas, decisión ODS registrada
    testcase demo_todo_bien:
        run Start()
        click "Empezar" until not screen "encuesta_intro"
        click "c01 3"
        click "c02 2"
        click "Continuar"
        advance until screen "choice"
        click "Con Marta"
        advance until screen "choice"
        click "La correcta"
        advance until screen "choice"
        click "Con Dani"
        advance until screen "input"
        type "40"
        keysym "K_RETURN"
        advance until screen "choice"
        click "bombillas LED"
        advance until screen "resultados_screen"
        click "Continuar"
        click "Empezar" until not screen "encuesta_intro"
        click "c01 5"
        click "c02 4"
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
        assert eval ([f["opcion"] for f in _filas("encuesta", "pre.")] == ["3", "2"])
        assert eval (len(_filas("encuesta", "post.")) == 10)
        assert eval ([f["opcion"] for f in _filas("encuesta", "post.dudas")] == ["Nada; todo claro"])
        assert eval ([f["opcion"] for f in _filas("encuesta", "post.mejoras")] == [""])
        assert eval ([(f["decision"], f["opcion"], f["correcta"], f["acierto_primera"]) for f in _filas("respuesta")] == [("c01_p1", "A", 1, 1), ("c02_p1", "texto", 1, 1), ("ods_ahorro", "led", "", "")])
        assert eval ([f["evento"] for f in registro_partida.actual.filas].index("fin_juego") < [f["evento"] for f in registro_partida.actual.filas].index("inicio_encuesta", 5))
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

    ## Fallos y reintentos: el CSV guarda cada intento con su letra original
    testcase demo_con_fallos:
        run Start()
        click "Empezar" until not screen "encuesta_intro"
        click "c01 1"
        click "c02 1"
        click "Continuar"
        advance until screen "choice"
        click "Con Marta"
        advance until screen "choice"
        click "Un error frecuente"
        advance until screen "choice"
        click "Otro error frecuente"
        advance until screen "choice"
        click "La correcta"
        advance until screen "choice"
        click "Con Dani"
        advance until screen "input"
        type "41"
        keysym "K_RETURN"
        advance until screen "input"
        type "40"
        keysym "K_RETURN"
        advance until screen "choice"
        click "Repartirlo"
        advance until screen "resultados_screen"
        assert eval ([(f["decision"], f["opcion"], f["intento"], f["errores_acumulados"]) for f in _filas("respuesta")][:3] == [("c01_p1", "B", 1, 1), ("c01_p1", "C", 2, 2), ("c01_p1", "A", 3, 2)])
        assert eval ([f["acierto_primera"] for f in _filas("respuesta") if f["decision"] == "c02_p1"] == [0, 0])
        assert eval (filas_resultados() == [("Concepto de ejemplo 1", 0, 1), ("Concepto de ejemplo 2", 0, 1)])
