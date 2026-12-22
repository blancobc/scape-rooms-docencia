# Recorridos automáticos de Signatura perdida. Se copian al proyecto con --pruebas.
# «default» no falla nada, «agotados» falla los dos intentos de cada paso y acaba en la prórroga,
# y «abandono» deja un reto a medias.

init python:
    import re

    # El juego no usa el historial de Ren'Py: aquí sirve para saber qué se ha dicho.
    config.history_length = 300

    def se_ha_dicho(principio):
        return any((h.what or "").startswith(principio) for h in _history_list)

    def filas_csv(**filtro):
        return [f for f in registro_actual.filas if all(str(f[k]) == str(v) for k, v in filtro.items())]

    def intentos(decision):
        return [(str(f["correcta"]), f["error_tipo"]) for f in filas_csv(evento="respuesta", decision=decision)]

    def textos_de(raiz):
        encontrados = []
        raiz.visit_all(lambda w: encontrados.append(w) if isinstance(w, Text) else None)
        return encontrados

    def sin_letra(texto):
        """Sin las etiquetas ni los caracteres que pone la plantilla en el código de una frase."""
        return re.sub(r"\{/?font[^}]*\}", "", texto).replace("\u2011", "-").replace("\u00a0", " ")

    def con_letra_de_codigo(texto):
        return any("{font=%s}%s{/font}" % (FUENTE_CODIGO, texto) in "".join(str(t) for t in w.text)
                   for s in renpy.get_showing_tags("screens") for w in textos_de(renpy.get_screen(s)))

    def se_lee(texto):
        """Está en alguna pantalla, entero o como parte de un texto."""
        return any(texto in sin_letra("".join(str(t) for t in w.text)) for s in renpy.get_showing_tags("screens")
                   for w in textos_de(renpy.get_screen(s)))

    def cabe(panel):
        """El panel del reto se ve entero, sin desplazarse en ninguna dirección."""
        w = renpy.get_widget("reto", panel)
        return w.yadjustment.range == 0 and w.xadjustment.range == 0

    def fines():
        return [(f["reto"], f["opcion"]) for f in filas_csv(evento="fin_reto")]

    TODOS = ["ficha", "intercambiar", "tomos", "fichas-sin-libro", "prestamo"]
    PASOS = ["%s.%d" % (r, n) for r in TODOS for n in (1, 2)]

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
    screenshot "01-encuesta.png"
    click id "item_0_3"
    click id "item_1_2"
    click id "item_2_2"
    click id "item_3_3"
    click id "item_4_2"
    click "Siguiente"
    advance
    pause 0.6
    screenshot "02-presentacion.png"
    advance until screen "sala"
    pause 0.6
    screenshot "03-biblioteca.png"
    assert eval (se_ha_dicho("Son las 13:30.") and se_ha_dicho("Si te atascas"))
    click id "zona_corcho"
    pause 0.3
    screenshot "04-tablon.png"
    advance until screen "sala"

    # Reto 1.
    click id "zona_carrito"
    advance until screen "sala"
    click id "inventario_ficha-prestamo"
    pause 0.3
    screenshot "05-ficha.png"
    click "Estudiar"
    pause 0.3
    screenshot "06-reto1-paso1.png"
    assert eval (con_letra_de_codigo("ficha") and con_letra_de_codigo("copias") and not se_lee("`"))
    assert eval (cabe("panel_material") and cabe("panel_paso"))
    click id "pieza_1"
    click "Comprobar"
    click "Seguir"
    pause 0.3
    type "8"
    keysym "K_TAB"
    type "3"
    pause 0.2
    screenshot "07-reto1-paso2.png"
    assert eval (cabe("panel_material") and cabe("panel_paso"))
    click "Comprobar"
    pause 0.3
    screenshot "08-reto1-superado.png"
    assert eval se_lee("Dígitos: 8 y 3 (los dos primeros del cajón).")
    click "Seguir"

    # La estantería: la caja se ve desde el principio y no se abre.
    click id "zona_estanteria"
    pause 0.8
    screenshot "09-estanteria.png"
    click id "zona_caja"
    pause until screen "say"
    advance until screen "sala"
    assert eval (se_ha_dicho("Una caja con cerradura") and "caja" not in partida.cerraduras)

    # El fichero con el código bueno, pero sin el reto 2, no se abre.
    click id "salida"
    pause 0.8
    click id "zona_fichero"
    click id "bajar_0" repeat 2
    click id "subir_1" repeat 3
    click id "subir_2" repeat 2
    click id "subir_3"
    pause 0.3
    screenshot "10-fichero.png"
    click "Probar el código"
    advance until screen "sala"
    assert eval ("cajon" not in partida.cerraduras and partida.sala == "biblioteca")

    # Reto 2.
    click id "zona_estanteria"
    pause 0.8
    click id "zona_libro-rojo"
    pause 0.5
    click id "inventario_libro"
    click "Estudiar"
    pause 0.3
    screenshot "11-reto2-paso1.png"
    assert eval (cabe("panel_material") and cabe("panel_paso"))
    click id "fila_0_1"
    click id "fila_1_2"
    click "Comprobar"
    click "Seguir"
    pause 0.3
    screenshot "12-reto2-paso2.png"
    click id "pieza_1"
    click id "pieza_1"
    click id "pieza_1"
    pause 0.3
    screenshot "13-reto2-completo.png"
    assert eval (cabe("panel_material") and cabe("panel_paso"))
    click "Comprobar"
    click "Seguir"
    click id "cuaderno"
    pause 0.3
    screenshot "14-cuaderno.png"
    click "Cerrar"
    click id "salida"
    pause 0.8

    # El cajón 8321 lleva al archivo.
    click id "zona_fichero"
    click id "bajar_0" repeat 2
    click id "subir_1" repeat 3
    click id "subir_2" repeat 2
    click id "subir_3"
    click "Probar el código"
    advance until screen "sala"
    pause 0.8
    screenshot "15-archivo.png"
    assert eval (partida.sala == "archivo" and se_ha_dicho("El cajón 8321 se abre."))

    # Reto 3: sin el microfilm no hay nada que leer.
    click id "zona_lector"
    pause until screen "say"
    advance until screen "sala"
    assert eval (se_ha_dicho("La pantalla está en negro.") and not filas_csv(evento="inicio_reto", reto="tomos"))
    click id "zona_cajas"
    advance until screen "sala"
    click id "zona_lector"
    pause 0.3
    screenshot "16-reto3-paso1.png"
    assert eval (cabe("panel_material") and cabe("panel_paso"))
    type "40"
    click "Comprobar"
    click "Seguir"
    pause 0.3
    screenshot "17-reto3-paso2.png"
    assert eval (cabe("panel_material") and cabe("panel_paso"))
    click id "fila_0_0"
    click id "fila_1_1"
    click id "fila_2_0"
    click id "fila_3_1"
    click "Comprobar"
    click "Seguir"

    # La puerta lleva a la biblioteca, y el fichero abierto, directamente al archivo.
    click id "zona_puerta"
    pause 0.8
    assert eval (partida.sala == "biblioteca")
    click id "zona_fichero"
    pause 0.8
    assert eval (partida.sala == "archivo" and renpy.get_screen("sala") is not None and not renpy.get_screen("cerradura_codigo"))

    # Reto 4. Al completar el archivo, el conserje da la llave.
    click id "zona_archivadores"
    pause 0.8
    screenshot "18-cajon.png"
    click id "zona_carpeta"
    pause 0.5
    click id "inventario_carpeta"
    click "Estudiar"
    pause 0.3
    screenshot "19-reto4-paso1.png"
    assert eval (cabe("panel_material") and cabe("panel_paso"))
    click id "fila_0_1"
    click id "fila_1_0"
    click id "fila_2_1"
    click id "fila_3_0"
    click "Comprobar"
    click "Seguir"
    click id "marca_4"
    pause 0.3
    screenshot "20-reto4-paso2.png"
    assert eval (cabe("panel_material") and cabe("panel_paso"))
    click "Comprobar"
    click "Seguir"
    pause 0.6
    screenshot "21-conserje.png"
    advance until screen "tarjeta"
    pause 0.3
    screenshot "22-archivo-completo.png"
    click "Seguir"
    assert eval (se_ha_dicho("Veo que ya sabes leer") and not se_ha_dicho("Las notas del chico") and "llave-pequena" in partida.inventario)

    # La caja y el reto final, con la segunda forma correcta.
    click id "salida"
    pause 0.8
    click id "zona_puerta"
    pause 0.8
    click id "zona_estanteria"
    pause 0.8
    click id "zona_caja"
    pause until screen "say"
    advance until screen "sala"
    click id "zona_caja"
    pause 0.3
    screenshot "23-reto5-paso1.png"
    assert eval (cabe("panel_material") and cabe("panel_paso"))
    click id "pieza_1"
    click "Comprobar"
    click "Seguir"
    pause 0.3
    screenshot "24-reto5-paso2.png"
    assert eval (cabe("panel_material") and cabe("panel_paso"))
    click id "elemento_nulo"
    click id "elemento_copias"
    click id "elemento_resta"
    click id "elemento_fin"
    click "Comprobar"
    click "Seguir"
    advance until screen "elegir_decision"
    pause 0.3
    screenshot "25-decision.png"
    assert eval (se_lee("ODS 12 · Producción y consumo responsables") and not se_ha_dicho("El técnico llega"))
    assert eval (renpy.get_widget("elegir_decision", "marco_decision").window_size[1] <= 720)
    click id "decision_renovar"
    click "Cambiar la decisión"
    click id "decision_optimizar"
    pause 0.3
    screenshot "26-consecuencia.png"
    click "Mantener la decisión"
    advance until screen "tarjeta"
    pause 0.3
    screenshot "27-final-a-tiempo.png"
    # En los diálogos de guion.rpy también.
    assert eval (any("de un {font=%s}&{/font} y de" % FUENTE_CODIGO in (h.what or "") for h in _history_list))
    assert eval (se_ha_dicho("¡Funciona!") and len(filas_csv(evento="final", opcion="a_tiempo")) == 1)
    assert eval (fines() == [(r, "superado") for r in TODOS])
    assert eval ([intentos(p) for p in PASOS] == [[("1", "")]] * 10)
    click "Responder encuesta final"
    click id "item_0_5"
    click id "item_1_4"
    click id "item_2_4"
    click id "item_3_5"
    click id "item_4_4"
    click "Siguiente"
    pause 0.3
    screenshot "28-experiencia.png"
    # El CSV va sin marcas.
    assert eval (not any("`" in str(v) for f in registro_actual.filas for v in f.values()))
    click id "item_0_4"
    click id "item_1_4"
    click id "item_2_4"
    click id "item_3_4"
    click "Siguiente"
    click id "escape_0_5"
    click id "escape_1_2"
    click id "dificultad_3"
    click "Continuar"
    assert screen "resumen_final" timeout 2.0
    pause 0.3
    screenshot "29-resumen-sin-fallos.png"
    assert eval (se_lee("Superado a la primera") and not se_lee("No superado"))
    click id "cerrar_resumen"
    assert screen "exportar_registro" timeout 2.0
    assert eval (registro_actual.estado == "completada" and not registro_actual.error)

testcase agotados:
    $ guarda.sin_espera = True
    if not screen "main_menu":
        run MainMenu(confirm=False)
    click "Empezar"
    click id "item_0_1"
    click id "item_1_1"
    click id "item_2_1"
    click id "item_3_1"
    click id "item_4_1"
    click "Siguiente"
    advance until screen "sala"

    # Reto 1.
    click id "zona_carrito"
    advance until screen "sala"
    click id "inventario_ficha-prestamo"
    click "Estudiar"
    click "Preguntar al conserje"
    click "Pedir la pista"
    pause 0.3
    screenshot "30-pista.png"
    assert eval (se_lee("&variable da la dirección") and not se_lee("Mira la ficha que hay bajo el carrito"))
    # La del reto final no se ofrece hasta tener la llave.
    assert eval (partida.retos_con_pista() == ["ficha", "intercambiar"])
    click "Cerrar"
    click id "pieza_0"
    click "Comprobar"
    pause 0.3
    screenshot "31-primer-fallo.png"
    assert eval (se_lee("No es correcto. Te queda un intento.") and not se_lee("Eso guarda un 5"))
    click id "pieza_2"
    click "Comprobar"
    assert screen "respuesta_correcta" timeout 2.0
    pause 0.3
    screenshot "32-respuesta-correcta.png"
    click "Seguir"
    # El segundo paso trae la línea corregida.
    assert eval (se_lee("ficha = &copias;"))
    type "5"
    keysym "K_TAB"
    type "3"
    click "Comprobar"
    pause 0.2
    # Al corregir, vuelve a estar activo el primer campo.
    keysym "K_BACKSPACE"
    type "9"
    keysym "K_TAB"
    keysym "K_BACKSPACE"
    type "2"
    click "Comprobar"
    pause 0.3
    screenshot "33-reto-no-superado.png"
    assert eval (se_lee("Reto no superado") and se_lee("Dígitos: 8 y 3"))
    click "Seguir"

    # Reto 2.
    click id "zona_estanteria"
    pause 0.8
    click id "zona_libro-rojo"
    pause 0.5
    click id "inventario_libro"
    click "Estudiar"
    click id "fila_0_2"
    click id "fila_1_1"
    click "Comprobar"
    click id "fila_0_0"
    click "Comprobar"
    assert screen "respuesta_correcta" timeout 2.0
    click "Seguir"
    click id "pieza_0"
    click id "pieza_0"
    click id "pieza_0"
    click "Comprobar"
    pause 0.3
    screenshot "34-reto2-fallo.png"
    click id "hueco_parametro"
    click id "pieza_2"
    click "Comprobar"
    click "Seguir"
    click id "salida"
    pause 0.8
    click id "zona_fichero"
    click id "bajar_0" repeat 2
    click id "subir_1" repeat 3
    click id "subir_2" repeat 2
    click id "subir_3"
    click "Probar el código"
    advance until screen "sala"
    pause 0.8
    assert eval (partida.sala == "archivo")

    # Reto 4 antes que el 3: el orden es libre.
    click id "zona_archivadores"
    pause 0.8
    click id "zona_carpeta"
    pause 0.5
    click id "inventario_carpeta"
    click "Estudiar"
    click id "fila_0_0"
    click id "fila_1_0"
    click id "fila_2_1"
    click id "fila_3_0"
    click "Comprobar"
    click id "fila_2_0"
    click "Comprobar"
    assert screen "respuesta_correcta" timeout 2.0
    pause 0.3
    screenshot "35-reto4-respuesta.png"
    click "Seguir"
    click id "marca_1"
    click "Comprobar"
    click id "marca_5"
    click "Comprobar"
    click "Seguir"
    assert eval ("llave-pequena" not in partida.obtenidos)
    click id "salida"
    pause 0.8

    # Reto 3.
    click id "zona_cajas"
    advance until screen "sala"
    click id "zona_lector"
    type "30"
    click "Comprobar"
    pause 0.2
    keysym "K_BACKSPACE" repeat 2
    type "22"
    click "Comprobar"
    assert screen "respuesta_correcta" timeout 2.0
    click "Seguir"
    click id "fila_0_1"
    click id "fila_1_0"
    click id "fila_2_1"
    click id "fila_3_0"
    click "Comprobar"
    click id "fila_1_1"
    click "Comprobar"
    click "Seguir"
    pause 0.6
    screenshot "36-conserje-no-superado.png"
    advance until screen "tarjeta"
    click "Seguir"
    assert eval (se_ha_dicho("Las notas del chico no hay quien las entienda a la primera.") and not se_ha_dicho("Veo que ya sabes"))
    assert eval ("llave-pequena" in partida.inventario)

    # Reto 5, ya en la prórroga.
    $ reloj.penalizar(1800)
    click id "zona_puerta"
    pause 0.8
    click id "zona_estanteria"
    pause 0.8
    screenshot "37-prorroga.png"
    click id "zona_caja"
    pause until screen "say"
    advance until screen "sala"
    click id "zona_caja"
    assert eval (partida.retos_con_pista() == ["prestamo"])
    click id "pieza_3"
    click "Comprobar"
    click id "pieza_2"
    click "Comprobar"
    assert screen "respuesta_correcta" timeout 2.0
    click "Seguir"
    click id "elemento_fin"
    click id "elemento_nulo"
    click id "elemento_copias"
    click id "elemento_resta"
    click "Comprobar"
    pause 0.3
    screenshot "38-reto5-fallo.png"
    click id "puesto_1"
    click id "puesto_2"
    click id "puesto_3"
    click id "puesto_4"
    click id "elemento_nulo"
    click id "elemento_resta"
    click id "elemento_copias"
    click id "elemento_fin"
    click "Comprobar"
    click "Seguir"
    pause until screen "say"
    pause 0.6
    screenshot "39-tecnico-corrige.png"
    assert eval (se_lee("El técnico llega y corrige lo que quedaba mal."))
    advance until screen "elegir_decision"
    click id "decision_servidor"
    click "Mantener la decisión"
    advance until screen "tarjeta"
    pause 0.3
    screenshot "40-final-prorroga.png"
    assert eval (se_lee("Has terminado todos los retos.") and se_ha_dicho("El programa arranca a las 14:00 con las fichas mezcladas."))
    assert eval (len(filas_csv(evento="final", opcion="prorroga")) == 1 and set(fines()) == {(r, "no_superado") for r in TODOS})
    assert eval ({p: [e for _c, e in intentos(p)] for p in PASOS} == {
        "ficha.1": ["valor_por_direccion", "indireccion_en_entero"], "ficha.2": ["indireccion_sin_efecto", "puntero_no_cambia"],
        "intercambiar.1": ["espera_referencia", "otro"], "intercambiar.2": ["sin_cambios", "referencia_de_otro_lenguaje"],
        "tomos.1": ["olvida_incremento", "suma_al_valor"], "tomos.2": ["suma_es_valor", "ampersand_es_valor"],
        "fichas-sin-libro.1": ["null_utilizable", "local_terminada"], "fichas-sin-libro.2": ["inicializacion", "asignacion"],
        "prestamo.1": ["punto_en_puntero", "precedencia"], "prestamo.2": ["retorno_antes", "resta_antes"]})
    click "Responder encuesta final"
    click id "item_0_2"
    click id "item_1_2"
    click id "item_2_2"
    click id "item_3_2"
    click id "item_4_2"
    click "Siguiente"
    click id "item_0_4"
    click id "item_1_4"
    click id "item_2_4"
    click id "item_3_4"
    click "Siguiente"
    click id "escape_0_5"
    click id "escape_1_2"
    click id "dificultad_4"
    click "Continuar"
    assert screen "resumen_final" timeout 2.0
    pause 0.3
    screenshot "41-resumen-c01.png"
    assert eval (se_lee("No superado · 4 fallos") and se_lee("Eso guarda un 5 en la ficha") and se_lee("La ficha guarda la dirección de copias"))
    click id "concepto_1"
    pause 0.3
    screenshot "42-resumen-c02.png"
    assert eval (se_lee("Los parámetros con & existen en C++"))
    click id "concepto_2"
    pause 0.3
    screenshot "43-resumen-c03.png"
    assert eval (se_lee("Al terminar la función, x deja de existir."))
    click id "concepto_3"
    pause 0.3
    screenshot "44-resumen-c04.png"
    assert eval (se_lee("Harían falta paréntesis: (*libro).copias."))
    click id "concepto_4"
    pause 0.3
    screenshot "45-resumen-c05.png"
    click id "cerrar_resumen"
    assert screen "exportar_registro" timeout 2.0

testcase abandono:
    $ guarda.sin_espera = True
    if not screen "main_menu":
        run MainMenu(confirm=False)
    click "Empezar"
    click id "item_0_1"
    click id "item_1_1"
    click id "item_2_1"
    click id "item_3_1"
    click id "item_4_1"
    click "Siguiente"
    advance until screen "sala"
    click id "zona_carrito"
    advance until screen "sala"
    click id "inventario_ficha-prestamo"
    click "Estudiar"
    click id "pieza_0"
    click "Comprobar"
    keysym "game_menu"
    click "Abandonar la partida"
    click "Sí, abandonar"
    pause until screen "say"
    pause 0.6
    screenshot "50-abandono.png"
    advance until screen "tarjeta"
    assert eval (se_ha_dicho("Dejas las notas sobre la mesa.") and se_ha_dicho("Esas no fallan.") and not se_ha_dicho("El técnico llega"))
    assert eval (len(filas_csv(evento="final", opcion="abandono")) == 1 and not fines())
    click "Responder encuesta final"
    click id "item_0_1"
    click id "item_1_1"
    click id "item_2_1"
    click id "item_3_1"
    click id "item_4_1"
    click "Siguiente"
    click id "item_0_3"
    click id "item_1_3"
    click id "item_2_3"
    click id "item_3_3"
    click "Siguiente"
    click id "escape_0_3"
    click id "escape_1_3"
    click id "dificultad_3"
    click "Continuar"
    assert screen "resumen_final" timeout 2.0
    pause 0.3
    screenshot "51-resumen-abandono.png"
    assert eval (se_lee("Sin terminar · 1 fallo") and se_lee("Eso guarda un 5 en la ficha") and registro_actual.estado == "abandonada")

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
    screenshot "flechas-biblioteca-antes.png"
    assert eval (flechas() == {"estanteria": True})
    # El fichero no tiene flecha hasta que se abre el cajón.
    $ partida.cerraduras.add("cajon")
    click id "zona_fichero"
    pause 0.8
    screenshot "flechas-archivo-antes.png"
    assert eval (partida.sala == "archivo" and flechas() == {"archivadores": True, "puerta": True})
    click id "zona_estantes"
    pause until screen "say"
    advance until screen "sala"
    $ explorar_todo()
    click id "zona_archivadores"
    pause 0.8
    click id "salida"
    pause 0.8
    screenshot "flechas-archivo-despues.png"
    assert eval (flechas() == {"archivadores": False, "puerta": False})
    click id "zona_puerta"
    pause 0.8
    screenshot "flechas-biblioteca-despues.png"
    assert eval (flechas() == {"estanteria": False, "fichero": False})
