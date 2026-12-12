## codigo.rpy — muestra fragmentos de código (o fórmulas) en un panel sobre la escena
## Uso:
##   define COD_EJEMPLO = """public synchronized void reservar() {
##       ...
##   }"""
##   show screen codigo(COD_EJEMPLO)
##   s "Fíjate en esta línea..."
##   hide screen codigo
## El texto se muestra tal cual: no hace falta escapar llaves ni corchetes.
##
## Si se hace una pregunta (call pregunta) con el código a la vista, el panel pasa
## a la IZQUIERDA y las opciones se muestran a la DERECHA (screen choice_codigo),
## para que el alumno lea el código mientras elige sin que se tapen.

default codigo_lado = "centro"

init python:
    def escapar_texto(t):
        return t.replace("{", "{{")

screen codigo(texto, titulo=None):
    zorder 10
    frame:
        if codigo_lado == "izquierda":
            xpos 30
            ypos 30
            xmaximum 1000
        else:
            xalign 0.5
            ypos 40
            xmaximum 1600
        background Solid("#1e1e2eee")
        xpadding 36
        ypadding 26
        vbox:
            spacing 10
            if titulo:
                text titulo size 24 color "#9ccfd8" substitute False
            text escapar_texto(texto) size (25 if codigo_lado == "izquierda" else 28) color "#e8e8e8" substitute False

## Opciones de una pregunta cuando hay código en pantalla: columna a la derecha
screen choice_codigo(items):
    style_prefix "choice"
    zorder 20
    vbox:
        xalign 0.98
        ypos 30
        yanchor 0.0          # el estilo choice_vbox centra en vertical: aquí se ancla arriba
        xsize 840
        spacing 14
        for i in items:
            textbutton i.caption action i.action xsize 840 text_xalign 0.0 text_text_align 0.0 text_layout "subtitle"
