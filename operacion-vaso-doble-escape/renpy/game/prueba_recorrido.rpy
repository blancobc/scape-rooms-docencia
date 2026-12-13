# Recorrido automático del modo escape.
# Ejecutar desde la carpeta del SDK, pasando la carpeta del proyecto (la que contiene game/):
#   ./renpy.sh ~/Claude_Workspace/GitHub/scape-rooms-docencia/operacion-vaso-doble-escape/renpy test --overwrite-screenshots
# Las capturas se guardan en tests/screenshots/ (ignorado por git).
# Los retos 2 a 5 todavía usan los botones de prueba del modo desarrollador.

init python:
    def filas_csv(**filtro):
        return [f for f in registro_actual.filas if all(str(f[k]) == str(v) for k, v in filtro.items())]

testcase default:
    click "Empezar"
    click "Siguiente"
    advance until screen "sala"
    pause 0.6
    screenshot "01-cafeteria.png"
    click id "zona_papelera"
    advance until screen "sala"
    click id "zona_mostrador"
    advance until screen "sala"
    click id "zona_bandeja"
    advance until screen "sala"
    click id "zona_mesas"
    advance until screen "sala"
    assert eval (set(inventario) == {"llave", "ticket", "vasos", "nota"})
    move id "zona_papelera" pos (0.5, 0.5)
    pause 0.6
    screenshot "02-inventario.png"

    # Pistas: niveles 1 y 2 del reto 1, −3 minutos en total.
    click "Llamar a la encargada"
    click "Pedir pista 1"
    click "Pedir pista 2"
    pause 0.4
    screenshot "03-pistas.png"
    click "Colgar"
    assert eval (pistas_vistas[1] == 2 and reloj.penalizacion == 180)

    # Reto 1 · diagnóstico: primero 2 € (error «una_pasada») y después 4 €.
    click "Ticket"
    pause 0.3
    screenshot "04-examinar.png"
    click "Estudiar"
    click "Volver"
    assert screen "sala" timeout 2.0
    click "Ticket"
    click "Estudiar"
    type "2"
    click "Comprobar"
    pause 0.4
    screenshot "05-diagnostico-error.png"
    keysym "K_BACKSPACE"
    type "4"
    click "Comprobar"
    advance until screen "tarjeta"
    click "Seguir"
    assert eval (1 in diagnosticos)
    assert eval (len(filas_csv(reto=1, paso="diagnostico", error_tipo="una_pasada", correcta=0)) == 1)
    assert eval (len(filas_csv(reto=1, paso="diagnostico", correcta=1, intento=2)) == 1)

    # Reto 3 (provisional) desde la pantalla de la máquina.
    click id "zona_maquina"
    pause 0.6
    screenshot "06-maquina.png"
    click id "zona_pantalla"
    advance until screen "reto_provisional"
    click "Marcar como resuelto"

    # Reto 1 · reparación: el diagrama tal cual falla; quitando el abono de validarVaso() pasa.
    click id "zona_cerradura"
    advance until screen "sala"
    pause 0.6
    screenshot "07-panel.png"
    click id "zona_editor"
    click "Cerrar"
    assert screen "sala" timeout 2.0
    assert eval (not renpy.get_screen("editor_transiciones"))
    click id "zona_editor"
    click "Un vaso, dos euros"
    click "Probar en el banco de pruebas"
    pause 0.4
    screenshot "08-banco-rojo.png"
    assert eval (not ultimo_banco[1]["correcta"])
    click id "transicion_t2"
    pause 0.3
    screenshot "08b-piezas.png"
    click id "pieza_t2_accion_0"
    click "Probar en el banco de pruebas"
    pause 0.4
    screenshot "09-banco-verde.png"
    assert eval (1 in retos_resueltos)
    assert eval (len(filas_csv(reto=1, paso="reparacion", error_tipo="sin_cambios")) == 1)
    assert eval (len(filas_csv(reto=1, paso="reparacion", correcta=1, intento=2, acierto_primera=0)) == 1)
    click "Cerrar el editor"
    click "Seguir"
    click id "zona_banco"
    pause 0.3
    screenshot "10-tablero-banco.png"
    click "Cerrar"

    # Candado: un código erróneo (−30 s); con 1258 se abre, pero faltan los retos 2 y 4.
    click id "zona_candado"
    click "Cerrar"
    assert screen "sala" timeout 2.0
    click id "zona_candado"
    click "Probar el código"
    pause 0.5
    screenshot "11-candado-error.png"
    assert eval (reloj.penalizacion == 210)
    click id "subir_0"
    click id "subir_1" repeat 2
    click id "subir_2" repeat 5
    click id "bajar_3" repeat 2
    click "Probar el código"
    advance until screen "sala"
    assert eval (candado_abierto and not maquina_en_servicio)

    # Retos 2 y 4 (provisionales) desde el inventario; el interruptor ya funciona.
    click "Vasos"
    click "Estudiar"
    click "Marcar como resuelto"
    click "Nota"
    click "Estudiar"
    click "Marcar como resuelto"
    click id "zona_candado"
    advance until screen "sala"
    assert eval maquina_en_servicio
    pause 0.6
    screenshot "12-en-servicio.png"

    # Reto 5 con el reloj agotado: prórroga y final.
    $ reloj.penalizar(1800)
    pause 0.5
    click id "zona_rejilla"
    advance until screen "reto_provisional"
    pause 0.5
    screenshot "13-prorroga.png"
    click "Marcar como resuelto"
    advance until screen "tarjeta"
    click "Responder encuesta final"
    click "Siguiente"
    click "Siguiente"
    click "Continuar"
    pause 0.5
    screenshot "14-exportar.png"
    assert eval (registro_actual.estado == "completada")
