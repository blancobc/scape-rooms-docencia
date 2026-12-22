# Carga datos_juego.json, que genera crear_juego.py a partir de juego.yaml.

define config.rollback_enabled = False
define config.has_autosave = False
define config.has_quicksave = False

init -50 python:
    import json
    import correccion
    import estado_partida
    import marcas
    import registro_partida
    import reloj_partida
    import resumen_partida

    with renpy.open_file("datos_juego.json", encoding="utf-8") as _fichero:
        JUEGO = json.load(_fichero)

    AJUSTES = JUEGO["ajustes"]
    ENCUESTAS = JUEGO["encuestas"]

    def tal_cual(texto):
        """Ni etiquetas {} ni variables [] de Ren'Py. Para el código y lo que escribe el jugador."""
        return str(texto).replace("{", "{{").replace("[", "[[")

    def tx(texto):
        """Los textos del juego: literales, salvo el `código` dentro de una frase."""
        return marcas.con_letra(tal_cual(texto), FUENTE_CODIGO)

    def tx_o_codigo(texto, es_codigo):
        """Un texto que en unos pasos es una frase y en otros es todo código."""
        return tal_cual(texto) if es_codigo else tx(texto)

    # Las mismas marcas en los diálogos de guion.rpy.
    config.say_menu_text_filter = lambda texto: marcas.con_letra(texto, FUENTE_CODIGO)

init -20 python:
    gui.init(1280, 720)

# Estado de la partida. Se crea en cada Start().
default partida = None
default reloj = None
default jugando = False
default mostrar_zonas = False
default fondo_visible = None  # sala que se ve de fondo
default respuesta_paso = {}
default respuesta_corregida = None  # la última que se ha corregido, para saber si ha cambiado
default hueco_activo = None  # el hueco de `completar` o el campo de `escribir`
default marcas_paso = None  # lo que se marca de respuesta_corregida: correccion.marcas_de_fallo
default resultado_final = ""
