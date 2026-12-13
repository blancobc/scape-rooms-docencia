# Recorrido automático del modo escape con los retos provisionales.
# Ejecutar desde la carpeta del SDK, pasando la carpeta del proyecto (la que contiene game/):
#   ./renpy.sh ~/Claude_Workspace/GitHub/scape-rooms-docencia/operacion-vaso-doble-escape/renpy test --overwrite-screenshots
# Las capturas se guardan en tests/screenshots/ (ignorado por git).
# Usa los botones de prueba que solo aparecen en modo desarrollador.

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

    # Pistas: nivel 1 y 2 del reto 1, −3 minutos en total.
    click "Llamar a la encargada"
    click "Pedir pista 1"
    click "Pedir pista 2"
    pause 0.4
    screenshot "03-pistas.png"
    click "Colgar"
    assert eval (pistas_vistas[1] == 2 and reloj.penalizacion == 180)

    # Retos 1, 2 y 4 desde el inventario; reto 3 desde la pantalla.
    click "Ticket"
    pause 0.3
    screenshot "04-examinar.png"
    click "Estudiar"
    pause 0.3
    screenshot "05-reto-provisional.png"
    click "Marcar como resuelto"
    click "Vasos"
    click "Estudiar"
    click "Marcar como resuelto"
    click "Nota"
    click "Estudiar"
    click "Marcar como resuelto"
    click id "zona_maquina"
    pause 0.6
    screenshot "06-maquina.png"
    click id "zona_pantalla"
    advance until screen "reto_provisional"
    click "Marcar como resuelto"
    assert eval (retos_resueltos == {1, 2, 3, 4})

    # Panel y candado: un código erróneo (−30 s) y después 1258.
    click id "zona_cerradura"
    advance until screen "sala"
    pause 0.6
    screenshot "07-panel.png"
    click id "zona_candado"
    click "Probar el código"
    pause 0.5
    screenshot "08-candado-error.png"
    assert eval (reloj.penalizacion == 210)
    click id "subir_0"
    click id "subir_1" repeat 2
    click id "subir_2" repeat 5
    click id "bajar_3" repeat 2
    click "Probar el código"
    advance until screen "sala"
    assert eval maquina_en_servicio
    pause 0.6
    screenshot "09-en-servicio.png"

    # Reto 5 con el reloj agotado: prórroga.
    $ reloj.penalizar(1800)
    pause 0.5
    click id "zona_rejilla"
    advance until screen "reto_provisional"
    pause 0.5
    screenshot "10-prorroga.png"
    click "Marcar como resuelto"
    advance until screen "tarjeta"
    click "Responder encuesta final"
    click "Siguiente"
    click "Siguiente"
    click "Continuar"
    pause 0.5
    screenshot "11-exportar.png"
    assert eval (registro_actual.estado == "completada")
