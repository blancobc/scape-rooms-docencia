# Recorridos automáticos del juego de muestra. Se copian al proyecto con --pruebas.

init python:
    def filas_csv(**filtro):
        return [f for f in registro_actual.filas if all(str(f[k]) == str(v) for k, v in filtro.items())]

    def doble_clic(x=None, y=None):
        """Dos pulsaciones seguidas en el mismo sitio, como las de un doble clic real.
        Sin coordenadas, donde lo haya dejado `move`."""
        import renpy.test.testmouse as raton
        if x is not None:
            raton.move_mouse(x, y)
        for _i in range(2):
            raton.press_mouse(1)
            raton.release_mouse(1)

testcase default:
    $ guarda.sin_espera = True
    click "Empezar"
    # Sin respuesta preseleccionada: «Siguiente» no responde hasta contestar todo.
    pause 0.3
    screenshot "01-encuesta-vacia.png"
    move id "siguiente" pos (0.5, 0.5)
    $ doble_clic()
    pause 0.3
    assert screen "matriz"
    assert eval (len(filas_csv(evento="encuesta")) == 0)
    click id "item_0_2"
    click id "item_1_3"
    click id "item_2_4"
    click "Siguiente"
    advance until screen "sala"
    assert eval ([f["opcion"] for f in filas_csv(evento="encuesta")] == ["2", "3", "4"])
    pause 0.6
    screenshot "02-biblioteca.png"
    click id "ver_zonas"
    pause 0.3
    screenshot "03-ver-zonas.png"
    keysym "z"

    # Zona de ambiente, objeto y marca de novedad.
    click id "zona_mesa"
    advance until screen "sala"
    click id "zona_carrito"
    advance until screen "sala"
    assert eval (partida.inventario == ["carpeta"] and not partida.capas())
    click id "cuaderno"
    pause 0.3
    screenshot "04-cuaderno-vacio.png"
    click "Cerrar"

    # Reto 1, paso 1: incompleto (no cuenta), error previsto y acierto.
    click id "inventario_carpeta"
    pause 0.3
    screenshot "05-examinar.png"
    click "Estudiar"
    pause 0.3
    screenshot "06-reto1-paso1.png"
    click "Comprobar"
    assert eval (len(filas_csv(evento="respuesta")) == 0)
    click id "fila_0_0"
    click id "fila_1_1"
    click id "fila_2_1"
    click id "fila_3_1"
    click "Comprobar"
    pause 0.3
    screenshot "07-reto1-error.png"
    assert eval (len(filas_csv(decision="frases-sin-cita.1", error_tipo="parafrasis_sin_cita", correcta=0, intento=1)) == 1)
    click id "fila_1_0"
    click "Comprobar"
    pause 0.3
    screenshot "08-reto1-paso-superado.png"
    click "Seguir"
    assert eval (len(filas_csv(decision="frases-sin-cita.1", correcta=1, intento=2, acierto_primera=0)) == 1)

    # Salir entre los dos pasos conserva el primero. Paso 2: error no previsto y acierto.
    click "Volver"
    assert screen "sala" timeout 2.0
    click id "inventario_carpeta"
    click "Estudiar"
    type "7"
    click "Comprobar"
    assert eval (len(filas_csv(decision="frases-sin-cita.2", error_tipo="otro")) == 1)
    keysym "K_BACKSPACE"
    type "2"
    pause 0.3
    screenshot "09-reto1-paso2.png"
    click "Comprobar"
    pause 0.3
    screenshot "10-reto1-superado.png"
    click "Seguir"
    assert eval (partida.retos == {"frases-sin-cita"} and len(filas_csv(evento="fin_reto")) == 1)

    # La cerradura no se abre todavía: código erróneo, −30 s.
    click id "zona_fichero"
    click "Probar el código"
    pause 0.3
    screenshot "11-codigo-erroneo.png"
    assert eval (reloj.penalizacion == 30)
    click "Cerrar"

    # Pista de un reto pendiente.
    click id "pedir_ayuda"
    click "Pedir pista 1"
    click "Pedir pista 2"
    pause 0.3
    screenshot "12-pistas.png"
    click "Cerrar"
    assert eval (reloj.penalizacion == 120 and len(filas_csv(evento="pista", reto="datos-del-libro")) == 2)

    # Reto 2: dos campos, con error previsto en uno. La tilde y las mayúsculas no cuentan.
    click id "zona_estanteria"
    pause 0.8
    screenshot "13-estanteria.png"
    click id "zona_caja"
    advance until screen "sala"
    assert eval ("caja" not in partida.cerraduras)
    click id "zona_libro-rojo"
    advance until screen "sala"
    click id "inventario_libro"
    click "Estudiar"
    type "vega"
    keysym "K_TAB"
    type "2018"
    click "Comprobar"
    pause 0.3
    screenshot "14-reto2-error.png"
    assert eval (len(filas_csv(decision="datos-del-libro.1", error_tipo="primera_edicion")) == 1)
    click id "campo_anio"
    keysym "K_BACKSPACE" repeat 4
    type "2021"
    click "Comprobar"
    click "Seguir"
    assert eval (filas_csv(decision="datos-del-libro.1", correcta=1)[0]["respuesta_texto"] == "Apellido: vega | Año: 2021")

    # Código 221, llave y reto final.
    click id "salida"
    pause 0.8
    click id "cuaderno"
    pause 0.3
    screenshot "15-cuaderno.png"
    click "Cerrar"
    click id "zona_fichero"
    click id "subir_0" repeat 2
    click id "subir_1" repeat 2
    click id "subir_2"
    pause 0.3
    screenshot "16-codigo.png"
    click "Probar el código"
    advance until screen "sala"
    assert eval ("llave-pequena" in partida.inventario)
    click id "zona_estanteria"
    pause 0.8
    click id "zona_caja"
    advance until screen "sala"
    assert eval ("caja" in partida.cerraduras)

    # El reto final se supera con el reloj agotado: prórroga.
    $ reloj.penalizar(900)
    pause 0.5
    screenshot "17-prorroga.png"
    click id "zona_caja"
    type "ibanez"
    keysym "K_TAB"
    type "rios"
    click "Comprobar"
    pause 0.3
    screenshot "18-reto3-error.png"
    assert eval (len(filas_csv(decision="lista-final.1", error_tipo="al_reves")) == 1)
    click id "campo_falta"
    keysym "K_BACKSPACE" repeat 6
    type "Rios"
    click id "campo_sobra"
    keysym "K_BACKSPACE" repeat 4
    type "Ibanez"
    click "Comprobar"
    click "Seguir"

    # Decisión del ODS, cambiada una vez, y final.
    advance until screen "elegir_decision"
    assert eval (fondo_visible == "biblioteca" and partida.sala == "estanteria")
    pause 0.3
    screenshot "19-decision.png"
    click id "decision_guardar"
    click "Cambiar la decisión"
    click id "decision_comentar"
    pause 0.3
    screenshot "20-consecuencia.png"
    click "Mantener la decisión"
    advance until screen "tarjeta"
    pause 0.3
    screenshot "21-final.png"
    assert eval (fondo_visible == "biblioteca")
    assert eval (len(filas_csv(evento="final", opcion="prorroga")) == 1)
    assert eval (len(filas_csv(decision="ods.lista", tipo_respuesta="eleccion", correcta="")) == 2)
    click "Responder encuesta final"
    click id "item_0_4"
    click id "item_1_4"
    click id "item_2_5"
    click "Siguiente"
    click id "item_0_4"
    click id "item_1_4"
    click id "item_2_4"
    click id "item_3_4"
    pause 0.3
    screenshot "22-experiencia.png"
    click id "item_4_4"
    click "Siguiente"
    click id "escape_0_5"
    click id "escape_1_2"
    pause 0.3
    screenshot "23-encuesta-final.png"
    move id "continuar" pos (0.5, 0.5)
    $ doble_clic()
    pause 0.3
    assert screen "encuesta_final"
    click id "dificultad_3"
    click "Continuar"
    pause 0.5
    screenshot "24-exportar.png"
    assert eval (registro_actual.estado == "completada" and not registro_actual.error)
    assert eval (len(filas_csv(evento="fin_reto")) == 3 and len(filas_csv(evento="reloj_agotado")) == 1)
    assert eval (len(filas_csv(evento="encuesta")) == 3 + 3 + 5 + 2 + 2)

testcase abandono:
    $ guarda.sin_espera = True
    if not screen "main_menu":
        run MainMenu(confirm=False)
    click "Empezar"
    click id "item_0_1"
    click id "item_1_1"
    click id "item_2_1"
    click "Siguiente"
    advance until screen "sala"
    keysym "game_menu"
    click "Abandonar la partida"
    pause 0.3
    screenshot "30-abandono.png"
    click "Sí, abandonar"
    advance until screen "tarjeta"
    click "Responder encuesta final"
    click id "item_0_1"
    click id "item_1_1"
    click id "item_2_1"
    click "Siguiente"
    click id "item_0_1"
    click id "item_1_1"
    click id "item_2_1"
    click id "item_3_1"
    click id "item_4_1"
    click "Siguiente"
    click id "escape_0_1"
    click id "escape_1_1"
    click id "dificultad_1"
    click "Continuar"
    pause 0.5
    assert eval (registro_actual.estado == "abandonada")
    assert eval (len(filas_csv(evento="final", opcion="abandono")) == 1)

# Doble clic con la espera real. Cada caso se repite sin espera para comprobar
# que la prueba detecta el problema que la espera evita.
testcase doble_clic:
    $ guarda.sin_espera = True
    if not screen "main_menu":
        run MainMenu(confirm=False)
    click "Empezar"
    click id "item_0_1"
    click id "item_1_1"
    click id "item_2_1"
    click "Siguiente"
    advance until screen "sala"
    pause 0.6
    $ guarda.sin_espera = False

    # Hide(): bajo el botón «Cerrar» del cuaderno está el fichero, que abriría la cerradura.
    $ explorados = len(filas_csv(evento="explorar"))
    click id "cuaderno"
    pause 0.6
    $ descartadas = guarda.descartadas
    move id "cerrar_cuaderno" pos (0.5, 0.5)
    pause 0.2
    $ doble_clic()
    pause 0.8
    assert eval (not renpy.get_screen("cuaderno"))
    assert eval (not renpy.get_screen("cerradura_codigo") and len(filas_csv(evento="explorar")) == explorados)
    assert eval (guarda.descartadas > descartadas)
    # La espera termina: una pulsación normal responde.
    click id "zona_fichero"
    pause 0.6
    assert screen "cerradura_codigo"
    click "Cerrar"
    pause 0.6

    # Sin la espera, la segunda pulsación sí abre la cerradura.
    click id "cuaderno"
    pause 0.6
    $ guarda.sin_espera = True
    move id "cerrar_cuaderno" pos (0.5, 0.5)
    pause 0.2
    $ doble_clic()
    pause 0.8
    assert screen "cerradura_codigo"
    $ guarda.sin_espera = False
    click "Cerrar"
    pause 0.6

    # call screen: de una pantalla a la siguiente, y diálogos.
    click id "zona_mesa"
    pause 0.6
    assert screen "say"
    $ explorados = len(filas_csv(evento="explorar"))
    $ doble_clic(620, 500)
    pause 0.8
    assert screen "sala"
    assert eval (len(filas_csv(evento="explorar")) == explorados)
    $ guarda.sin_espera = True
    click id "zona_mesa"
    pause 0.6
    $ doble_clic(620, 500)
    pause 0.8
    assert eval (len(filas_csv(evento="explorar")) == explorados + 2)
    $ guarda.sin_espera = False
