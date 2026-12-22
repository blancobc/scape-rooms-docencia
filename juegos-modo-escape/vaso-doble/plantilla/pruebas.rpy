# Recorridos automáticos de Vaso Doble: los dos del piloto, con los nombres de la plantilla.
# «default» juega la partida completa, con errores previstos, y acaba en la prórroga.
# «abandono» empieza otra partida y la abandona desde el menú de pausa.
# «a_tiempo» no está en el piloto: acaba antes de las 08:00 y prueba lo que es nuevo aquí.

init python:
    def filas_csv(**filtro):
        return [f for f in registro_actual.filas if all(str(f[k]) == str(v) for k, v in filtro.items())]

    def banco():
        """Resultado de cada caso que se ve en el editor."""
        return [bien for _caso, bien, _motivo in diagrama_estados.probar(JUEGO["retos"][reto]["pasos"][1], respuesta_corregida)]

    def editor_cabe():
        return renpy.get_widget("reto_diagrama_estados", "marco_editor").window_size[1] + 116 <= 716

    def cabe_todo():
        """El papel y el paso caben sin desplazarse y sin salirse de la pantalla."""
        return renpy.get_widget("reto_diagrama_estados", "panel_paso").yadjustment.range == 0

    # Flechas

    def se_pisan(a, b):
        return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]

    def flechas_mal():
        """Con todo abierto: nombres que se salen de la pantalla o tapan otra marca u otro nombre."""
        mal = []
        for s, sala in JUEGO["salas"].items():
            zonas = [partida.zona(s, z) for z in sala["zonas"]]
            marcas_sala = {z["id"]: (z["x"] + z["ancho"] // 2 - 26, z["y"] + z["alto"] // 2 - 26, 52, 52) for z in zonas}
            nombres = {}
            for z in zonas:
                destino = z.get("va_a") or JUEGO["cerraduras"].get(z.get("cerradura"), {}).get("lleva_a")
                if destino:
                    nombres[z["id"]] = sitio_destino(z, destino)
            for z, sitio in nombres.items():
                if sitio[0] < 0 or sitio[1] < 64 or sitio[0] + sitio[2] > 1280 or sitio[1] + sitio[3] > 640:
                    mal.append((s, z, "se sale"))
                mal += [(s, z, "tapa", o) for o, m in marcas_sala.items() if se_pisan(sitio, m)]
                mal += [(s, z, "nombre", o) for o, n in nombres.items() if o != z and se_pisan(sitio, n)]
        return mal

    def flechas():
        """{zona: late} de las flechas de esta sala."""
        return {z["id"]: partida.novedad(z) for z in partida.zonas() if partida.destino(z)}

    def explorar_todo():
        """Lo deja todo hecho y mirado, menos el último reto, para que la partida no acabe."""
        for objeto in JUEGO["objetos"]:
            partida.obtener(objeto)
        for reto in list(JUEGO["retos"])[:-1]:
            while reto not in partida.retos:
                partida.superar_paso(reto)
        partida.cerraduras.update(JUEGO["cerraduras"])
        for s in JUEGO["salas"]:
            for zona in partida.zonas(s):
                partida.visitar(zona)

testcase default:
    $ guarda.sin_espera = True
    pause 0.3
    screenshot "00-menu.png"
    click "Empezar"
    pause 0.3
    screenshot "00b-encuesta.png"
    # El 3 viene marcado, como en el original: «Siguiente» se puede pulsar sin tocar nada.
    click "Siguiente"
    assert eval ([(f["decision"], f["opcion"]) for f in filas_csv(evento="encuesta")] == [("pre." + i, "3") for i in ("interpretacion", "acciones", "guardas", "after", "at", "when")])
    advance until screen "sala"
    pause 0.6
    screenshot "01-cafeteria.png"
    click id "ver_zonas"
    pause 0.3
    screenshot "01b-ver-zonas.png"
    keysym "z"
    assert eval (not mostrar_zonas and len(filas_csv(evento="ver_zonas")) == 2)
    click id "zona_papelera"
    advance until screen "sala"
    click id "zona_mostrador"
    advance until screen "sala"
    click id "zona_bandeja"
    advance until screen "sala"
    click id "zona_mesas"
    advance until screen "sala"
    assert eval (set(partida.inventario) == {"llave", "ticket", "vasos", "nota"})
    move id "zona_papelera" pos (0.5, 0.5)
    pause 0.6
    screenshot "02-inventario.png"

    # Pistas: niveles 1 y 2 del reto 1, −3 minutos en total. El reto 5 todavía no sale.
    click "Llamar a la encargada"
    click "Pedir pista 1"
    click "Pedir pista 2"
    pause 0.4
    screenshot "03-pistas.png"
    assert eval (partida.retos_con_pista() == ["r1", "r2", "r3", "r4"])
    click "Cerrar"
    assert eval (partida.pistas["r1"] == 2 and reloj.penalizacion == 180)

    # Reto 1 · paso 1: «Volver», 2 € (error «una_pasada») y 4 €.
    click id "inventario_ticket"
    pause 0.3
    screenshot "04-examinar.png"
    click "Estudiar"
    click "Volver"
    assert screen "sala" timeout 2.0
    click id "inventario_ticket"
    click "Estudiar"
    type "2"
    click "Comprobar"
    pause 0.4
    screenshot "05-diagnostico-1.png"
    assert eval cabe_todo()
    keysym "K_BACKSPACE"
    type "4"
    pause 0.2
    screenshot "05b-diagnostico-1-respuesta-anterior.png"
    click "Comprobar"
    advance until screen "tarjeta"
    pause 0.3
    screenshot "05c-diagnostico-1-superado.png"
    click "Seguir"
    assert screen "sala" timeout 2.0
    assert eval (len(filas_csv(decision="r1.1", error_tipo="una_pasada", correcta=0)) == 1)
    assert eval (len(filas_csv(decision="r1.1", correcta=1, intento=2)) == 1)
    # La reparación se hace en el panel: aquí solo se recuerda.
    click id "inventario_ticket"
    click "Estudiar"
    pause until screen "say"
    pause 0.3
    screenshot "05d-sigue-en-el-panel.png"
    advance until screen "sala"

    # Reto 2 · paso 1, en tabla: primero 8,0 cm «Rechazado», después «Las dos».
    click id "inventario_vasos"
    click "Estudiar"
    click id "fila_0_1"
    click id "fila_1_1"
    click id "fila_2_0"
    click "Comprobar"
    pause 0.4
    screenshot "06-diagnostico-2.png"
    assert eval cabe_todo()
    click id "fila_1_2"
    click "Comprobar"
    advance until screen "tarjeta"
    click "Seguir"
    assert eval (len(filas_csv(decision="r2.1", error_tipo="limite_rechazado")) == 1)
    assert eval (partida.paso_actual("r2") == 1)

    # Reto 4 · paso 1, con hora: 08:00 (error) y 15:35.
    click id "inventario_nota"
    click "Estudiar"
    type "08:00"
    click "Comprobar"
    pause 0.4
    screenshot "07-diagnostico-4.png"
    assert eval cabe_todo()
    keysym "K_BACKSPACE" repeat 5
    type "15:35"
    click "Comprobar"
    advance until screen "tarjeta"
    click "Seguir"
    assert eval (len(filas_csv(decision="r4.1", error_tipo="after_como_hora")) == 1)

    # Reto 3 · paso 1, desde la pantalla de la máquina.
    click id "zona_maquina"
    pause 0.8
    screenshot "08-maquina.png"
    click id "zona_pantalla"
    advance until screen "reto_diagrama_estados"
    type "11"
    click "Comprobar"
    pause 0.3
    screenshot "08a-diagnostico-3.png"
    assert eval cabe_todo()
    keysym "K_BACKSPACE" repeat 2
    type "6"
    click "Comprobar"
    advance until screen "tarjeta"
    click "Seguir"
    assert eval (partida.pasos == {"r1": 1, "r2": 1, "r3": 1, "r4": 1} and not partida.retos)

    # Panel: «Cerrar» en la lista del editor y reparación de los retos 1 a 4.
    click id "zona_cerradura"
    advance until screen "sala"
    pause 0.8
    screenshot "08a-panel.png"
    click id "zona_editor"
    pause 0.3
    screenshot "08a-lista-editor.png"
    click "Cerrar"
    assert screen "sala" timeout 2.0
    assert eval (not renpy.get_screen("reto_diagrama_estados"))

    click id "zona_editor"
    click id "paso_r1"
    pause 0.3
    screenshot "08b-editor-inicial.png"
    click "Ver el material"
    pause 0.3
    screenshot "08c-material.png"
    click "Volver al editor"
    assert eval (not renpy.get_screen("material_diagrama"))
    click "Probar en el banco de pruebas"
    assert eval (banco() == [False, False, True])
    click id "transicion_t2"
    click id "pieza_t2_accion_0"
    pause 0.3
    screenshot "08d-editor-respuesta-anterior.png"
    assert eval editor_cabe()
    # Al cerrar y volver, el editor conserva las piezas.
    click "Cerrar el editor"
    click id "zona_editor"
    click id "paso_r1"
    assert eval (respuesta_paso["t2.accion"] == 0 and respuesta_corregida["t2.accion"] == 1)
    click "Probar en el banco de pruebas"
    pause 0.3
    screenshot "08e-editor-1-verde.png"
    assert eval ("r1" in partida.retos)
    click "Cerrar el editor"
    pause 0.3
    screenshot "08f-reto-1-superado.png"
    click "Seguir"
    assert eval (len(filas_csv(decision="r1.2", error_tipo="sin_cambios")) == 1)
    assert eval (filas_csv(decision="r1.2")[0]["opcion"] == "t1.accion=0,t2.accion=1,t3.accion=1,t4.accion=0")
    assert eval (len(filas_csv(evento="inicio_reto", reto="r1")) == 1 and len(filas_csv(evento="fin_reto", reto="r1")) == 1)
    assert eval (float(filas_csv(evento="fin_reto", reto="r1")[0]["tiempo_reto_s"]) > 0)

    click id "zona_editor"
    click id "paso_r2"
    click "Probar en el banco de pruebas"
    pause 0.4
    screenshot "09-editor-2-rojo.png"
    click id "transicion_tr"
    pause 0.3
    screenshot "09b-editor-2-piezas.png"
    assert eval editor_cabe()
    click id "pieza_tr_operador_2"
    click "Probar en el banco de pruebas"
    pause 0.4
    screenshot "10-editor-2-verde.png"
    assert eval ("r2" in partida.retos)
    click "Cerrar el editor"
    click "Seguir"

    click id "zona_editor"
    click id "paso_r3"
    click id "transicion_t3"
    click id "pieza_t3_origen_0"
    click "Probar en el banco de pruebas"
    pause 0.4
    screenshot "11-editor-3-origen.png"
    assert eval editor_cabe()
    assert eval (len(filas_csv(decision="r3.2", error_tipo="origen_desde_disponible")) == 1)
    click id "transicion_t3"
    click id "pieza_t3_origen_1"
    click id "pieza_t3_plazo_2"
    click "Probar en el banco de pruebas"
    assert eval ("r3" in partida.retos)
    click "Cerrar el editor"
    click "Seguir"

    # El código bueno no basta: falta el reto 4.
    click id "zona_candado"
    click id "subir_0"
    click id "subir_1" repeat 2
    click id "subir_2" repeat 5
    click id "bajar_3" repeat 2
    click "Probar el código"
    pause 0.3
    screenshot "11b-candado-pendiente.png"
    advance until screen "sala"
    assert eval ("candado" not in partida.cerraduras and len(filas_csv(evento="cerradura", decision="pendiente", correcta=1)) == 1)

    click id "zona_editor"
    click id "paso_r4"
    click id "transicion_t2"
    click id "pieza_t2_evento_1"
    click "Probar en el banco de pruebas"
    pause 0.4
    screenshot "12-editor-4-after.png"
    click id "transicion_t2"
    click id "pieza_t2_evento_3"
    click "Probar en el banco de pruebas"
    assert eval ("r4" in partida.retos)
    click "Cerrar el editor"
    click "Seguir"
    click id "zona_banco"
    pause 0.3
    screenshot "13-tablero-banco.png"
    click "Cerrar"
    # Una reparación superada se puede volver a ver.
    click id "zona_editor"
    click id "paso_r2"
    assert eval (respuesta_paso["tr.operador"] == 2 and not renpy.get_widget("reto_diagrama_estados", "transicion_tr"))
    click "Cerrar el editor"
    assert screen "sala" timeout 2.0

    # Candado: «Cerrar», un código erróneo (−30 s) y 1258. El interruptor ya funciona.
    click id "zona_candado"
    click "Cerrar"
    assert screen "sala" timeout 2.0
    click id "zona_candado"
    pause 0.3
    screenshot "13b-candado.png"
    click "Probar el código"
    assert eval (reloj.penalizacion == 210)
    click id "subir_0"
    click id "subir_1" repeat 2
    click id "subir_2" repeat 5
    click id "bajar_3" repeat 2
    click "Probar el código"
    advance until screen "sala"
    pause 0.8
    screenshot "13c-en-servicio.png"
    assert eval ("candado" in partida.cerraduras and partida.sala == "maquina" and partida.retos_con_pista() == ["r5"])

    # Reto 5 con el reloj agotado: prórroga.
    $ reloj.penalizar(1800)
    click id "zona_rejilla"
    advance until screen "reto_diagrama_estados"
    type "07:58:10"
    click "Comprobar"
    pause 0.6
    screenshot "14-diagnostico-5.png"
    assert eval cabe_todo()
    keysym "K_BACKSPACE" repeat 8
    type "07:58:40"
    click "Comprobar"
    advance until screen "tarjeta"
    click "Seguir"
    assert eval (len(filas_csv(decision="r5.1", error_tipo="guarda_como_cambio")) == 1)
    click id "zona_cerradura"
    advance until screen "sala"
    click id "zona_editor"
    click id "paso_r5"
    click id "transicion_t1"
    click id "pieza_t1_evento_1"
    click "Probar en el banco de pruebas"
    pause 0.4
    screenshot "15-editor-5-verde.png"
    click "Cerrar el editor"
    click "Seguir"

    # Aviso preventivo (ODS 12) y final en la prórroga.
    advance until screen "elegir_decision"
    pause 0.3
    screenshot "15b-decision.png"
    click "Solo al llenarse"
    click "Cambiar la decisión"
    click id "decision_80"
    pause 0.3
    screenshot "16-ods.png"
    click "Mantener la decisión"
    advance until screen "tarjeta"
    pause 0.3
    screenshot "17-final.png"
    assert eval (len(filas_csv(evento="final", opcion="prorroga")) == 1)
    assert eval ([f["opcion"] for f in filas_csv(decision="ods.aviso_preventivo")] == ["100", "80"] and umbral_aviso == 80)
    click "Responder encuesta final"
    click "Siguiente"
    click "Siguiente"
    click id "escape_0_5"
    click id "escape_1_2"
    pause 0.3
    screenshot "17b-encuesta-final.png"
    click "Continuar"
    # Resumen por concepto, después de la encuesta. En adquisición no lleva soluciones.
    assert screen "resumen_final" timeout 2.0
    pause 0.3
    screenshot "17c-resumen.png"
    assert eval ([(c["estado"], c["detalle"]) for c in resumen_partida.resumen(partida)][-1] == ("superado", "Superado · 1 fallo"))
    click id "cerrar_resumen"
    pause 0.5
    screenshot "18-exportar.png"
    assert eval (len(filas_csv(evento="encuesta", decision="post.escape_interes", opcion=5)) == 1)
    assert eval (len(filas_csv(evento="encuesta", decision="post.escape_presion", opcion=2)) == 1)
    assert eval ([f["opcion"] for f in filas_csv(evento="fin_reto")] == ["superado"] * 5)
    assert eval (registro_actual.estado == "completada" and not registro_actual.error)
    assert eval (len(filas_csv(evento="reloj_agotado")) == 1)
    assert eval ({f["tipo_respuesta"] for f in filas_csv(evento="respuesta")} == {"escribir", "tabla", "diagrama-estados", "eleccion"})

testcase abandono:
    $ guarda.sin_espera = True
    if not screen "main_menu":
        run MainMenu(confirm=False)
    click "Empezar"
    click "Siguiente"
    advance until screen "sala"
    keysym "game_menu"
    click "Abandonar la partida"
    pause 0.3
    screenshot "20-abandono.png"
    click "Sí, abandonar"
    advance until screen "tarjeta"
    pause 0.3
    screenshot "21-final-abandono.png"
    click "Responder encuesta final"
    click "Siguiente"
    click "Siguiente"
    click "Continuar"
    pause 0.5
    assert eval (registro_actual.estado == "abandonada")
    assert eval (len(filas_csv(evento="final", opcion="abandono")) == 1)

testcase a_tiempo:
    $ guarda.sin_espera = True
    if not screen "main_menu":
        run MainMenu(confirm=False)
    click "Empezar"
    click "Siguiente"
    advance until screen "sala"
    # El editor, sin nada diagnosticado.
    click id "zona_maquina"
    click id "zona_cerradura"
    advance until screen "sala"
    click id "zona_editor"
    pause until screen "say"
    advance until screen "sala"
    assert eval (partida.sala == "panel" and not renpy.get_screen("lista_pasos"))
    # Se adelanta hasta el reto 5: lo anterior lo prueba «default».
    python:
        for _reto in ("r1", "r2", "r3", "r4"):
            partida.superar_paso(_reto)
            partida.superar_paso(_reto)
    click id "zona_candado"
    click id "subir_0"
    click id "subir_1" repeat 2
    click id "subir_2" repeat 5
    click id "bajar_3" repeat 2
    click "Probar el código"
    advance until screen "sala"
    # Lo que cambia con la máquina en servicio.
    click id "zona_pantalla"
    advance until screen "sala"
    click id "zona_compuerta"
    advance until screen "sala"
    click id "salida"
    click id "zona_mostrador"
    advance until screen "sala"
    assert eval ("nota" in partida.inventario)
    click id "zona_mostrador"
    advance until screen "sala"
    click id "zona_maquina"
    click id "zona_rejilla"
    advance until screen "reto_diagrama_estados"
    type "7:58:40"
    click "Comprobar"
    click "Seguir"
    click id "zona_cerradura"
    click id "zona_editor"
    click id "paso_r5"
    click id "transicion_t1"
    click id "pieza_t1_evento_3"
    click "Probar en el banco de pruebas"
    pause 0.3
    screenshot "30-editor-5-inversa.png"
    assert eval (len(filas_csv(decision="r5.2", error_tipo="condicion_inversa")) == 1)
    click id "transicion_t1"
    click id "pieza_t1_evento_1"
    click "Probar en el banco de pruebas"
    click "Cerrar el editor"
    click "Seguir"
    advance until screen "elegir_decision"
    click id "decision_50"
    click "Mantener la decisión"
    advance until screen "tarjeta"
    pause 0.3
    screenshot "31-final-a-tiempo.png"
    assert eval (len(filas_csv(evento="final", opcion="a_tiempo")) == 1)

testcase flechas:
    $ guarda.sin_espera = True
    if not screen "main_menu":
        run MainMenu(confirm=False)
    click "Empezar"
    click "Siguiente"
    advance until screen "sala"
    pause 0.8
    assert eval (flechas_mal() == [])
    screenshot "flechas-cafeteria-antes.png"
    assert eval (flechas() == {"maquina": True})
    click id "zona_maquina"
    pause 0.8
    screenshot "flechas-maquina-cerrada.png"
    # La cerradura del panel no tiene flecha hasta que se abre.
    assert eval (flechas() == {})
    click id "zona_cerradura"
    pause until screen "say"
    advance until eval (partida.sala == "panel")
    pause 0.8
    click id "salida"
    pause 0.8
    screenshot "flechas-maquina-antes.png"
    assert eval (flechas() == {"cerradura": False})
    # El nombre es más ancho que la zona: lo que sobresale también se pulsa.
    click id "destino_cerradura"
    pause 0.8
    assert eval (partida.sala == "panel")
    $ explorar_todo()
    click id "salida"
    pause 0.8
    screenshot "flechas-maquina-despues.png"
    click id "salida"
    pause 0.8
    screenshot "flechas-cafeteria-despues.png"
    assert eval (flechas() == {"maquina": False})
