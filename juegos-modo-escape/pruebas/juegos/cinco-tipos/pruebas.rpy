init python:
    def intentos(decision):
        return [(str(f["correcta"]), f["error_tipo"]) for f in registro_actual.filas if f["evento"] == "respuesta" and f["decision"] == decision]

    def respuesta(decision):
        return [f for f in registro_actual.filas if f["evento"] == "respuesta" and f["decision"] == decision][-1]

    def pulsar():
        """Una pulsación donde lo haya dejado `move`. Dos con 0,1 s entre ellas son un doble
        clic en el que la pantalla ya se ha vuelto a dibujar."""
        import renpy.test.testmouse as raton
        raton.press_mouse(1)
        raton.release_mouse(1)

    def codigo_medido():
        """El ancho calculado cubre el del texto que dibuja Ren'Py, y no se pasa mucho."""
        for tamano in (14, 15, 16):
            real = Text("x" * 50, font=FUENTE_CODIGO, size=tamano, layout="nobreak").size()[0]
            calculado = medidas_material.ancho_codigo("x" * 50, tamano)
            if not real <= calculado <= real * 1.07:
                raise Exception("A tamaño %d mide %s y se calcula %s" % (tamano, real, calculado))
        return True

    def alto_minimo():
        """El menor alto en pantalla de lo que se puede pulsar en el material."""
        paso = JUEGO["retos"][reto]["pasos"][indice_paso]
        return min(renpy.get_widget("reto", "marca_" + p["id"]).window_size[1] for p in paso["pulsables"])

    def alto_decision():
        return renpy.get_widget("elegir_decision", "marco_decision").window_size[1]

    def panel(eje="y", nombre="panel_material"):
        p = renpy.get_widget("reto", nombre)
        return (p.xadjustment if eje == "x" else p.yadjustment).range

testcase default:
    $ guarda.sin_espera = True
    click "Empezar"
    click id "item_0_3"
    click "Siguiente"
    advance until screen "sala"

    # El ejemplo del diseño.
    click id "zona_carrito"
    pause 0.3
    screenshot "01-senalar-codigo.png"
    assert eval (alto_minimo() >= 32)
    click id "marca_4"
    click "Comprobar"
    click id "marca_7"
    click "Comprobar"
    click id "marca_3"
    pause 0.3
    screenshot "02-senalar-codigo-elegida.png"
    click "Comprobar"
    click "Seguir"
    assert eval (intentos("recuento.1") == [("0", "acumulador"), ("0", "otro"), ("1", "")])
    pause 0.3
    screenshot "03-completar-codigo.png"
    click id "pieza_1"
    click "Comprobar"
    click id "pieza_0"
    click "Comprobar"
    click "Seguir"
    assert eval (intentos("recuento.2") == [("0", "sin_cambios"), ("1", "")])

    # Hueco repetido, pieza vacía y pieza con espacio al final.
    click id "zona_mesa"
    click id "pieza_0"
    click id "pieza_0"
    pause 0.3
    screenshot "04-completar-funcion.png"
    click id "pieza_0"
    click "Comprobar"
    assert eval (respuesta("funcion.1")["opcion"] == "parametro=int ,cuerpo=,llamada=")
    click id "hueco_parametro"
    click id "pieza_1"
    click id "hueco_cuerpo_2"
    click id "pieza_1"
    pause 0.3
    screenshot "05-completar-funcion-llena.png"
    click "Comprobar"
    click id "hueco_llamada_1"
    click id "pieza_1"
    click "Comprobar"
    click "Seguir"
    assert eval (intentos("funcion.1") == [("0", "sin_cambios"), ("0", "llamada_sin_direccion"), ("1", "")])
    click id "elemento_uno"
    click id "elemento_nulo"
    click id "elemento_resta"
    click id "elemento_quedan"
    pause 0.3
    screenshot "06-ordenar-codigo.png"
    click "Comprobar"
    click id "puesto_1"
    click id "puesto_2"
    click id "puesto_3"
    click id "puesto_4"
    click id "elemento_nulo"
    click id "elemento_resta"
    click id "elemento_quedan"
    click id "elemento_uno"
    click "Comprobar"
    click id "puesto_2"
    click id "puesto_3"
    click id "elemento_quedan"
    click id "elemento_resta"
    click "Comprobar"
    click "Seguir"
    assert eval (intentos("funcion.2") == [("0", "retorno_antes"), ("0", "resta_antes"), ("1", "")])

    # Cincuenta caracteres: sin soporte y sin desplazamiento. Lo que no se puede pulsar no responde.
    click id "zona_corcho"
    pause 0.3
    screenshot "07-senalar-ancho.png"
    assert eval (panel("x") == 0 and panel("y") == 0)
    assert eval (codigo_medido() and alto_minimo() >= 32)
    move id "marca_1" pos (0.5, 0.5)
    $ pulsar()
    pause 0.1
    $ pulsar()
    pause 0.3
    assert eval (not respuesta_paso)
    click id "marca_4"
    click "Comprobar"
    click "Seguir"
    pause 0.3
    screenshot "08-senalar-tabla.png"
    assert eval (alto_minimo() >= 32)
    click id "marca_f2c2"
    click "Comprobar"
    click id "marca_f2c3"
    pause 0.3
    screenshot "09-senalar-tabla-elegida.png"
    click "Comprobar"
    click "Seguir"
    assert eval (intentos("ancho.2") == [("0", "misma_muestra"), ("1", "")])
    assert eval (respuesta("ancho.2")["opcion"] == "celda=f2c3" and respuesta("ancho.2")["respuesta_texto"] == "B · Día 2: 71")

    # Imagen: señalar una zona y colocar rótulos de una lista común, cada uno una vez.
    click id "zona_fichero"
    click id "marca_primera"
    click "Comprobar"
    click id "marca_segunda"
    pause 0.3
    screenshot "10-senalar-imagen.png"
    click "Comprobar"
    click "Seguir"
    assert eval (intentos("esquema.1") == [("0", "por_la_izquierda"), ("1", "")])
    click id "pieza_0"
    click id "pieza_2"
    pause 0.3
    screenshot "11-completar-imagen.png"
    click id "pieza_1"
    click "Comprobar"
    assert eval (intentos("esquema.2") == [("0", "cambiados")])
    click id "hueco_b"
    click id "pieza_1"
    assert eval (respuesta_paso["b"] == "Reposo" and respuesta_paso["c"] is None)
    click id "hueco_c"
    click id "pieza_2"
    click "Comprobar"
    pause until screen "tarjeta"
    click "Seguir"

    # Siete elementos: no caben con sus puestos y comprobar_juego.py lo avisa. Colocados, sí caben.
    click id "zona_estanteria"
    pause 0.3
    screenshot "12-ordenar-siete.png"
    assert eval (panel("y", "panel_paso") > 0)
    # El alto calculado por el comprobador coincide con el de la pantalla.
    assert eval (abs(500 + panel("y", "panel_paso") - medidas_material.alto_paso(JUEGO["retos"]["siete"]["pasos"][0], con_aviso=False)) <= 4)
    click id "elemento_siete"
    click id "elemento_uno"
    click id "elemento_dos"
    click id "elemento_tres"
    scroll id "panel_paso" amount 5
    pause 0.3
    click id "elemento_cuatro"
    click id "elemento_cinco"
    click id "elemento_seis"
    pause 0.3
    click "Comprobar"
    pause 0.3
    screenshot "13-ordenar-siete-error.png"
    assert eval (panel("y", "panel_paso") == 0 and intentos("siete.1") == [("0", "al_principio")])
    click id "puesto_1"
    click id "puesto_2"
    click id "puesto_3"
    click id "puesto_4"
    click id "puesto_5"
    click id "puesto_6"
    click id "puesto_7"
    $ respuesta_paso.update({1: "uno", 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete"})
    click "Comprobar"
    pause until screen "tarjeta"
    click "Seguir"

    # La decisión de otro juego, con la tabla más grande que se ha previsto: cabe entera.
    advance until screen "elegir_decision"
    pause 0.3
    screenshot "14-decision-con-tabla.png"
    assert eval (alto_decision() <= 700)
    click id "decision_optimizar"
    pause 0.3
    screenshot "15-consecuencia.png"
    click "Mantener la decisión"
    advance until screen "tarjeta"
    assert eval (partida.terminada())

# Bajo la pieza pulsada aparece otra del hueco siguiente.
# Un doble clic en una pieza no rellena también el hueco siguiente, ni coloca dos elementos.
testcase doble_clic:
    $ guarda.sin_espera = True
    if not screen "main_menu":
        run MainMenu(confirm=False)
    click "Empezar"
    click id "item_0_3"
    click "Siguiente"
    advance until screen "sala"
    click id "zona_mesa"
    pause 0.5
    $ guarda.sin_espera = False
    move id "pieza_1" pos (0.3, 0.5)
    pause 0.2
    $ pulsar()
    pause 0.1
    $ pulsar()
    pause 0.6
    assert eval (respuesta_paso.get("parametro") == "int *" and respuesta_paso.get("cuerpo") is None)
    # Sin la espera, la segunda pulsación sí lo rellena.
    click id "hueco_parametro"
    pause 0.5
    $ guarda.sin_espera = True
    move id "pieza_1" pos (0.3, 0.5)
    pause 0.2
    $ pulsar()
    pause 0.1
    $ pulsar()
    pause 0.6
    assert eval (respuesta_paso.get("cuerpo") == "*")
    click id "hueco_cuerpo"
    click id "pieza_1"
    click id "hueco_parametro"
    click id "pieza_1"
    click id "hueco_llamada"
    click id "pieza_1"
    click "Comprobar"
    click "Seguir"
    $ guarda.sin_espera = False
    pause 0.5
    move id "elemento_resta" pos (0.5, 0.5)
    pause 0.2
    $ pulsar()
    pause 0.1
    $ pulsar()
    pause 0.6
    assert eval ({n: e for n, e in respuesta_paso.items() if e} == {1: "resta"})
    move id "puesto_1" pos (0.5, 0.5)
    pause 0.2
    $ pulsar()
    pause 0.1
    $ pulsar()
    pause 0.6
    assert eval (not any(respuesta_paso.values()))
