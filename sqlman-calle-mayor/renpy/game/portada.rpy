## portada.rpy — menú principal temático (sustituye al genérico de screens.rpy)
## Se configura en configuracion.rpy: PORTADA_FONDO, PORTADA_PERSONAJES,
## PORTADA_SUBTITULO, PORTADA_ETIQUETA y PORTADA_ACENTO.
## Composición: fondo de la historia + velo oscuro a la izquierda con el título y los
## botones + protagonistas a la derecha, que entran con un pequeño fundido.
## "init offset" hace que esta pantalla se defina DESPUÉS de screens.rpy y la reemplace.

init offset = 10

transform portada_entrada(retraso=0.0):
    alpha 0.0 yoffset 40
    pause retraso
    easein 0.6 alpha 1.0 yoffset 0

transform portada_titulo:
    alpha 0.0 xoffset -40
    easein 0.5 alpha 1.0 xoffset 0

init python:
    def portada_capa(nombre, por_defecto):
        """Imagen definida en imagenes.rpy, o un sustituto si aún no existe."""
        if nombre and renpy.has_image(nombre):
            return nombre
        return por_defecto

    def portada_tamano_titulo(titulo):
        """Títulos largos más pequeños, para que quepan en 2-3 líneas."""
        n = len(titulo)
        if n <= 18:
            return 96
        if n <= 30:
            return 80
        return 64

style portada_boton is button:
    background Solid("#fffffff0")
    hover_background Solid(PORTADA_ACENTO)
    xsize 460
    xpadding 30
    ypadding 10
style portada_boton_text is button_text:
    color "#1d3557"
    hover_color "#ffffff"
    size 30
    bold True

style portada_titulo is text:
    bold True
    color "#ffffff"
    outlines [(5, "#1d3557", 0, 0), (5, "#00000066", 6, 6)]
    line_spacing -8
style portada_subtitulo is text:
    size 34
    color "#ffffff"
    outlines [(2, "#00000088", 0, 0)]


screen main_menu():
    tag menu

    ## Fondo de la historia (o color liso si aún no está definido)
    add portada_capa(PORTADA_FONDO, Solid("#1d3557"))

    ## Velo oscuro a la izquierda con degradado hacia el centro
    add Solid("#0d1b2ad0") xsize 900 ysize 1080
    for k in range(80):
        add Solid("#0d1b2a") xpos 900 + k * 5 xsize 5 ysize 1080 alpha (0.80 * (1.0 - k / 80.0))

    ## Protagonistas a la derecha. El último queda pegado al borde derecho, de modo
    ## que si su retrato está recortado por los lados el corte no se ve.
    $ protas = [p for p in PORTADA_PERSONAJES if renpy.has_image(p)][:3]
    for i, p in enumerate(protas):
        add p:
            xanchor 1.0
            yalign 1.0
            xpos 1920 - (len(protas) - 1 - i) * 340
            at portada_entrada(0.2 + 0.15 * i)

    ## Etiqueta, título y premisa (arriba)
    vbox:
        xpos 110
        ypos 110
        xmaximum 820
        spacing 22
        at portada_titulo
        if PORTADA_ETIQUETA:
            frame:
                background Solid(PORTADA_ACENTO)
                xpadding 20
                ypadding 6
                text PORTADA_ETIQUETA size 26 color "#ffffff" bold True substitute False
        text TITULO_JUEGO style "portada_titulo" size portada_tamano_titulo(TITULO_JUEGO) substitute False
        if PORTADA_SUBTITULO:
            text PORTADA_SUBTITULO style "portada_subtitulo" substitute False

    ## Botones (abajo, en posición fija)
    vbox:
        xpos 110
        yanchor 1.0
        ypos 985
        at portada_titulo
        vbox:
            spacing 12
            textbutton "Jugar" action Start() style "portada_boton"
            if renpy.has_screen("load"):
                textbutton "Cargar partida" action ShowMenu("load") style "portada_boton"
            if renpy.has_screen("preferences"):
                textbutton "Opciones" action ShowMenu("preferences") style "portada_boton"
            if renpy.variant("pc"):
                textbutton "Salir" action Quit(confirm=False) style "portada_boton"

    text "Al terminar podrás guardar el registro de tu partida (CSV) para entregarlo.":
        xpos 110
        yanchor 1.0
        ypos 1050
        size 22
        color "#ffffffcc"
