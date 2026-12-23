# La muestra en repaso. `ejecutar.py` cambia el uso en una copia: el juego sigue en adquisición.
# «default» agota los intentos del primer paso de un reto de dos y los de un reto de un paso.
# «abandono» deja un reto a medias.

init python:
    def filas_csv(**filtro):
        return [f for f in registro_actual.filas if all(str(f[k]) == str(v) for k, v in filtro.items())]

    def intentos(decision):
        return [(str(f["correcta"]), f["error_tipo"], f["intento"]) for f in filas_csv(evento="respuesta", decision=decision)]

    def se_lee(texto):
        """Está en alguna pantalla, entero o como parte de un texto."""
        return any(texto in "".join(str(t) for t in w.text) for s in renpy.get_showing_tags("screens")
                   for w in textos_de(renpy.get_screen(s)))

    def textos_de(raiz):
        encontrados = []
        raiz.visit_all(lambda w: encontrados.append(w) if isinstance(w, Text) else None)
        return encontrados

    def fin_de(reto):
        return [f["opcion"] for f in filas_csv(evento="fin_reto", reto=reto)]

testcase default:
    $ guarda.sin_espera = True
    pause 0.3
    click "Empezar"
    click id "item_0_2"
    click id "item_1_3"
    click id "item_2_4"
    click id "item_3_2"
    click id "item_4_3"
    click "Siguiente"
    advance until screen "sala"
    click id "zona_carrito"
    advance until screen "sala"

    # Una pista por reto: la segunda.
    click id "pedir_ayuda"
    click "Pedir la pista"
    pause 0.3
    screenshot "01-pista.png"
    assert eval (se_lee("aunque se cuente con otras palabras") and not se_lee("El borrador está en una carpeta"))
    assert eval (se_lee("Ya tienes la pista de este reto") and [f["pista_nivel"] for f in filas_csv(evento="pista")] == [2] and reloj.penalizacion == 60)
    click "Cerrar"

    # Reto 1, paso 1: el primer fallo no se explica.
    click id "inventario_carpeta"
    click "Estudiar"
    pause 0.3
    screenshot "02-primer-intento.png"
    assert eval se_lee("Paso 1 de 2 · Intento 1 de 2")
    click id "fila_0_0"
    click id "fila_1_1"
    click id "fila_2_1"
    click id "fila_3_1"
    click "Comprobar"
    # Incompleta: no gasta intento.
    assert eval (intentos("frases-sin-cita.1") == [] and se_lee("Intento 1 de 2"))
    click id "fila_4_1"
    click "Comprobar"
    pause 0.3
    screenshot "03-primer-fallo.png"
    assert eval (se_lee("Lo marcado no es correcto. Te queda un intento.") and not se_lee("La idea sigue siendo ajena") and se_lee("Intento 2 de 2"))
    # Repetir la misma no gasta intento ni va al CSV.
    click "Comprobar"
    pause 0.3
    screenshot "04-misma-respuesta.png"
    assert eval (se_lee("Es la misma respuesta. Te queda un intento.") and len(intentos("frases-sin-cita.1")) == 1)
    # Salir y volver no devuelve intentos.
    click "Volver"
    click id "inventario_carpeta"
    click "Estudiar"
    pause 0.3
    screenshot "05-al-volver.png"
    assert eval (se_lee("Intento 2 de 2") and se_lee("Te queda un intento."))
    # Tampoco si, tras volver, se repite la que falló.
    click id "fila_0_0"
    click id "fila_1_1"
    click id "fila_2_1"
    click id "fila_3_1"
    click id "fila_4_1"
    click "Comprobar"
    assert eval (len(intentos("frases-sin-cita.1")) == 1 and "frases-sin-cita" not in partida.no_superados)
    click id "fila_1_0"
    pause 0.3
    screenshot "05b-respuesta-anterior.png"
    assert eval se_lee("Respuesta anterior: no es correcta. Te queda un intento.")
    click id "fila_4_0"
    click "Comprobar"

    # Agotado: se enseña la respuesta, sin explicarla, y se sigue con el paso 2.
    assert screen "respuesta_correcta" timeout 2.0
    pause 0.3
    screenshot "06-respuesta-correcta.png"
    assert eval (se_lee("3. Un trabajo reciente concluye… → Sí") and not se_lee("Se cita lo que viene de otras personas"))
    assert eval (intentos("frases-sin-cita.1") == [("0", "parafrasis_sin_cita", 1), ("0", "otro", 2)])
    assert eval (partida.paso_actual("frases-sin-cita") == 1 and "frases-sin-cita" not in partida.retos)
    click "Seguir"
    pause 0.3
    assert eval se_lee("Paso 2 de 2 · Intento 1 de 2")
    type "1"
    click "Comprobar"
    assert eval se_lee("Intento 2 de 2")
    keysym "K_BACKSPACE"
    type "2"
    click "Comprobar"
    pause 0.3
    screenshot "07-reto-no-superado.png"
    assert eval (se_lee("Reto no superado") and se_lee("Este paso sí es correcto") and se_lee("Dígito: 2"))
    click "Seguir"
    assert eval ("frases-sin-cita" in partida.retos and fin_de("frases-sin-cita") == ["no_superado"])
    click id "inventario_carpeta"
    pause 0.3
    screenshot "08-reto-terminado.png"
    assert eval se_lee("Este reto ya está terminado")
    click "Cerrar"

    # Reto 2, bien a la primera.
    click id "zona_estanteria"
    pause 0.8
    click id "zona_libro-rojo"
    advance until screen "sala"
    click id "inventario_libro"
    click "Estudiar"
    type "vega"
    keysym "K_TAB"
    type "2021"
    click "Comprobar"
    click "Seguir"
    assert eval (fin_de("datos-del-libro") == ["superado"])
    click id "salida"
    pause 0.8

    # Un reto no superado cuenta como terminado para la cerradura.
    click id "zona_fichero"
    click id "subir_0" repeat 2
    click id "subir_1" repeat 2
    click id "subir_2"
    click "Probar el código"
    advance until screen "sala"
    pause 0.8
    assert eval (partida.sala == "ordenadores")

    # Reto 4, de un paso: al agotarlo se entrega la recompensa y no se enseña la respuesta.
    click id "zona_pizarra"
    advance until screen "reto"
    pause 0.3
    assert eval (se_lee("Intento 1 de 2") and not se_lee("Paso 1 de"))
    click id "elemento_mora-2019"
    click id "elemento_mora-2021"
    click id "elemento_vega"
    click id "elemento_ibanez"
    click "Comprobar"
    pause 0.3
    screenshot "09-ordenar-fallo.png"
    click id "puesto_1"
    click id "puesto_4"
    click id "elemento_ibanez"
    click id "elemento_mora-2019"
    click "Comprobar"
    pause 0.3
    screenshot "10-un-paso-agotado.png"
    assert eval (se_lee("No es correcto y no quedan intentos.") and se_lee("Consigues: Llave pequeña") and not renpy.get_screen("respuesta_correcta"))
    click "Seguir"
    assert eval ("llave-pequena" in partida.inventario and fin_de("lista-ordenada") == ["no_superado"])

    # Reto 3, bien al segundo intento: superado.
    click id "zona_taquilla"
    advance until screen "sala"
    click id "zona_ordenadores"
    advance until screen "reto"
    click id "pieza_1"
    click id "pieza_0"
    click id "pieza_2"
    click "Comprobar"
    click id "hueco_frase"
    click id "pieza_2"
    click "Comprobar"
    click "Seguir"
    assert eval (fin_de("frases-con-cita") == ["superado"] and "frases-con-cita" not in partida.no_superados)

    # Reto final: agota el segundo paso.
    click id "zona_puesto"
    pause 0.8
    click id "zona_usb"
    advance until screen "sala"
    click id "zona_pantalla"
    advance until screen "reto"
    click id "marca_3"
    click "Comprobar"
    click "Seguir"
    type "Mora"
    click "Comprobar"
    keysym "K_BACKSPACE" repeat 4
    type "Vega"
    click "Comprobar"
    pause 0.3
    screenshot "11-final-agotado.png"
    click "Seguir"
    advance until screen "elegir_decision"
    click id "decision_compartir"
    click "Mantener la decisión"
    advance until screen "tarjeta"
    pause 0.3
    screenshot "12-tarjeta-final.png"
    assert eval (se_lee("Has terminado todos los retos.") and len(filas_csv(evento="final", opcion="a_tiempo")) == 1)
    click "Responder encuesta final"
    assert eval (not renpy.get_screen("resumen_final"))
    click id "item_0_4"
    click id "item_1_4"
    click id "item_2_5"
    click id "item_3_5"
    click id "item_4_5"
    click "Siguiente"
    click id "item_0_4"
    click id "item_1_4"
    click id "item_2_4"
    click id "item_3_4"
    click "Siguiente"
    click id "escape_0_5"
    click id "escape_1_2"
    click id "dificultad_3"
    click "Continuar"

    # No se pregunta por las explicaciones, que se ven después.
    assert eval ([f["decision"] for f in filas_csv(evento="encuesta") if f["decision"] in ("post.comprension", "post.explicaciones", "post.adecuacion")] == ["post.comprension", "post.adecuacion"])
    # El resumen va después de la encuesta, con el CSV ya cerrado.
    assert screen "resumen_final" timeout 2.0
    assert eval (registro_actual.estado == "completada" and not registro_actual.error)
    pause 0.3
    screenshot "13-resumen.png"
    assert eval (se_lee("No superado · 3 fallos") and se_lee("Superado a la primera") and se_lee("Superado · 1 fallo"))
    assert eval (se_lee("La idea sigue siendo ajena") and se_lee("La frase 2 es una copia literal y la 3 resume"))
    assert eval (renpy.get_widget("resumen_final", "marco_resumen").window_size[1] <= 720)
    python:
        _panel = renpy.get_widget("resumen_final", "detalle_concepto").yadjustment
        _panel.change(_panel.range)
    pause 0.3
    screenshot "13b-resumen-abajo.png"
    click id "concepto_1"
    pause 0.3
    screenshot "14-resumen-superado.png"
    assert eval (renpy.get_widget("resumen_final", "detalle_concepto").yadjustment.value == 0)
    assert eval (not se_lee("Tu respuesta") and not se_lee("Respuesta 1") and se_lee("Se cita a la autora por su apellido"))
    click id "concepto_2"
    pause 0.3
    screenshot "15-resumen-segundo-intento.png"
    assert eval (se_lee("parece que la frase la ha escrito el grupo") and not se_lee("Respuesta correcta"))
    click id "concepto_3"
    pause 0.3
    screenshot "16-resumen-ordenar.png"
    click id "concepto_4"
    pause 0.3
    screenshot "17-resumen-final.png"
    # Los dos errores tienen la misma explicación: se lee una vez.
    assert eval (se_lee("Tus dos respuestas") and se_lee("Esa persona sí está citada"))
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
    click id "inventario_carpeta"
    click "Estudiar"
    click id "fila_0_0"
    click id "fila_1_1"
    click id "fila_2_1"
    click id "fila_3_1"
    click id "fila_4_1"
    click "Comprobar"
    keysym "game_menu"
    click "Abandonar la partida"
    click "Sí, abandonar"
    advance until screen "tarjeta"
    click "Responder encuesta final"
    click id "item_0_1"
    click id "item_1_1"
    click id "item_2_1"
    click id "item_3_1"
    click id "item_4_1"
    click "Siguiente"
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
    screenshot "20-resumen-abandono.png"
    assert eval (se_lee("Sin terminar · 1 fallo") and se_lee("La idea sigue siendo ajena") and registro_actual.estado == "abandonada")
