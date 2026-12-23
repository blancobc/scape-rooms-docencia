init python:
    def filas_csv(**filtro):
        return [f for f in registro_actual.filas if all(str(f[k]) == str(v) for k, v in filtro.items())]

    def recorrido(eje):
        """Píxeles que se puede desplazar el material."""
        panel = renpy.get_widget("reto", "panel_material")
        return (panel.xadjustment if eje == "x" else panel.yadjustment).range

testcase default:
    $ guarda.sin_espera = True
    click "Empezar"
    click id "item_0_3"
    click "Siguiente"
    advance until screen "sala"
    assert eval (JUEGO["cerraduras"]["cajon"]["exige"] == ["uno", "dos"])

    # Código de 48 caracteres: cabe entero. 1.500 avisa y no cuenta como intento.
    click id "zona_carrito"
    pause 0.4
    screenshot "01-codigo-48.png"
    assert eval (recorrido("x") == 0 and recorrido("y") == 0)
    type "1.500"
    click "Comprobar"
    pause 0.3
    screenshot "02-miles.png"
    assert eval (len(filas_csv(evento="respuesta")) == 0)
    keysym "K_BACKSPACE" repeat 5
    type "1500"
    click "Comprobar"
    click "Seguir"
    assert eval (len(filas_csv(decision="uno.1", correcta=1, intento=1, acierto_primera=1)) == 1)

    # Texto largo: barra vertical. La recompensa se cuenta sobre la sala principal.
    click id "zona_estanteria"
    pause 0.8
    click id "zona_libro-rojo"
    pause 0.4
    screenshot "03-texto-largo.png"
    assert eval (recorrido("y") > 0 and recorrido("x") == 0)
    type "2"
    click "Comprobar"
    click "Seguir"
    pause until screen "say"
    pause 0.3
    screenshot "04-recompensa.png"
    assert eval (fondo_visible == "biblioteca" and partida.sala == "estanteria")
    advance until screen "sala"
    pause 0.6
    assert eval (fondo_visible == "estanteria")

    # El cajón se abre con el reto final todavía pendiente.
    click id "salida"
    pause 0.8
    click id "zona_fichero"
    click id "subir_0"
    click id "subir_1" repeat 2
    click "Probar el código"
    advance until screen "sala"
    pause 0.8
    assert eval (partida.sala == "archivo" and "final" not in partida.retos)
    click id "zona_lector"
    pause 0.4
    screenshot "05-codigo-no-cabe.png"
    assert eval (recorrido("x") > 0 and recorrido("y") == 0)
    $ renpy.get_widget("reto", "panel_material").xadjustment.change(9999)
    pause 0.3
    screenshot "06-codigo-desplazado.png"
    type "3"
    click "Comprobar"
    click "Seguir"

    # Fin del tiempo a la vez que se recoge un objeto.
    click id "salida"
    pause 0.8
    $ reloj.penalizar(300)
    click id "zona_corcho"
    advance until screen "sala"
    pause 0.5
    screenshot "07-avisos.png"
    assert eval (aviso_agotado_activo() and renpy.get_screen("notify"))

    click id "zona_estanteria"
    pause 0.8
    click id "zona_caja"
    advance until screen "sala"
    click id "zona_caja"
    type "4"
    click "Comprobar"
    click "Seguir"
    pause until screen "say"
    assert eval (fondo_visible == "biblioteca" and partida.sala == "estanteria")
    advance
    pause 0.6
    screenshot "08-desenlace.png"
    advance until screen "tarjeta"
    assert eval (fondo_visible == "biblioteca" and len(filas_csv(evento="final", opcion="prorroga")) == 1)

testcase abandono_en_vista:
    $ guarda.sin_espera = True
    if not screen "main_menu":
        run MainMenu(confirm=False)
    click "Empezar"
    click id "item_0_3"
    click "Siguiente"
    advance until screen "sala"
    click id "zona_estanteria"
    pause 0.8
    keysym "game_menu"
    click "Abandonar la partida"
    click "Sí, abandonar"
    pause until screen "say"
    assert eval (fondo_visible == "biblioteca" and partida.sala == "estanteria")
