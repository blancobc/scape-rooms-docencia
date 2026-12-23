init python:
    def se_lee(texto):
        """Está en la pantalla del reto, entero o como parte de un texto. Los invisibles no cuentan."""
        encontrados = []
        renpy.get_screen("reto").visit_all(lambda w: encontrados.append(w) if isinstance(w, Text) else None)
        return any(texto in "".join(str(t) for t in w.text) for w in encontrados if w.style.color != (0, 0, 0, 0))

    def marcadas():
        paso = JUEGO["retos"][reto]["pasos"][indice_paso]
        return "/".join(p["id"] for p in correccion.partes(paso) if esta_mal(paso, p["id"]))

    def con_borde():
        return "/".join(i for i in marcadas().split("/") if marcas_paso["borde"] and i in marcas_paso["foco"])

    def medidas_partes():
        """Tamaño de cada hueco, campo o puesto, o de cada opción de una tabla, que se ve."""
        resultado = {}
        for nombre in ([a + b + c for a in ("hueco_", "campo_") for b in ("efecto", "contrario", "movimiento", "renta", "parametro", "cuerpo", "llamada", "a", "b", "c", "apellido", "anio", "pagina") for c in ("", "_1", "_2")]
                       + ["puesto_%d" % n for n in range(1, 5)]):
            parte = renpy.get_widget("reto", nombre)
            if parte is not None and getattr(parte, "window_size", None):
                resultado[nombre] = parte.window_size
        if JUEGO["retos"][reto]["pasos"][indice_paso]["tipo"] == "tabla":
            botones = []
            renpy.get_widget("reto", "panel_paso").child.visit_all(lambda w: botones.append(w) if isinstance(w, renpy.display.behavior.Button) else None)
            resultado = dict(enumerate(b.window_size for b in botones))
        return resultado

testcase default:
    $ guarda.sin_espera = True
    click "Empezar"
    click id "item_0_3"
    click "Siguiente"
    advance until screen "sala"

    # Cuatro huecos mal y un error con dos claves: el borde separa los dos de los que habla.
    click id "zona_carrito"
    click id "pieza_0"
    click id "pieza_1"
    click id "pieza_0"
    click id "pieza_0"
    pause 0.3
    $ antes = medidas_partes()
    click "Comprobar"
    pause 0.3
    screenshot "01-completar-dos-claves.png"
    assert eval (marcadas() == "efecto/contrario/movimiento/renta" and con_borde() == "efecto/contrario")
    assert eval (se_lee("En los huecos con borde: Con un precio más alto, se compra menos.") and hueco_activo == "efecto")
    assert eval (len(antes) == 4 and antes == medidas_partes())
    # Al cambiar uno, solo se quita su marca.
    click id "pieza_1"
    pause 0.3
    screenshot "02-completar-cambiado-uno.png"
    assert eval (marcadas() == "contrario/movimiento/renta" and se_lee("Respuesta anterior: En los huecos con borde"))
    click id "hueco_contrario"
    click id "pieza_0"
    assert eval (marcadas() == "movimiento/renta" and se_lee("Respuesta anterior: Con un precio más alto"))
    click "Comprobar"
    pause 0.3
    screenshot "03-completar-una-clave.png"
    assert eval (marcadas() == "movimiento/renta" and con_borde() == "movimiento" and hueco_activo == "movimiento" and se_lee("En el hueco con borde: La curva"))
    click id "pieza_1"
    click "Comprobar"
    assert eval (marcadas() == "renta" and se_lee("En el hueco marcado: Piensa"))
    # Sin terminar: el aviso ya no habla de esa respuesta y no hay marcas.
    $ respuesta_paso["renta"] = None
    click "Comprobar"
    assert eval (marcadas() == "" and se_lee("Completa todos los huecos."))
    click id "hueco_renta"
    click id "pieza_2"
    click "Comprobar"
    click "Seguir"

    # Código, con huecos repetidos y piezas vacías.
    click id "pieza_0"
    click id "pieza_2"
    click id "pieza_0"
    pause 0.3
    $ antes = medidas_partes()
    click "Comprobar"
    pause 0.3
    screenshot "04-completar-codigo.png"
    assert eval (marcadas() == "parametro/cuerpo/llamada" and con_borde() == "llamada" and se_lee("En los huecos con borde: La función espera"))
    assert eval (len(antes) == 7 and antes == medidas_partes())
    $ respuesta_paso.update(parametro="int *", cuerpo="*", llamada="&")
    click "Comprobar"
    pause until screen "tarjeta"
    click "Seguir"

    click id "zona_mesa"
    click id "pieza_1"
    click id "pieza_0"
    click id "pieza_3"
    pause 0.3
    $ antes = medidas_partes()
    click "Comprobar"
    pause 0.3
    screenshot "05-completar-imagen.png"
    assert eval (marcadas() == "a/b/c" and con_borde() == "c" and antes == medidas_partes())
    # Con una lista común, mover una pieza cambia dos huecos.
    click id "hueco_a"
    scroll id "panel_paso" amount 5
    pause 0.3
    click id "pieza_0"
    assert eval (marcadas() == "c")
    $ respuesta_paso.update(a="Mezcla", b="Reposo", c="Filtrado")
    click "Comprobar"
    pause until screen "tarjeta"
    click "Seguir"

    click id "zona_corcho"
    click id "fila_0_3"
    click id "fila_1_2"
    click id "fila_2_0"
    click id "fila_3_0"
    pause 0.3
    $ antes = medidas_partes()
    click "Comprobar"
    pause 0.3
    screenshot "06-tabla.png"
    assert eval (marcadas() == "f1/f2/f4" and con_borde() == "f4" and se_lee("En «Grado de acuerdo, de “nada” a “mucho”»: Entre"))
    assert eval (len(antes) == 16 and antes == medidas_partes())
    click id "fila_3_1"
    pause 0.3
    screenshot "07-tabla-cambiada-una.png"
    assert eval (marcadas() == "f1/f2" and se_lee("Respuesta anterior: En «Grado"))
    # `otro`: habla de todo lo que está mal y no hay borde.
    click "Comprobar"
    pause 0.3
    screenshot "08-tabla-otro.png"
    assert eval (marcadas() == "f1/f2" and con_borde() == "" and se_lee("En lo marcado: Mira si"))
    click id "fila_0_2"
    click id "fila_1_3"
    click "Comprobar"
    click "Seguir"
    click id "fila_0_1"
    click id "fila_1_0"
    click id "fila_2_1"
    click "Comprobar"
    pause 0.3
    screenshot "09-tabla-en-linea.png"
    assert eval (marcadas() == "f1/f2/f3" and con_borde() == "f1/f3" and se_lee("En lo que lleva borde: Las dos"))
    $ respuesta_paso.update(f1="Sí", f2="No", f3="Sí")
    click "Comprobar"
    pause until screen "tarjeta"
    click "Seguir"

    # El campo activo pasa a ser aquel del que habla el mensaje: se escribe en él. Dos soluciones.
    click id "zona_fichero"
    type "Vega Salas"
    keysym "K_TAB"
    type "2018"
    keysym "K_TAB"
    type "12"
    pause 0.3
    $ antes = medidas_partes()
    click "Comprobar"
    pause 0.3
    screenshot "10-escribir.png"
    assert eval (marcadas() == "anio/pagina" and con_borde() == "anio" and hueco_activo == "anio" and se_lee("En «Año»: En 2018"))
    assert eval (len(antes) == 3 and antes == medidas_partes())
    keysym "K_BACKSPACE" repeat 4
    type "2021"
    assert eval (respuesta_paso["anio"] == "2021" and marcadas() == "pagina")
    # Al salir y volver no hay aviso ni marcas.
    click "Comprobar"
    assert eval (marcadas() == "pagina")
    click "Volver"
    click id "zona_fichero"
    pause 0.3
    assert eval (marcadas() == "" and not aviso_paso)
    $ respuesta_paso.update(apellido="Vega", anio="2021", pagina="47")
    click "Comprobar"
    pause until screen "tarjeta"
    click "Seguir"

    click id "zona_estanteria"
    click id "elemento_profase"
    click id "elemento_anafase"
    click id "elemento_metafase"
    click id "elemento_telofase"
    pause 0.3
    $ antes = medidas_partes()
    click "Comprobar"
    pause 0.3
    screenshot "11-ordenar.png"
    assert eval (marcadas() == "anafase/metafase" and con_borde() == "" and se_lee("En lo marcado: Los cromosomas"))
    assert eval (len(antes) == 4 and antes == medidas_partes())
    click id "puesto_2"
    assert eval (marcadas() == "metafase")
    # `otro`: solo el primero que no va en su puesto.
    $ respuesta_paso.update({1: "metafase", 2: "profase", 3: "anafase", 4: "telofase"})
    click "Comprobar"
    pause 0.3
    screenshot "12-ordenar-otro.png"
    assert eval (marcadas() == "metafase" and se_lee("En lo marcado: Sigue"))
    $ respuesta_paso.update({1: "profase", 2: "metafase", 3: "anafase", 4: "telofase"})
    click "Comprobar"
    pause until screen "tarjeta"
    click "Seguir"
    pause 0.3
    assert eval (partida.terminada())
    # El CSV no lleva nada de las marcas.
    assert eval (not any("borde" in str(v) or "marcado" in str(v) for f in registro_actual.filas for v in f.values()))
