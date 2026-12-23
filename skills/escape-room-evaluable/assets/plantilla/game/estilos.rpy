define COLOR_TEXTO = "#fff6e5"
define COLOR_ACENTO = "#a6ead5"
define COLOR_AVISO = "#ffb1a7"
define COLOR_AVISO_ANTERIOR = "#b3a3a0"
# Lo que está mal: normal y, si además es el hueco o el campo activo, claro.
define COLOR_MAL = "#8f2f2f"
define COLOR_MAL_ACTIVO = "#ffb1a7"
define COLOR_BORDE = "#ffd84a"
define COLOR_FONDO = "#10292e"
define -60 FUENTE_CODIGO = "fuentes/DejaVuSansMono.ttf"

style default:
    color "#fff6e5"
    size 26

style boton is button:
    background Solid("#103c3b")
    hover_background Solid("#21645e")
    insensitive_background Solid("#1b2c30")
    selected_background Solid("#a6ead5")
    padding (24, 14)

style boton_text is button_text:
    color "#fff6e5"
    hover_color "#ffffff"
    selected_color "#10292e"
    insensitive_color "#7d8d8f"
    size 24

# Opciones de las tablas y casillas de las encuestas.
style casilla is button:
    background Solid("#173b41")
    hover_background Solid("#316760")
    selected_background Solid("#a6ead5")
    padding (14, 8)

style casilla_text is button_text:
    color "#fff6e5"
    hover_color "#ffffff"
    selected_color "#10292e"
    size 21
    align (0.5, 0.5)
