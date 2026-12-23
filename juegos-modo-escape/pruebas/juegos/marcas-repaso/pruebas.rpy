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

    def explicada():
        """Alguna explicación del paso, a la vista."""
        return any(se_lee(t) for t in JUEGO["retos"][reto]["pasos"][indice_paso]["explicaciones"].values())

    def fallo_en_repaso(partes):
        return (marcadas() == partes and con_borde() == "" and se_lee("Lo marcado no es correcto. Te queda un intento.")
                and not se_lee("borde") and not explicada())

    def en_resumen(texto):
        encontrados = []
        renpy.get_screen("resumen_final").visit_all(lambda w: encontrados.append(w) if isinstance(w, Text) else None)
        return any(texto in "".join(str(t) for t in w.text) for w in encontrados)

# Todo mal dos veces: tras el primer fallo, marcas sin borde ni explicación; en el resumen, las dos cosas.
testcase default:
    $ guarda.sin_espera = True
    click "Empezar"
    click id "item_0_3"
    click "Siguiente"
    advance until screen "sala"

    click id "zona_carrito"
    click id "pieza_0"
    click id "pieza_1"
    click id "pieza_0"
    click id "pieza_0"
    pause 0.3
    $ antes = medidas_partes()
    click "Comprobar"
    pause 0.3
    screenshot "01-completar.png"
    assert eval (fallo_en_repaso("efecto/contrario/movimiento/renta") and hueco_activo == "efecto" and antes == medidas_partes())
    # La misma respuesta no gasta intento y sigue marcada.
    click "Comprobar"
    assert eval (marcadas() == "efecto/contrario/movimiento/renta" and se_lee("Es la misma respuesta."))
    click id "pieza_1"
    pause 0.3
    screenshot "02-completar-cambiado-uno.png"
    assert eval (marcadas() == "contrario/movimiento/renta" and se_lee("Respuesta anterior: no es correcta."))
    # Al salir y volver no hay marcas.
    click "Volver"
    click id "zona_carrito"
    pause 0.3
    assert eval (marcadas() == "" and se_lee("Te queda un intento."))
    $ respuesta_paso.update(efecto="aumenta", contrario="aumenta", movimiento="a otra curva", renta="no cambia")
    click "Comprobar"
    assert screen "respuesta_correcta" timeout 2.0
    click "Seguir"
    $ respuesta_paso.update(parametro="int ", cuerpo="*", llamada="")
    click "Comprobar"
    pause 0.3
    screenshot "03-completar-codigo.png"
    assert eval fallo_en_repaso("parametro/llamada")
    $ respuesta_paso.update(parametro="int &")
    click "Comprobar"
    pause until screen "tarjeta"
    click "Seguir"

    click id "zona_mesa"
    $ respuesta_paso.update(a="Reposo", b="Mezcla", c="Secado")
    click "Comprobar"
    pause 0.3
    screenshot "04-completar-imagen.png"
    assert eval fallo_en_repaso("a/b/c")
    $ respuesta_paso.update(a="Mezcla", b="Filtrado", c="Reposo")
    click "Comprobar"
    pause until screen "tarjeta"
    click "Seguir"

    click id "zona_corcho"
    $ respuesta_paso.update(f1="Continua", f2="Discreta", f3="Nominal", f4="Nominal")
    pause 0.3
    $ antes = medidas_partes()
    click "Comprobar"
    pause 0.3
    screenshot "05-tabla.png"
    assert eval (fallo_en_repaso("f1/f2/f4") and antes and antes == medidas_partes())
    click id "fila_0_2"
    assert eval (marcadas() == "f2/f4")
    click "Comprobar"
    assert screen "respuesta_correcta" timeout 2.0
    click "Seguir"
    $ respuesta_paso.update(f1="Sí", f2="No", f3="Sí")
    click "Comprobar"
    pause until screen "tarjeta"
    click "Seguir"

    click id "zona_fichero"
    $ respuesta_paso.update(apellido="Ortiz", anio="2018", pagina="47")
    pause 0.3
    $ antes = medidas_partes()
    click "Comprobar"
    pause 0.3
    screenshot "06-escribir.png"
    assert eval (fallo_en_repaso("apellido/anio") and hueco_activo == "apellido" and antes and antes == medidas_partes())
    $ respuesta_paso.update(apellido="Vega")
    click "Comprobar"
    pause until screen "tarjeta"
    click "Seguir"

    click id "zona_estanteria"
    $ respuesta_paso.update({1: "profase", 2: "anafase", 3: "metafase", 4: "telofase"})
    pause 0.3
    $ antes = medidas_partes()
    click "Comprobar"
    pause 0.3
    screenshot "07-ordenar.png"
    assert eval (fallo_en_repaso("anafase/metafase") and antes and antes == medidas_partes())
    $ respuesta_paso.update({1: "anafase", 2: "profase", 3: "metafase", 4: "telofase"})
    click "Comprobar"
    pause until screen "tarjeta"
    click "Seguir"
    pause 0.3

    $ conceptos_prueba = resumen_partida.resumen(partida)
    run Show("resumen_final", conceptos=conceptos_prueba)
    assert screen "resumen_final" timeout 2.0
    assert eval (en_resumen("✗\u00a0Nominal") and en_resumen("Entre «nada» y «mucho» hay un orden.") and en_resumen("✗\u00a02018") and en_resumen("✗\u00a0Filtrado"))
    # La primera respuesta va sin señalar.
    assert eval (en_resumen("Número de hermanos → Continua") and not en_resumen("✗\u00a0Continua"))
    python:
        def bajar(parte):
            panel = renpy.get_widget("resumen_final", "detalle_concepto").yadjustment
            panel.change(panel.range * parte)
    pause 0.3
    screenshot "08-resumen-1.png"
    $ bajar(0.17)
    pause 0.3
    screenshot "08-resumen-2.png"
    $ bajar(0.42)
    pause 0.3
    screenshot "08-resumen-3.png"
    $ bajar(0.5)
    pause 0.3
    screenshot "08-resumen-4.png"
    $ bajar(0.67)
    pause 0.3
    screenshot "08-resumen-5.png"
    $ bajar(0.84)
    pause 0.3
    screenshot "08-resumen-6.png"
    $ bajar(1)
    pause 0.3
    screenshot "08-resumen-7.png"
