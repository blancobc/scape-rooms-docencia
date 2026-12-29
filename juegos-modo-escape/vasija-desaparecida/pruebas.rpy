# Partidas automaticas de «La vasija desaparecida».

init python:
    def filas_csv(**filtro):
        return [f for f in registro_actual.filas if all(str(f[k]) == str(v) for k, v in filtro.items())]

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
    click id "item_5_3"
    click "Siguiente"
    advance until screen "sala"
    pause 0.8
    screenshot "01-comisaria.png"

    # Reto 1
    click id "zona_pizarra"
    advance until screen "reto"
    pause 0.3
    screenshot "02-reto1.png"
    click id "pieza_1"
    click id "pieza_0"
    click id "pieza_2"
    click "Comprobar"
    pause 0.3
    screenshot "03-reto1-fallo.png"
    click id "hueco_solucion"
    click id "pieza_1"
    click "Comprobar"
    click "Seguir"
    advance until screen "sala"

    # Taquilla y reto 2
    click id "zona_taquillas"
    advance until screen "sala"
    pause 0.8
    screenshot "04-taquilla.png"
    click id "zona_carpetas"
    advance until screen "reto"
    pause 0.3
    screenshot "05-reto2a.png"
    click id "fila_0_0"
    click id "fila_1_0"
    click id "fila_2_1"
    click id "fila_3_2"
    click "Comprobar"
    pause 0.3
    screenshot "06-reto2a-fallo.png"
    click id "fila_0_3"
    click "Comprobar"
    click "Seguir"
    pause 0.3
    screenshot "07-reto2b.png"
    type "estado"
    click "Comprobar"
    pause 0.3
    screenshot "08-reto2b-fallo.png"
    keysym "K_BACKSPACE" repeat 8
    type "matricula"
    click "Comprobar"
    click "Seguir"
    advance until screen "sala"
    click id "salida"
    pause 0.8

    # Puerta al museo
    click id "zona_puerta"
    advance until screen "sala"
    pause 0.8
    assert eval (partida.sala == "museo")
    screenshot "09-museo.png"

    # Reto 3
    click id "zona_panel"
    advance until screen "reto"
    pause 0.3
    screenshot "10-reto3.png"
    click id "fila_0_1"
    click id "fila_1_2"
    click id "fila_2_3"
    click id "fila_3_0"
    click id "fila_4_2"
    click "Comprobar"
    pause 0.3
    screenshot "11-reto3-fallo.png"
    click id "fila_4_4"
    click "Comprobar"
    click "Seguir"
    advance until screen "sala"

    # Reto 4
    click id "zona_vitrina"
    advance until screen "sala"
    pause 0.8
    screenshot "12-vitrina.png"
    click id "zona_cartela"
    advance until screen "reto"
    pause 0.3
    screenshot "13-reto4a.png"
    click id "elemento_cambia"
    click id "elemento_abre"
    click id "elemento_anota"
    click id "elemento_confirma"
    click "Comprobar"
    pause 0.3
    screenshot "14-reto4a-fallo.png"
    click id "puesto_1"
    click id "puesto_2"
    click id "elemento_abre"
    click id "elemento_cambia"
    click "Comprobar"
    click "Seguir"
    pause 0.3
    screenshot "15-reto4b.png"
    click id "marca_5"
    click "Comprobar"
    pause 0.3
    screenshot "16-reto4b-fallo.png"
    click id "marca_8"
    click "Comprobar"
    click "Seguir"
    pause 0.3
    screenshot "16b-sala-completada.png"
    click "Seguir"
    advance until screen "sala"
    assert eval ("tarjeta-acceso" in partida.inventario)
    click id "salida"
    pause 0.8

    # Servidores
    click id "zona_puerta"
    advance until screen "sala"
    pause 0.8
    assert eval (partida.sala == "servidores")
    screenshot "17-servidores.png"
    click id "zona_armario"
    pause 0.8
    screenshot "18-armario.png"

    # Reto 5
    click id "zona_conexiones"
    advance until screen "reto"
    pause 0.3
    screenshot "19-reto5a.png"
    click id "marca_4"
    click "Comprobar"
    pause 0.3
    screenshot "20-reto5a-fallo.png"
    click id "marca_2"
    click "Comprobar"
    click "Seguir"
    pause 0.3
    screenshot "21-reto5b.png"
    click id "pieza_0"
    click id "pieza_1"
    click id "pieza_2"
    click id "pieza_1"
    click "Comprobar"
    pause 0.3
    screenshot "22-reto5b-fallo.png"
    click id "hueco_permiso"
    click id "pieza_1"
    click "Comprobar"
    click "Seguir"
    advance until screen "sala"
    click id "salida"
    pause 0.8

    # Reto 6
    click id "zona_consola"
    advance until screen "reto"
    pause 0.3
    screenshot "23-reto6.png"
    click id "pieza_1"
    click id "pieza_1"
    click id "pieza_0"
    click id "pieza_2"
    click "Comprobar"
    pause 0.3
    screenshot "24-reto6-fallo.png"
    click id "hueco_nulo"
    click id "pieza_1"
    click "Comprobar"
    click "Seguir"
    advance until screen "sala"

    # Disco y reto final
    click id "zona_herramientas"
    advance until screen "sala"
    assert eval ("disco-duro" in partida.inventario)
    click id "zona_armario"
    pause 0.8
    click id "zona_disco"
    advance until screen "sala"
    pause 0.3
    screenshot "25-disco.png"
    click id "zona_pantalla"
    advance until screen "reto"
    pause 0.3
    screenshot "26-reto7a.png"
    click id "pieza_1"
    click id "pieza_1"
    click id "pieza_1"
    click id "pieza_2"
    click id "pieza_0"
    click "Comprobar"
    pause 0.3
    screenshot "27-reto7a-fallo.png"
    click id "hueco_salida"
    click id "pieza_2"
    click "Comprobar"
    click "Seguir"
    pause 0.3
    screenshot "28-reto7b.png"
    type "Elena Cobo"
    click "Comprobar"
    pause 0.3
    screenshot "29-reto7b-fallo.png"
    keysym "K_BACKSPACE" repeat 10
    type "Bruno Lastra"
    click "Comprobar"
    click "Seguir"

    advance until screen "elegir_decision"
    pause 0.3
    screenshot "30-decision.png"
    click id "decision_borrar"
    click "Mantener la decisión"
    pause until screen "say"
    pause 0.3
    screenshot "31-final.png"
    advance until screen "tarjeta"
    assert eval (len(filas_csv(evento="fin_reto")) == 7)
    click "Responder encuesta final"
    click id "item_0_4"
    click id "item_1_4"
    click id "item_2_4"
    click id "item_3_4"
    click id "item_4_4"
    click id "item_5_4"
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
    screenshot "32-resumen.png"
    click id "cerrar_resumen"
    pause 0.5
    assert eval (registro_actual.estado == "completada" and not registro_actual.error)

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
    click id "item_5_1"
    click "Siguiente"
    advance until screen "sala"
    keysym "game_menu"
    click "Abandonar la partida"
    click "Sí, abandonar"
    advance until screen "tarjeta"
    assert eval (len(filas_csv(evento="final", opcion="abandono")) == 1)

testcase agotados:
    $ guarda.sin_espera = True
    if not screen "main_menu":
        run MainMenu(confirm=False)
    pause 0.3
    click "Empezar"
    click id "item_0_2"
    click id "item_1_3"
    click id "item_2_4"
    click id "item_3_2"
    click id "item_4_3"
    click id "item_5_3"
    click "Siguiente"
    advance until screen "sala"
    pause 0.8

    # Reto 1
    click id "zona_pizarra"
    advance until screen "reto"
    pause 0.3
    click id "pieza_1"
    click id "pieza_0"
    click id "pieza_2"
    click "Comprobar"
    pause 0.3
    click id "hueco_solucion"
    click id "pieza_2"
    click "Comprobar"
    click "Seguir"
    advance until screen "sala"

    # Taquilla y reto 2
    click id "zona_taquillas"
    advance until screen "sala"
    pause 0.8
    click id "zona_carpetas"
    advance until screen "reto"
    pause 0.3
    click id "fila_0_0"
    click id "fila_1_0"
    click id "fila_2_1"
    click id "fila_3_2"
    click "Comprobar"
    pause 0.3
    click id "fila_0_1"
    click "Comprobar"
    click "Seguir"
    pause 0.3
    type "estado"
    click "Comprobar"
    pause 0.3
    keysym "K_BACKSPACE" repeat 8
    type "observaciones"
    click "Comprobar"
    click "Seguir"
    advance until screen "sala"
    click id "salida"
    pause 0.8

    # Puerta al museo
    click id "zona_puerta"
    advance until screen "sala"
    pause 0.8
    assert eval (partida.sala == "museo")

    # Reto 3
    click id "zona_panel"
    advance until screen "reto"
    pause 0.3
    click id "fila_0_1"
    click id "fila_1_2"
    click id "fila_2_3"
    click id "fila_3_0"
    click id "fila_4_2"
    click "Comprobar"
    pause 0.3
    click id "fila_4_1"
    click "Comprobar"
    click "Seguir"
    advance until screen "sala"

    # Reto 4
    click id "zona_vitrina"
    advance until screen "sala"
    pause 0.8
    click id "zona_cartela"
    advance until screen "reto"
    pause 0.3
    click id "elemento_cambia"
    click id "elemento_abre"
    click id "elemento_anota"
    click id "elemento_confirma"
    click "Comprobar"
    pause 0.3
    click id "puesto_3"
    click id "puesto_4"
    click id "elemento_confirma"
    click id "elemento_anota"
    click "Comprobar"
    click "Seguir"
    pause 0.3
    click id "marca_5"
    click "Comprobar"
    pause 0.3
    click id "marca_2"
    click "Comprobar"
    click "Seguir"
    pause 0.3
    click "Seguir"
    advance until screen "sala"
    assert eval ("tarjeta-acceso" in partida.inventario)
    click id "salida"
    pause 0.8

    # Servidores
    click id "zona_puerta"
    advance until screen "sala"
    pause 0.8
    assert eval (partida.sala == "servidores")
    click id "zona_armario"
    pause 0.8

    # Reto 5
    click id "zona_conexiones"
    advance until screen "reto"
    pause 0.3
    click id "marca_4"
    click "Comprobar"
    pause 0.3
    click id "marca_1"
    click "Comprobar"
    click "Seguir"
    pause 0.3
    click id "pieza_0"
    click id "pieza_1"
    click id "pieza_2"
    click id "pieza_1"
    click "Comprobar"
    pause 0.3
    click id "hueco_permiso"
    click id "pieza_2"
    click "Comprobar"
    click "Seguir"
    advance until screen "sala"
    click id "salida"
    pause 0.8

    # Reto 6
    click id "zona_consola"
    advance until screen "reto"
    pause 0.3
    click id "pieza_1"
    click id "pieza_1"
    click id "pieza_0"
    click id "pieza_2"
    click "Comprobar"
    pause 0.3
    click id "hueco_nulo"
    click id "pieza_2"
    click "Comprobar"
    click "Seguir"
    advance until screen "sala"

    # Disco y reto final
    click id "zona_herramientas"
    advance until screen "sala"
    assert eval ("disco-duro" in partida.inventario)
    click id "zona_armario"
    pause 0.8
    click id "zona_disco"
    advance until screen "sala"
    pause 0.3
    click id "zona_pantalla"
    advance until screen "reto"
    pause 0.3
    click id "pieza_1"
    click id "pieza_1"
    click id "pieza_1"
    click id "pieza_2"
    click id "pieza_0"
    click "Comprobar"
    pause 0.3
    click id "hueco_salida"
    click id "pieza_1"
    click "Comprobar"
    click "Seguir"
    pause 0.3
    type "Elena Cobo"
    click "Comprobar"
    pause 0.3
    keysym "K_BACKSPACE" repeat 10
    type "Nuria Pelayo"
    click "Comprobar"
    click "Seguir"

    advance until screen "elegir_decision"
    pause 0.3
    click id "decision_borrar"
    click "Mantener la decisión"
    pause until screen "say"
    pause 0.3
    advance until screen "tarjeta"
    assert eval (len(filas_csv(evento="fin_reto")) == 7 and not filas_csv(evento="respuesta", correcta=1))
    click "Responder encuesta final"
    click id "item_0_4"
    click id "item_1_4"
    click id "item_2_4"
    click id "item_3_4"
    click id "item_4_4"
    click id "item_5_4"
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
    click id "cerrar_resumen"
    pause 0.5
    assert eval (registro_actual.estado == "completada" and not registro_actual.error)

