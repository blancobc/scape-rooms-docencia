# Recorridos automáticos del modo escape.
# Ejecutar desde la carpeta del SDK, pasando la carpeta del proyecto (la que contiene game/):
#   ./renpy.sh ~/Claude_Workspace/GitHub/scape-rooms-docencia/operacion-vaso-doble-escape-biblioteca/renpy test --overwrite-screenshots
# Las capturas se guardan en tests/screenshots/ (ignorado por git).
# «default» juega la partida completa, con errores previstos, y acaba en la prórroga.
# «abandono» empieza otra partida y la abandona desde el menú de pausa.

init python:
    def filas_csv(**filtro):
        return [f for f in registro_actual.filas if all(str(f[k]) == str(v) for k, v in filtro.items())]

testcase default:
    click "Empezar"
    click "Siguiente"
    advance until screen "sala"
    pause 0.6
    screenshot "01-cafeteria.png"
    click id "ver_zonas"
    pause 0.3
    screenshot "01b-ver-zonas.png"
    keysym "z"
    assert eval (not mostrar_zonas and len(filas_csv(evento="ver_zonas")) == 2)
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

    # Reto 1 · diagnóstico: «Volver», 2 € (error «una_pasada») y 4 €.
    click id "inventario_ticket"
    pause 0.3
    screenshot "04-examinar.png"
    click "Estudiar"
    click "Volver"
    assert screen "sala" timeout 2.0
    click id "inventario_ticket"
    click "Estudiar"
    type "2"
    click "Comprobar"
    pause 0.4
    screenshot "05-diagnostico-1.png"
    keysym "K_BACKSPACE"
    type "4"
    click "Comprobar"
    advance until screen "tarjeta"
    click "Seguir"
    assert eval (len(filas_csv(reto=1, paso="diagnostico", error_tipo="una_pasada", correcta=0)) == 1)
    assert eval (len(filas_csv(reto=1, paso="diagnostico", correcta=1, intento=2)) == 1)

    # Reto 2 · diagnóstico en tabla: primero 8,0 cm «Rechazado», después «Las dos».
    click id "inventario_vasos"
    click "Estudiar"
    click id "fila_0_1"
    click id "fila_1_1"
    click id "fila_2_0"
    click "Comprobar"
    pause 0.4
    screenshot "06-diagnostico-2.png"
    click id "fila_1_2"
    click "Comprobar"
    advance until screen "tarjeta"
    click "Seguir"
    assert eval (len(filas_csv(reto=2, paso="diagnostico", error_tipo="limite_rechazado")) == 1)
    assert eval (2 in diagnosticos)

    # Reto 4 · diagnóstico con hora: 08:00 (error) y 15:35.
    click id "inventario_nota"
    click "Estudiar"
    type "08:00"
    click "Comprobar"
    pause 0.4
    screenshot "07-diagnostico-4.png"
    keysym "K_BACKSPACE" repeat 5
    type "15:35"
    click "Comprobar"
    advance until screen "tarjeta"
    click "Seguir"
    assert eval (len(filas_csv(reto=4, paso="diagnostico", error_tipo="after_como_hora")) == 1)

    # Reto 3 · diagnóstico desde la pantalla de la máquina.
    click id "zona_maquina"
    pause 0.6
    screenshot "08-maquina.png"
    click id "zona_pantalla"
    advance until screen "diagnostico"
    type "6"
    click "Comprobar"
    advance until screen "tarjeta"
    click "Seguir"
    assert eval (diagnosticos == {1, 2, 3, 4})

    # Panel: «Cerrar» en la lista del editor y reparación de los retos 1 a 4.
    click id "zona_cerradura"
    advance until screen "sala"
    click id "zona_editor"
    click "Cerrar"
    assert screen "sala" timeout 2.0
    assert eval (not renpy.get_screen("editor_transiciones"))

    click id "zona_editor"
    click "Un vaso, dos euros"
    pause 0.3
    screenshot "08b-editor-inicial.png"
    click "Ver el material"
    pause 0.3
    screenshot "08c-material.png"
    click "Volver al editor"
    assert eval (not renpy.get_screen("material_reto"))
    click "Probar en el banco de pruebas"
    assert eval (not ultimo_banco[1]["correcta"])
    click id "transicion_t2"
    click id "pieza_t2_accion_0"
    click "Probar en el banco de pruebas"
    assert eval (1 in retos_resueltos)
    click "Cerrar el editor"
    click "Seguir"
    assert eval (len(filas_csv(reto=1, paso="reparacion", error_tipo="sin_cambios")) == 1)
    assert eval (len(filas_csv(evento="inicio_reto", reto=1)) == 1 and len(filas_csv(evento="fin_reto", reto=1)) == 1)
    assert eval (float(filas_csv(evento="fin_reto", reto=1)[0]["tiempo_reto_s"]) > 0)

    click id "zona_editor"
    click "Le falta un milímetro"
    click "Probar en el banco de pruebas"
    pause 0.4
    screenshot "09-editor-2-rojo.png"
    click id "transicion_tr"
    click id "pieza_tr_operador_2"
    click "Probar en el banco de pruebas"
    pause 0.4
    screenshot "10-editor-2-verde.png"
    assert eval (2 in retos_resueltos)
    click "Cerrar el editor"
    click "Seguir"

    click id "zona_editor"
    click "Cinco segundos"
    click id "transicion_t3"
    click id "pieza_t3_origen_0"
    click "Probar en el banco de pruebas"
    pause 0.4
    screenshot "11-editor-3-origen.png"
    assert eval (len(filas_csv(reto=3, paso="reparacion", error_tipo="origen_desde_disponible")) == 1)
    click id "pieza_t3_origen_1"
    click id "pieza_t3_plazo_2"
    click "Probar en el banco de pruebas"
    assert eval (3 in retos_resueltos)
    click "Cerrar el editor"
    click "Seguir"

    click id "zona_editor"
    click "Revisión programada"
    click id "transicion_t2"
    click id "pieza_t2_evento_1"
    click "Probar en el banco de pruebas"
    pause 0.4
    screenshot "12-editor-4-after.png"
    click id "pieza_t2_evento_3"
    click "Probar en el banco de pruebas"
    assert eval (4 in retos_resueltos)
    click "Cerrar el editor"
    click "Seguir"
    click id "zona_banco"
    pause 0.3
    screenshot "13-tablero-banco.png"
    click "Cerrar"

    # Candado: «Cerrar», un código erróneo (−30 s) y 1258. El interruptor ya funciona.
    click id "zona_candado"
    click "Cerrar"
    assert screen "sala" timeout 2.0
    click id "zona_candado"
    click "Probar el código"
    assert eval (reloj.penalizacion == 210)
    click id "subir_0"
    click id "subir_1" repeat 2
    click id "subir_2" repeat 5
    click id "bajar_3" repeat 2
    click "Probar el código"
    advance until screen "sala"
    assert eval maquina_en_servicio

    # Reto 5 con el reloj agotado: prórroga.
    $ reloj.penalizar(1800)
    click id "zona_rejilla"
    advance until screen "diagnostico"
    type "07:58:10"
    click "Comprobar"
    pause 0.6
    screenshot "14-diagnostico-5.png"
    keysym "K_BACKSPACE" repeat 8
    type "07:58:40"
    click "Comprobar"
    advance until screen "tarjeta"
    click "Seguir"
    assert eval (len(filas_csv(reto=5, paso="diagnostico", error_tipo="guarda_como_cambio")) == 1)
    click id "zona_cerradura"
    advance until screen "sala"
    click id "zona_editor"
    click "Todavía cabe uno más"
    click id "transicion_t1"
    click id "pieza_t1_evento_1"
    click "Probar en el banco de pruebas"
    pause 0.4
    screenshot "15-editor-5-verde.png"
    click "Cerrar el editor"
    click "Seguir"

    # Aviso preventivo (ODS 12) y final en la prórroga.
    advance until screen "configurar_aviso"
    click "Configurar el aviso"
    click "Solo al llenarse"
    click "Cambiar configuración"
    click "Al 80"
    pause 0.3
    screenshot "16-ods.png"
    click "Mantener configuración"
    advance until screen "tarjeta"
    pause 0.3
    screenshot "17-final.png"
    assert eval (len(filas_csv(evento="final", opcion="prorroga")) == 1)
    assert eval (len(filas_csv(paso="ods", decision="aviso_preventivo")) == 2)
    click "Responder encuesta final"
    click "Siguiente"
    click "Siguiente"
    click id "escape_0_5"
    click id "escape_1_2"
    pause 0.3
    screenshot "17b-encuesta-final.png"
    click "Continuar"
    pause 0.5
    screenshot "18-exportar.png"
    assert eval (len(filas_csv(evento="encuesta", decision="post.escape_interes", opcion=5)) == 1)
    assert eval (len(filas_csv(evento="encuesta", decision="post.escape_presion", opcion=2)) == 1)
    assert eval (len(filas_csv(evento="fin_reto")) == 5)
    assert eval (registro_actual.estado == "completada")
    assert eval (len(filas_csv(evento="reloj_agotado")) == 1)

testcase abandono:
    if not screen "main_menu":
        run MainMenu(confirm=False)
    click "Empezar"
    click "Siguiente"
    advance until screen "sala"
    keysym "game_menu"
    click "Abandonar la reparación"
    pause 0.3
    screenshot "20-abandono.png"
    click "Sí, abandonar"
    advance until screen "tarjeta"
    click "Responder encuesta final"
    click "Siguiente"
    click "Siguiente"
    click "Continuar"
    pause 0.5
    assert eval (registro_actual.estado == "abandonada")
    assert eval (len(filas_csv(evento="final", opcion="abandono")) == 1)
