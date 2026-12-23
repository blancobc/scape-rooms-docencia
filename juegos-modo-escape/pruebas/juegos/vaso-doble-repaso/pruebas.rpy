# Vaso Doble en repaso, solo como prueba de la extensión: el juego sigue en adquisición.
# Falla una vez la reparación del reto 1, agota la del 2 y el diagnóstico del 3.

init python:
    def filas_csv(**filtro):
        return [f for f in registro_actual.filas if all(str(f[k]) == str(v) for k, v in filtro.items())]

    def textos_de(raiz):
        encontrados = []
        raiz.visit_all(lambda w: encontrados.append(w) if isinstance(w, Text) else None)
        return encontrados

    def se_lee(texto):
        return any(texto in "".join(str(t) for t in w.text) for s in renpy.get_showing_tags("screens")
                   for w in textos_de(renpy.get_screen(s)))

    def fin_de(reto):
        return [f["opcion"] for f in filas_csv(evento="fin_reto", reto=reto)]

testcase default:
    $ guarda.sin_espera = True
    pause 0.3
    click "Empezar"
    click "Siguiente"
    advance until screen "sala"
    click id "zona_papelera"
    advance until screen "sala"
    click id "zona_mostrador"
    advance until screen "sala"
    click id "zona_bandeja"
    advance until screen "sala"

    # Diagnósticos 1, 2 y 4, a la primera.
    click id "inventario_ticket"
    click "Estudiar"
    type "4"
    click "Comprobar"
    click "Seguir"
    click id "inventario_vasos"
    click "Estudiar"
    click id "fila_0_1"
    click id "fila_1_2"
    click id "fila_2_0"
    click "Comprobar"
    click "Seguir"
    click id "inventario_nota"
    click "Estudiar"
    type "15:35"
    click "Comprobar"
    click "Seguir"

    # Diagnóstico 3: se agota y se enseña la respuesta.
    click id "zona_maquina"
    pause 0.8
    click id "zona_pantalla"
    advance until screen "reto_diagrama_estados"
    type "11"
    click "Comprobar"
    pause 0.3
    screenshot "01-diagnostico-fallo.png"
    assert eval (se_lee("No es correcto. Te queda un intento.") and not se_lee("Esos serían los cinco segundos"))
    assert eval (renpy.get_widget("reto_diagrama_estados", "panel_paso").yadjustment.range == 0)
    keysym "K_BACKSPACE" repeat 2
    type "8"
    click "Comprobar"
    assert screen "respuesta_correcta" timeout 2.0
    pause 0.3
    screenshot "02-respuesta-correcta.png"
    assert eval (se_lee("6 s") and not se_lee("el mismo en que se abrió"))
    click "Seguir"

    # Reparación 1: un fallo, sin casos ni motivos, y acierto.
    click id "zona_cerradura"
    advance until screen "sala"
    click id "zona_editor"
    click id "paso_r1"
    pause 0.3
    screenshot "03-editor.png"
    assert eval (se_lee("Intento 1 de 2") and se_lee("Devolución normal"))
    click "Probar en el banco de pruebas"
    pause 0.3
    screenshot "04-editor-fallo.png"
    assert eval (se_lee("No es correcto. Te queda un intento.") and not se_lee("Devolución normal") and not se_lee("se esperaba"))
    # Ni repetir la misma ni cerrar y volver cambian nada.
    click "Probar en el banco de pruebas"
    assert eval (se_lee("Es la misma respuesta") and len(filas_csv(decision="r1.2")) == 1)
    click "Cerrar el editor"
    click id "zona_editor"
    click id "paso_r1"
    pause 0.3
    assert eval (se_lee("Te queda un intento.") and not se_lee("Devolución normal") and se_lee("Intento 2 de 2"))
    click id "transicion_t2"
    click id "pieza_t2_accion_0"
    pause 0.3
    screenshot "05-editor-respuesta-anterior.png"
    assert eval (not se_lee("Devolución normal"))
    assert eval (renpy.get_widget("reto_diagrama_estados", "marco_editor").window_size[1] + 116 <= 716)
    click "Probar en el banco de pruebas"
    pause 0.3
    screenshot "06-editor-superado.png"
    assert eval (se_lee("Solución correcta") and se_lee("Devolución normal"))
    click "Cerrar el editor"
    click "Seguir"
    assert eval (fin_de("r1") == ["superado"])

    # Reparación 2: se agota. No se dice la respuesta.
    click id "zona_editor"
    click id "paso_r2"
    click "Probar en el banco de pruebas"
    click id "transicion_tr"
    click id "pieza_tr_operador_0"
    click "Probar en el banco de pruebas"
    pause 0.3
    screenshot "07-reparacion-agotada.png"
    assert eval (se_lee("Reto no superado") and se_lee("Dígito: 2") and not se_lee("altura <"))
    click "Seguir"
    assert eval (fin_de("r2") == ["no_superado"])
    click id "zona_editor"
    pause 0.3
    screenshot "08-lista-editor.png"
    assert eval se_lee("No superado · dígito 2")
    # Un reto no superado no se vuelve a abrir en verde.
    click id "paso_r2"
    pause until screen "say"
    assert eval (se_lee("Este reto ya está terminado") and not renpy.get_screen("reto_diagrama_estados"))
    advance until screen "sala"

    # Reparación 3, desde un diagnóstico no superado: el material no lleva la conclusión.
    click id "zona_editor"
    click id "paso_r3"
    click "Ver el material"
    pause 0.3
    screenshot "09-material-sin-conclusion.png"
    assert eval (se_lee("Respuesta correcta del paso 1") and not se_lee("Lo que averiguaste"))
    click "Volver al editor"
    click id "transicion_t3"
    click id "pieza_t3_plazo_2"
    click "Probar en el banco de pruebas"
    click "Cerrar el editor"
    click "Seguir"
    assert eval (fin_de("r3") == ["no_superado"])
    click id "zona_editor"
    click id "paso_r4"
    click "Ver el material"
    assert eval se_lee("Lo que averiguaste")
    click "Volver al editor"
    click id "transicion_t2"
    click id "pieza_t2_evento_3"
    click "Probar en el banco de pruebas"
    click "Cerrar el editor"
    click "Seguir"
    click id "zona_banco"
    pause 0.3
    screenshot "10-tablero.png"
    click "Cerrar"

    click id "zona_candado"
    click id "subir_0"
    click id "subir_1" repeat 2
    click id "subir_2" repeat 5
    click id "bajar_3" repeat 2
    click "Probar el código"
    advance until screen "sala"
    assert eval ("candado" in partida.cerraduras)
    click id "zona_rejilla"
    advance until screen "reto_diagrama_estados"
    type "7:58:40"
    click "Comprobar"
    click "Seguir"
    click id "zona_cerradura"
    click id "zona_editor"
    click id "paso_r5"
    click id "transicion_t1"
    click id "pieza_t1_evento_1"
    click "Probar en el banco de pruebas"
    click "Cerrar el editor"
    click "Seguir"
    advance until screen "elegir_decision"
    click id "decision_80"
    click "Mantener la decisión"
    advance until screen "tarjeta"
    click "Responder encuesta final"
    click "Siguiente"
    click "Siguiente"
    click "Continuar"
    assert screen "resumen_final" timeout 2.0
    assert eval (registro_actual.estado == "completada" and len(filas_csv(evento="fin_reto")) == 5)
    # En el resumen sí están los casos y sus motivos.
    click id "concepto_0"
    pause 0.3
    screenshot "11-resumen-reparacion.png"
    assert eval (se_lee("✗ Devolución normal: se abonan 2 €; se esperaba 1 €") and not se_lee("Respuesta correcta"))
    click id "concepto_1"
    pause 0.3
    screenshot "12-resumen-agotada.png"
    assert eval (se_lee("Respuesta correcta") and se_lee("altura < 8"))
    click id "concepto_2"
    pause 0.3
    screenshot "13-resumen-diagnostico.png"
    assert eval se_lee("Esos serían los cinco segundos")
    click id "cerrar_resumen"
    assert screen "exportar_registro" timeout 2.0
