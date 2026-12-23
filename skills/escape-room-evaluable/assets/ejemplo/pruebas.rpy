# Recorridos automáticos del juego de muestra. Se copian al proyecto con --pruebas.
# En cada tipo de reto: un error previsto, uno no previsto y un acierto.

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

testcase default:
    $ guarda.sin_espera = True
    pause 0.3
    screenshot "00-menu.png"
    click "Empezar"
    click id "item_0_2"
    click id "item_1_3"
    click id "item_2_4"
    click id "item_3_2"
    click id "item_4_3"
    click "Siguiente"
    advance until screen "sala"
    pause 0.6
    screenshot "01-biblioteca.png"

    # Reto 1, `tabla`: previsto, no previsto y acierto.
    click id "zona_carrito"
    advance until screen "sala"
    click id "inventario_carpeta"
    click "Estudiar"
    click id "fila_0_0"
    click id "fila_1_1"
    click id "fila_2_1"
    click id "fila_3_1"
    click id "fila_4_1"
    click "Comprobar"
    pause 0.3
    screenshot "02-tabla-previsto.png"
    assert eval (not aviso_anterior())
    click id "fila_1_0"
    pause 0.3
    screenshot "02b-tabla-respuesta-anterior.png"
    assert eval (aviso_anterior())
    # Si se vuelve a la respuesta corregida, el aviso vuelve a ser el de ella.
    click id "fila_1_1"
    pause 0.1
    assert eval (not aviso_anterior())
    click id "fila_1_0"
    click id "fila_4_0"
    click "Comprobar"
    pause 0.3
    screenshot "03-tabla-no-previsto.png"
    click id "fila_4_1"
    click "Comprobar"
    click "Seguir"
    assert eval (intentos("frases-sin-cita.1") == [("0", "parafrasis_sin_cita"), ("0", "otro"), ("1", "")])

    # Reto 1, paso 2, `escribir`: previsto, no previsto y acierto.
    type "1"
    click "Comprobar"
    pause 0.1
    assert eval (not aviso_anterior())
    keysym "K_BACKSPACE"
    pause 0.1
    assert eval (aviso_anterior())
    type "7"
    click "Comprobar"
    keysym "K_BACKSPACE"
    type "2"
    click "Comprobar"
    click "Seguir"
    assert eval (intentos("frases-sin-cita.2") == [("0", "solo_literal"), ("0", "otro"), ("1", "")])

    # Reto 2.
    click id "zona_estanteria"
    pause 0.8
    screenshot "04-estanteria.png"
    click id "zona_libro-rojo"
    advance until screen "sala"
    click id "inventario_libro"
    click "Estudiar"
    type "vega"
    keysym "K_TAB"
    type "2021"
    click "Comprobar"
    click "Seguir"
    click id "salida"
    pause 0.8

    # El código 221 lleva a la segunda sala.
    click id "zona_fichero"
    click id "subir_0" repeat 2
    click id "subir_1" repeat 2
    click id "subir_2"
    click "Probar el código"
    advance until screen "sala"
    pause 0.8
    screenshot "05-ordenadores.png"
    assert eval (partida.sala == "ordenadores" and JUEGO["cerraduras"]["cajon"]["exige"] == ["frases-sin-cita", "datos-del-libro"])

    # Lo que todavía no se puede hacer.
    click id "zona_taquilla"
    advance until screen "sala"
    click id "zona_puesto"
    pause 0.8
    click id "zona_pantalla"
    advance until screen "sala"
    click id "zona_usb"
    advance until screen "sala"
    pause 0.3
    screenshot "06-puesto.png"
    assert eval (not partida.capas() and {"taquilla", "memoria"}.isdisjoint(partida.cerraduras))
    click id "salida"
    pause 0.8

    # Reto 4, `ordenar`: incompleto (no cuenta), previsto, no previsto y acierto.
    click id "zona_pizarra"
    advance until screen "reto"
    pause 0.3
    screenshot "07-ordenar.png"
    click id "elemento_mora-2019"
    click "Comprobar"
    pause 0.3
    screenshot "08-ordenar-incompleto.png"
    assert eval (intentos("lista-ordenada.1") == [])
    click id "elemento_mora-2021"
    click id "elemento_vega"
    click id "elemento_ibanez"
    click "Comprobar"
    pause 0.3
    screenshot "09-ordenar-previsto.png"
    assert eval (intentos("lista-ordenada.1") == [("0", "por_anio")])
    # Con todos colocados no está la lista de abajo y no hace falta desplazarse.
    assert eval (renpy.get_widget("reto", "elemento_vega") is None and renpy.get_widget("reto", "panel_paso").yadjustment.range == 0)
    assert eval (not aviso_anterior())
    # Se cambian dos de sitio: el que se quita deja libre su puesto.
    click id "puesto_1"
    pause 0.3
    screenshot "09b-ordenar-respuesta-anterior.png"
    assert eval (aviso_anterior() and renpy.get_widget("reto", "elemento_vega") is not None)
    assert eval (renpy.get_widget("reto", "panel_paso").yadjustment.range == 0)
    click id "puesto_4"
    click id "elemento_ibanez"
    click id "elemento_mora-2019"
    click "Comprobar"
    assert eval (intentos("lista-ordenada.1")[1:] == [("0", "otro")])
    click id "puesto_2"
    click id "puesto_3"
    click id "puesto_4"
    click id "elemento_mora-2019"
    click id "elemento_mora-2021"
    click id "elemento_vega"
    click "Comprobar"
    pause 0.3
    screenshot "10-ordenar-superado.png"
    click "Seguir"
    assert eval (intentos("lista-ordenada.1")[2:] == [("1", "")])
    assert eval (filas_csv(decision="lista-ordenada.1", correcta=1)[0]["opcion"] == "ibanez=1,mora-2019=2,mora-2021=3,vega=4")
    assert eval ("llave-pequena" in partida.inventario)

    # La taquilla da la memoria, que no sirve hasta terminar el reto 3.
    click id "zona_taquilla"
    advance until screen "sala"
    assert eval ("memoria-usb" in partida.inventario)
    click id "zona_puesto"
    pause 0.8
    click id "zona_usb"
    pause 0.3
    screenshot "11-pendiente.png"
    advance until screen "sala"
    assert eval ("memoria" not in partida.cerraduras and "memoria-usb" in partida.inventario)
    click id "salida"
    pause 0.8

    # Reto 3, `completar`: incompleto, previsto, no previsto y acierto.
    click id "zona_ordenadores"
    advance until screen "reto"
    pause 0.3
    screenshot "12-completar.png"
    click id "pieza_1"
    click "Comprobar"
    assert eval (intentos("frases-con-cita.1") == [])
    click id "hueco_frase"
    click id "pieza_0"
    click id "pieza_2"
    click "Comprobar"
    pause 0.3
    screenshot "13-completar-previsto.png"
    assert eval (intentos("frases-con-cita.1") == [("0", "copia_sin_comillas")])
    click id "hueco_frase"
    pause 0.1
    assert eval (not aviso_anterior())
    click id "pieza_2"
    pause 0.1
    assert eval (aviso_anterior())
    click id "hueco_fuente"
    click id "pieza_1"
    click "Comprobar"
    pause 0.3
    screenshot "14-completar-no-previsto.png"
    assert eval (intentos("frases-con-cita.1")[1:] == [("0", "otro")])
    click id "hueco_fuente"
    click id "pieza_2"
    click "Comprobar"
    click "Seguir"
    assert eval (intentos("frases-con-cita.1")[2:] == [("1", "")])
    click id "cuaderno"
    pause 0.3
    screenshot "15-cuaderno.png"
    click "Cerrar"

    # Colocar la memoria: desaparece del inventario y aparece en la mesa.
    click id "zona_puesto"
    pause 0.8
    click id "zona_usb"
    advance until screen "sala"
    pause 0.3
    screenshot "16-memoria-colocada.png"
    assert eval ("memoria-usb" not in partida.inventario and [c["id"] for c in partida.capas()] == ["usb-puesto"])

    # Reto final, `senalar`: sin señalar (no cuenta), previsto, no previsto y acierto.
    click id "zona_pantalla"
    advance until screen "reto"
    pause 0.3
    screenshot "17-senalar.png"
    assert eval (min(renpy.get_widget("reto", "marca_%d" % n).window_size[1] for n in (1, 2, 3, 4, 5, 7, 8, 9, 10)) >= 32)
    click "Comprobar"
    assert eval (intentos("revision-final.1") == [])
    click id "marca_4"
    click "Comprobar"
    pause 0.3
    screenshot "18-senalar-previsto.png"
    click id "marca_7"
    click "Comprobar"
    pause 0.3
    screenshot "19-senalar-no-previsto.png"
    click id "marca_3"
    pause 0.3
    screenshot "20-senalar-correcta.png"
    assert eval (aviso_anterior())
    click "Comprobar"
    click "Seguir"
    assert eval (intentos("revision-final.1") == [("0", "obra_en_la_lista"), ("0", "otro"), ("1", "")])
    assert eval (filas_csv(decision="revision-final.1", correcta=1)[0]["respuesta_texto"].startswith("Una siesta corta"))
    type "ibanez"
    click "Comprobar"
    click "Seguir"

    # Decisión y final a tiempo, sobre la sala y no sobre la vista cercana.
    advance until screen "elegir_decision"
    assert eval (fondo_visible == "ordenadores" and partida.sala == "puesto")
    pause 0.3
    screenshot "21a-decision.png"
    click id "decision_compartir"
    pause 0.3
    screenshot "21b-consecuencia.png"
    click "Mantener la decisión"
    pause until screen "say"
    pause 0.3
    screenshot "21-final.png"
    advance until screen "tarjeta"
    assert eval (len(filas_csv(evento="final", opcion="a_tiempo")) == 1 and len(filas_csv(evento="fin_reto")) == 5)
    click "Responder encuesta final"
    click id "item_0_4"
    click id "item_1_4"
    click id "item_2_5"
    click id "item_3_5"
    click id "item_4_5"
    pause 0.3
    screenshot "22-confianza.png"
    click "Siguiente"
    click id "item_0_4"
    click id "item_1_4"
    click id "item_2_4"
    click id "item_3_4"
    click id "item_4_4"
    click "Siguiente"
    click id "escape_0_5"
    click id "escape_1_2"
    click id "dificultad_3"
    click "Continuar"
    assert screen "resumen_final" timeout 2.0
    pause 0.3
    screenshot "23-resumen.png"
    click id "cerrar_resumen"
    pause 0.5
    assert eval (registro_actual.estado == "completada" and not registro_actual.error)
    assert eval ({f["tipo_respuesta"] for f in filas_csv(evento="respuesta")} == {"tabla", "escribir", "ordenar", "completar", "senalar", "eleccion"})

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
    keysym "game_menu"
    click "Abandonar la partida"
    click "Sí, abandonar"
    advance until screen "tarjeta"
    assert eval (len(filas_csv(evento="final", opcion="abandono")) == 1)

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
    screenshot "flechas-ordenadores-antes.png"
    assert eval (partida.sala == "ordenadores" and flechas() == {"puesto": True})
    $ explorar_todo()
    click id "zona_puesto"
    pause 0.8
    assert eval (flechas() == {})
    click id "salida"
    pause 0.8
    screenshot "flechas-ordenadores-despues.png"
    assert eval (flechas() == {"puesto": False})
    click id "salida"
    pause 0.8
    screenshot "flechas-biblioteca-despues.png"
    assert eval (flechas() == {"estanteria": False, "fichero": False})
