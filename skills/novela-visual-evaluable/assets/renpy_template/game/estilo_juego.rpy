## estilo_juego.rpy — ajustes de legibilidad sobre la interfaz generada por Ren'Py
## "init offset" hace que estos estilos se apliquen DESPUÉS de screens.rpy y gui.rpy.
## Revisado con capturas reales: con el tema claro, los botones de elección quedaban
## casi transparentes y con texto gris encima de las caras de los personajes.

init offset = 10

## Botones de elección (menús y preguntas): fondo sólido oscuro y texto blanco
style choice_button:
    background Solid("#1d3557e8")
    hover_background Solid("#2a9d8f")
    xpadding 40
    ypadding 14
    xminimum 1000

style choice_button_text:
    idle_color "#ffffff"
    hover_color "#ffffff"
    insensitive_color "#bbbbbb"
    size 30
