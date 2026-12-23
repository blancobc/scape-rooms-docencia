# Partidas automáticas. Se copian al proyecto con --pruebas.
# Funciones comunes tomadas del juego de muestra de la skill.

init python:
    def filas_csv(**filtro):
        return [f for f in registro_actual.filas if all(str(f[k]) == str(v) for k, v in filtro.items())]

    def intentos(decision):
        """[(correcta, error)] de un paso, en el orden en que se han registrado."""
        return [(str(f["correcta"]), f["error_tipo"]) for f in filas_csv(evento="respuesta", decision=decision)]

    def aviso_anterior():
        """El aviso de error se ve como de la respuesta anterior."""
        return bool(aviso_paso) and renpy.get_widget("reto", "aviso_actual") is None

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

init python:
    def desborda():
        """Píxeles que hay que desplazarse para ver el paso entero."""
        return int(renpy.get_widget("reto", "panel_paso").yadjustment.range)

    def medir(nombre):
        with open(os.path.join(config.basedir, "tests", "desbordes.txt"), "a") as f:
            f.write("%s %d\n" % (nombre, desborda()))

testcase default:
    $ guarda.sin_espera = True
    pause 0.3
    screenshot "00-menu.png"
    click "Empezar"
    pause 0.3
    screenshot "01-encuesta-previa.png"
    click id "item_0_2"
    click id "item_1_2"
    click id "item_2_2"
    click id "item_3_2"
    click id "item_4_2"
    click "Siguiente"
    pause until screen "say"
    pause 0.6
    screenshot "02-presentacion-1.png"
    advance
    pause 0.8
    screenshot "02-presentacion-2.png"
    advance repeat 2
    pause 0.8
    screenshot "02-presentacion-3.png"
    advance until screen "sala"
    pause 0.8
    screenshot "03-aula.png"

    # Lo que todavía está cerrado.
    click id "zona_atril"
    pause 0.5
    screenshot "04-atril-cerrado.png"
    advance until screen "sala"
    click id "zona_puerta"
    pause 0.5
    screenshot "05-puerta-cerrada.png"
    advance until screen "sala"

    # Reto 1
    click id "zona_mesa"
    pause 0.8
    screenshot "06-mesa.png"
    click id "zona_papeles"
    advance until screen "reto"
    pause 0.4
    screenshot "10-r1p1.png"
    $ medir("10-r1p1")
    click id "pieza_4"
    click id "pieza_6"
    click id "pieza_2"
    click id "pieza_5"
    click id "pieza_0"
    click id "pieza_3"
    click "Comprobar"
    pause 0.4
    screenshot "11-r1p1-error.png"
    $ medir("11-r1p1-error")
    click id "hueco_p3"
    click id "pieza_0"
    click id "hueco_p4"
    click id "pieza_3"
    click id "hueco_p5"
    click id "pieza_7"
    click "Comprobar"
    pause 0.4
    screenshot "12-r1p1-bien.png"
    click "Seguir"
    assert eval (intentos("cambios.1") == [("0", "set_inserta"), ("1", "")])
    pause 0.4
    screenshot "13-r1p2.png"
    $ medir("13-r1p2")
    type "5342"
    click "Comprobar"
    pause 0.4
    screenshot "14-r1p2-error.png"
    $ medir("14-r1p2-error")
    keysym "K_BACKSPACE" repeat 4
    type "342"
    click "Comprobar"
    pause 0.4
    screenshot "15-r1-superado.png"
    click "Seguir"
    assert eval (intentos("cambios.2") == [("0", "borra_por_valor"), ("1", "")])
    click id "salida"
    pause 0.8

    # Reto 2, con una pista
    click id "zona_pizarra"
    advance until screen "reto"
    pause 0.4
    screenshot "20-r2p1.png"
    $ medir("20-r2p1")
    click id "fila_0_2"
    click id "fila_1_2"
    click id "fila_2_2"
    click id "fila_3_0"
    click id "fila_4_2"
    click "Comprobar"
    pause 0.4
    screenshot "21-r2p1-error.png"
    $ medir("21-r2p1-error")
    click id "fila_1_1"
    click "Comprobar"
    click "Seguir"
    assert eval (intentos("fila-y-cadena.1") == [("0", "cadena_directa"), ("1", "")])
    pause 0.4
    screenshot "22-r2p2.png"
    $ medir("22-r2p2")
    type "8"
    keysym "K_TAB"
    type "2"
    click "Comprobar"
    pause 0.4
    screenshot "23-r2p2-error.png"
    $ medir("23-r2p2-error")
    click id "campo_personas"
    keysym "K_BACKSPACE"
    type "6"
    click "Comprobar"
    pause 0.4
    screenshot "24-r2-superado.png"
    click "Seguir"
    assert eval (intentos("fila-y-cadena.2") == [("0", "capacidad_por_tamano"), ("1", "")])

    # Maletín: un código erróneo y el bueno. Después, la puerta.
    click id "zona_maletin"
    click "Probar el código"
    pause 0.4
    screenshot "30-maletin-error.png"
    click id "subir_0" repeat 5
    click id "subir_1" repeat 6
    click id "subir_2" repeat 2
    click "Probar el código"
    pause 0.4
    screenshot "31-maletin-abierto.png"
    advance until screen "sala"
    assert eval ("llave" in partida.inventario)
    click id "zona_puerta"
    advance
    pause 0.8
    screenshot "32-bruno.png"
    advance until screen "sala"
    pause 0.8
    screenshot "33-servidores.png"
    assert eval (partida.sala == "sala-servidores")

    # Reto 3
    click id "zona_consola"
    advance until screen "reto"
    pause 0.4
    screenshot "40-r3p1.png"
    $ medir("40-r3p1")
    click id "marca_7"
    click "Comprobar"
    pause 0.4
    screenshot "41-r3p1-error.png"
    $ medir("41-r3p1-error")
    click id "marca_9"
    click "Comprobar"
    click "Seguir"
    assert eval (intentos("el-que-se-salta.1") == [("0", "culpa_al_borrado"), ("1", "")])
    pause 0.4
    screenshot "42-r3p2.png"
    $ medir("42-r3p2")
    click id "pieza_4"
    click id "pieza_1"
    click id "pieza_0"
    click "Comprobar"
    pause 0.4
    screenshot "43-r3p2-error.png"
    $ medir("43-r3p2-error")
    click id "hueco_quitar"
    click id "pieza_3"
    click "Comprobar"
    pause 0.4
    screenshot "44-r3-superado.png"
    click "Seguir"
    assert eval (intentos("el-que-se-salta.2") == [("0", "borra_por_fuera"), ("1", "")])
    assert eval ("memoria-usb" not in partida.inventario)

    # Reto 4
    click id "zona_armario"
    pause 0.8
    screenshot "50-armario.png"
    click id "zona_pantalla"
    advance until screen "reto"
    pause 0.4
    screenshot "51-r4p1.png"
    $ medir("51-r4p1")
    click id "elemento_crear"
    click id "elemento_dato"
    click id "elemento_enganchar-vera"
    click id "elemento_enganchar-leo"
    click "Comprobar"
    pause 0.4
    screenshot "52-r4p1-error.png"
    $ medir("52-r4p1-error")
    click id "puesto_3"
    click id "puesto_4"
    click id "elemento_enganchar-leo"
    click id "elemento_enganchar-vera"
    click "Comprobar"
    click "Seguir"
    assert eval (intentos("aviso-en-medio.1") == [("0", "pierde_el_resto"), ("1", "")])
    pause 0.4
    screenshot "53-r4p2.png"
    $ medir("53-r4p2")
    click id "pieza_0"
    click id "pieza_1"
    click id "pieza_2"
    click "Comprobar"
    pause 0.4
    screenshot "54-r4p2-error.png"
    $ medir("54-r4p2-error")
    click id "hueco_condicion"
    click id "pieza_1"
    click "Comprobar"
    pause 0.4
    screenshot "55-r4-superado.png"
    click "Seguir"
    pause 0.8
    screenshot "56-entrega.png"
    advance until screen "tarjeta"
    pause 0.4
    screenshot "57-sala-completada.png"
    click "Seguir"
    pause 0.3
    assert eval (intentos("aviso-en-medio.2") == [("0", "no_mira_el_siguiente"), ("1", "")])
    assert eval ("memoria-usb" in partida.inventario)
    click id "cuaderno"
    pause 0.4
    screenshot "58-cuaderno.png"
    click "Cerrar"
    click id "salida"
    pause 0.8
    click id "zona_puerta"
    pause 0.8

    # Atril y reto final
    click id "zona_atril"
    pause 0.4
    screenshot "60-atril-memoria.png"
    advance until screen "sala"
    assert eval ("atril" in partida.cerraduras)
    click id "zona_atril"
    advance until screen "reto"
    pause 0.4
    screenshot "61-r5p1.png"
    $ medir("61-r5p1")
    click id "fila_0_0"
    click id "fila_1_2"
    click id "fila_2_1"
    click id "fila_3_1"
    click id "fila_4_1"
    click "Comprobar"
    pause 0.4
    screenshot "62-r5p1-error.png"
    $ medir("62-r5p1-error")
    click id "fila_3_3"
    click "Comprobar"
    click "Seguir"
    assert eval (intentos("programa-definitivo.1") == [("0", "olvida_llegar"), ("1", "")])
    pause 0.4
    screenshot "63-r5p2.png"
    $ medir("63-r5p2")
    click id "pieza_1"
    click id "pieza_1"
    click id "pieza_0"
    click id "pieza_2"
    click id "pieza_1"
    click id "pieza_1"
    click "Comprobar"
    pause 0.4
    screenshot "64-r5p2-error.png"
    $ medir("64-r5p2-error")
    click id "hueco_enlazada1"
    click id "pieza_2"
    click "Comprobar"
    pause 0.4
    screenshot "65-r5-superado.png"
    click "Seguir"
    assert eval (intentos("programa-definitivo.2") == [("0", "olvida_recorrer"), ("1", "")])

    # Decisión, final y encuesta
    pause 0.8
    screenshot "70-antes-decision.png"
    advance until screen "elegir_decision"
    pause 0.4
    screenshot "71-decision.png"
    click id "decision_portatil"
    pause 0.4
    screenshot "72-consecuencia.png"
    click "Mantener la decisión"
    pause until screen "say"
    pause 0.6
    screenshot "73-final-ramon.png"
    advance
    pause 0.8
    screenshot "74-final-salma.png"
    advance until screen "tarjeta"
    assert eval (len(filas_csv(evento="final", opcion="a_tiempo")) == 1 and len(filas_csv(evento="fin_reto")) == 5)
    pause 0.4
    screenshot "75-tarjeta.png"
    click "Responder encuesta final"
    click id "item_0_4"
    click id "item_1_4"
    click id "item_2_4"
    click id "item_3_4"
    click id "item_4_4"
    click "Siguiente"
    pause 0.4
    screenshot "76-experiencia.png"
    click id "item_0_4"
    click id "item_1_4"
    click id "item_2_4"
    click id "item_3_4"
    click id "item_4_4"
    click "Siguiente"
    pause 0.4
    screenshot "77-escape.png"
    click id "escape_0_5"
    click id "escape_1_2"
    click id "dificultad_3"
    click "Continuar"
    assert screen "resumen_final" timeout 2.0
    pause 0.4
    screenshot "78-resumen.png"
    click id "cerrar_resumen"
    pause 0.4
    screenshot "79-exportar.png"
    assert eval (registro_actual.estado == "completada" and not registro_actual.error)
    assert eval ({f["tipo_respuesta"] for f in filas_csv(evento="respuesta")} == {"tabla", "escribir", "ordenar", "completar", "senalar", "eleccion"})

testcase abandono:
    $ guarda.sin_espera = True
    if not screen "main_menu":
        run MainMenu(confirm=False)
    click "Empezar"
    click id "item_0_3"
    click id "item_1_3"
    click id "item_2_3"
    click id "item_3_3"
    click id "item_4_3"
    click "Siguiente"
    advance until screen "sala"
    pause 0.8
    click id "zona_pizarra"
    advance until screen "reto"
    click id "fila_0_2"
    keysym "game_menu"
    click "Abandonar la partida"
    click "Sí, abandonar"
    pause until screen "say"
    pause 0.8
    screenshot "80-abandono.png"
    advance until screen "tarjeta"
    assert eval (len(filas_csv(evento="final", opcion="abandono")) == 1)

# El reloj se agota antes del último reto: cambia el final y la partida se puede terminar.
testcase prorroga:
    $ guarda.sin_espera = True
    if not screen "main_menu":
        run MainMenu(confirm=False)
    click "Empezar"
    click id "item_0_3"
    click id "item_1_3"
    click id "item_2_3"
    click id "item_3_3"
    click id "item_4_3"
    click "Siguiente"
    advance until screen "sala"
    pause 0.8
    $ explorar_todo()
    $ reloj.penalizar(3600)
    pause 1.0
    click id "zona_mesa"
    pause 0.8
    screenshot "81-reloj-agotado.png"
    $ partida.superar_paso("programa-definitivo")
    $ partida.superar_paso("programa-definitivo")
    click id "salida"
    advance until screen "elegir_decision"
    click id "decision_nube"
    click "Mantener la decisión"
    pause until screen "say"
    pause 0.8
    screenshot "82-prorroga.png"
    advance until screen "tarjeta"
    assert eval (len(filas_csv(evento="final", opcion="prorroga")) == 1)

testcase flechas:
    $ guarda.sin_espera = True
    if not screen "main_menu":
        run MainMenu(confirm=False)
    click "Empezar"
    click id "item_0_3"
    click id "item_1_3"
    click id "item_2_3"
    click id "item_3_3"
    click id "item_4_3"
    click "Siguiente"
    advance until screen "sala"
    pause 0.8
    assert eval (flechas_mal() == [])
    assert eval (flechas() == {"mesa": True})
    click id "pedir_ayuda"
    pause 0.4
    screenshot "83-pistas.png"
    keysym "game_menu"
    $ partida.obtener("llave")
    $ partida.cerraduras.update(["maletin", "puerta"])
    pause 0.3
    screenshot "84-flechas-aula.png"
    click id "zona_puerta"
    pause 0.8
    screenshot "85-flechas-servidores.png"
    assert eval (partida.sala == "sala-servidores" and set(flechas()) == {"armario", "puerta"})
