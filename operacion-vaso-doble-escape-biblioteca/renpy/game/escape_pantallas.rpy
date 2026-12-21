# Pantallas del modo escape: salas, inventario, reloj, pistas y candado.

init -10 python:
    def marcador(texto, ancho, alto, fondo="#173b41", borde="#a6ead5", tam=None):
        """Marcador provisional: rectángulo con texto, hasta tener la imagen definitiva."""
        tam = tam or max(14, min(28, ancho // 10))
        return Fixed(
            Solid(borde),
            Transform(Solid(fondo), xpos=2, ypos=2, xsize=ancho - 4, ysize=alto - 4),
            Text(texto, size=tam, color="#fff6e5", xalign=0.5, yalign=0.5,
                 textalign=0.5, xmaximum=ancho - 12, substitute=False),
            xysize=(ancho, alto),
        )

    def imagen_o_marcador(archivo, texto, ancho, alto, **opciones):
        """Usa images/<archivo> si existe; si no, un marcador. Así basta con soltar el PNG."""
        if renpy.loadable("images/" + archivo):
            return Transform("images/" + archivo, xysize=(ancho, alto), fit="contain")
        return marcador(texto, ancho, alto, **opciones)

    def fondo(*archivos, **opciones):
        for archivo in archivos:
            if renpy.loadable("images/" + archivo):
                return Transform("images/" + archivo, xysize=(1280, 720), fit="cover")
        return opciones["alternativa"]

    def marcador_panel():
        hijos = [
            Solid("#0b1d21"),
            Transform(Text("Panel técnico · marcador provisional", size=20, color="#a6ead5"), xpos=60, ypos=76),
        ]
        for _zona, etiqueta, x, y, ancho, alto in ZONAS["panel"]:
            hijos.append(Transform(marcador(etiqueta, ancho, alto, fondo="#12343a"), xpos=x, ypos=y))
        return Fixed(*hijos, xysize=(1280, 720))

    def hud_reloj(st, at):
        if reloj.comprobar_agotado():
            anotar_evento("reloj_agotado")
        restante = reloj.restante()
        if restante <= 0:
            color, rotulo = "#ff8f80", "PRÓRROGA"
        elif restante <= 300:
            color, rotulo = "#ffcd9a", "APERTURA EN"
        else:
            color, rotulo = "#fff6e5", "APERTURA EN"
        texto = "{size=13}" + rotulo + "{/size}\n" + reloj.texto()
        return Text(texto, color=color, size=32, textalign=0.5, substitute=False), 0.2

    def hud_penalizacion(st, at):
        ultima = reloj.ultima_penalizacion
        if ultima and reloj.segundos_desde(ultima[1]) < 2.5:
            return Text(reloj_partida.Reloj.formato_penalizacion(ultima[0]), size=28,
                        color="#ff8f80", bold=True, outlines=[(2, "#071e22", 0, 0)]), 0.1
        return Null(), 0.2

    def aviso_apertura_activo():
        return reloj.instante_agotado is not None and reloj.segundos_desde(reloj.instante_agotado) < 8

    def hud_apertura(st, at):
        if aviso_apertura_activo():
            return Text("08:00 · La facultad ha abierto. Termina la reparación en la prórroga.",
                        size=24, color="#ff8f80"), 0.2
        return Null(), 0.2

    def hud_apertura_fondo(st, at):
        return (Solid("#071e22") if aviso_apertura_activo() else Null()), 0.2

    def hud_apertura_borde(st, at):
        return (Solid("#ff8f80") if aviso_apertura_activo() else Null()), 0.2

image fondo_maquina_cerrada = fondo("sala-maquina-cerrada.webp", alternativa=Solid("#203030"))
image fondo_maquina_abierta = fondo("sala-maquina-abierta.webp", alternativa=Solid("#203030"))
image fondo_panel = fondo("sala-panel-tecnico.webp", alternativa=marcador_panel())
# Capas recortadas de la propia sala: tamaño y posición en catalogo.yaml de la biblioteca.
image capa_papelera = imagen_o_marcador("capa-papelera.webp", "Papelera", 215, 295, fondo="#3a4a4c", tam=16)
image capa_vasos_prueba = imagen_o_marcador("capa-vasos-prueba.webp", "Vasos", 160, 85, fondo="#3a4a4c", tam=14)
# La sala de la biblioteca va sin los objetos de las capas: se montan aquí para que estén en todas las escenas.
# Los vasos de prueba desaparecen cuando el jugador los coge; los blancos siguen en la bandeja.
image fondo_cafeteria = Fixed(fondo("sala-cafeteria.webp", alternativa=Solid("#203030")),
                              ConditionSwitch("'vasos' not in inventario", Transform("capa_vasos_prueba", xpos=1055, ypos=390),
                                              "True", Null()),
                              Transform("capa_papelera", xpos=520, ypos=425), xysize=(1280, 720))

image hud_reloj = DynamicDisplayable(hud_reloj)
image hud_penalizacion = DynamicDisplayable(hud_penalizacion)
image hud_apertura = DynamicDisplayable(hud_apertura)
image hud_apertura_fondo = DynamicDisplayable(hud_apertura_fondo)
image hud_apertura_borde = DynamicDisplayable(hud_apertura_borde)

init 600 python:
    for _id, _datos in OBJETOS.items():
        renpy.image(("icono", _id), imagen_o_marcador("objeto-" + _id + ".webp", _datos["corto"], 52, 52, tam=13))
        renpy.image(("objeto", _id), imagen_o_marcador("objeto-" + _id + ".webp", _datos["nombre"] + "\n(marcador)", 300, 300))

transform en_posicion(x, y):
    xpos x
    ypos y

transform aparecer_aviso:
    on show:
        alpha 0.0
        linear 0.25 alpha 1.0
    on hide:
        linear 0.5 alpha 0.0

screen notify(message):
    zorder 95
    frame at aparecer_aviso:
        xpos 24
        ypos 76
        padding (20, 10)
        background Solid("#103c3bf0")
        text "[message!tq]" size 22
    timer 3.25 action Hide("notify")

# Reloj siempre visible desde el final de la introducción hasta la encuesta final.
screen reloj_hud():
    zorder 90
    frame:
        xalign 1.0
        ypos 0
        xsize 180
        ysize 64
        background Solid("#071e22e6")
        add "hud_reloj" xalign 0.5 yalign 0.5
    add "hud_penalizacion" xpos 1262 xanchor 1.0 ypos 72
    frame:
        xalign 0.5
        ypos 72
        padding (2, 2)
        background "hud_apertura_borde"
        frame:
            padding (18, 6)
            background "hud_apertura_fondo"
            add "hud_apertura"

init python:
    def contorno(ancho, alto, grosor=3, color="#ffcd9a"):
        """Marco que se dibuja sobre una zona al pasar el ratón."""
        return Fixed(
            Transform(Solid(color), xsize=ancho, ysize=grosor),
            Transform(Solid(color), xsize=ancho, ysize=grosor, ypos=alto - grosor),
            Transform(Solid(color), xsize=grosor, ysize=alto),
            Transform(Solid(color), xsize=grosor, ysize=alto, xpos=ancho - grosor),
            xysize=(ancho, alto),
        )

    def zona_con_novedad(zona):
        """Lo no explorado y lo que tiene algo nuevo que hacer lleva una marca que late."""
        if zona == "editor":
            return any(n not in retos_resueltos for n in retos_en_editor())
        if zona == "candado":
            return not maquina_en_servicio and all(n in retos_resueltos for n in (1, 2, 3, 4))
        if zona == "rejilla" and maquina_en_servicio:
            return 5 not in diagnosticos
        return zona not in zonas_visitadas

    def alternar_zonas():
        store.mostrar_zonas = not mostrar_zonas
        anotar_evento("ver_zonas", opcion=int(mostrar_zonas))

image marca_zona = (Transform("images/marca-zona.png", xysize=(72, 72), fit="contain")
                    if renpy.loadable("images/marca-zona.png") else Text("◉", size=40, color="#ffcd9a"))

transform latido:
    anchor (0.5, 0.5)
    alpha 0.7
    zoom 0.9
    block:
        ease 0.8 alpha 1.0 zoom 1.1
        ease 0.8 alpha 0.7 zoom 0.9
        repeat

screen sala(nombre):
    for zona, etiqueta, zx, zy, ancho, alto in ZONAS[nombre]:
        if zona_con_novedad(zona):
            add "marca_zona" at latido pos (zx + ancho // 2, zy + alto // 2)
        button:
            id ("zona_" + zona)
            xpos zx
            ypos zy
            xysize (ancho, alto)
            background (contorno(ancho, alto, 2, "#a6ead5") if mostrar_zonas else None)
            hover_background Solid("#ffcd9a22")
            hover_foreground contorno(ancho, alto)
            tooltip etiqueta
            action Return(("zona", zona))
            null

    use barra_superior(nombre)

    if nombre in SALIDAS:
        textbutton SALIDAS[nombre][1]:
            action Return(("salida", SALIDAS[nombre][0]))
            style "boton"
            xpos 24
            yalign 0.96

    $ ayuda = GetTooltip()
    if ayuda:
        frame:
            xalign 0.5
            yalign 0.96
            padding (22, 10)
            background Solid("#071e22e0")
            text ayuda size 24 substitute False

    key "z" action Function(alternar_zonas)
    key "game_menu" action Show("pausa")

screen barra_superior(nombre):
    fixed:
        xysize (1100, 64)
        add Solid("#071e22c8")
        text NOMBRES_SALA[nombre] size 24 color "#a6ead5" xpos 24 yalign 0.5
        hbox:
            xalign 0.45
            yalign 0.5
            spacing 8
            for objeto in ORDEN_INVENTARIO:
                if objeto in inventario:
                    button:
                        id ("inventario_" + objeto)
                        padding (3, 3)
                        background Solid("#173b41")
                        hover_background Solid("#a6ead5")
                        tooltip OBJETOS[objeto]["nombre"]
                        action [Function(anotar_evento, "explorar", objeto=objeto, decision="inventario"), Show("examinar", objeto=objeto)]
                        add ("icono " + objeto)
                else:
                    add Solid("#ffffff14", xysize=(58, 58))
        hbox:
            xalign 1.0
            xoffset -12
            yalign 0.5
            spacing 10
            textbutton "Ver zonas":
                id "ver_zonas"
                action Function(alternar_zonas)
                selected mostrar_zonas
                style "boton"
                text_size 20
                padding (16, 9)
                selected_background Solid("#a6ead5")
                text_selected_color "#10292e"
                tooltip "Muestra todo lo que se puede pulsar (tecla Z)"
            textbutton "Llamar a la encargada":
                action Show("pistas")
                style "boton"
                text_size 20
                padding (16, 9)

screen examinar(objeto):
    modal True
    zorder 70
    $ datos = OBJETOS[objeto]
    add Solid("#071e22b8")
    frame:
        align (0.5, 0.5)
        xsize 840
        padding (34, 30)
        background Solid("#10292e")
        hbox:
            spacing 30
            add ("objeto " + objeto)
            vbox:
                xsize 440
                spacing 18
                text "Inventario" color "#a6ead5" size 22
                text datos["nombre"] size 34 substitute False
                text datos["descripcion"] size 24 substitute False
                if datos["reto"] and datos["reto"] not in retos_resueltos:
                    textbutton "Estudiar" action [Hide("examinar"), Return(("reto", datos["reto"]))] style "boton"
                elif datos["reto"]:
                    text "Ya has resuelto este reto." size 22 color "#a6ead5"
                textbutton "Cerrar" action Hide("examinar") style "boton"
    key "game_menu" action Hide("examinar")

screen pistas():
    modal True
    zorder 80
    default elegido = (retos_con_pista() or [None])[0]
    add Solid("#071e22c8")
    frame:
        align (0.5, 0.5)
        xsize 1140
        padding (34, 28)
        background Solid("#10292e")
        vbox:
            spacing 18
            text "Llamar a la encargada" size 32
            text "Cada pista cuesta tiempo: 1, 2 o 3 minutos según el nivel." size 21 color "#a6ead5"
            if elegido is None:
                text "No quedan retos pendientes." size 24
            else:
                hbox:
                    spacing 30
                    vbox:
                        xsize 330
                        spacing 10
                        for numero in retos_con_pista():
                            textbutton RETOS[numero]:
                                style "boton"
                                text_size 21
                                xfill True
                                selected elegido == numero
                                selected_background Solid("#a6ead5")
                                text_selected_color "#10292e"
                                action SetScreenVariable("elegido", numero)
                    vbox:
                        xsize 700
                        spacing 12
                        $ vistas = pistas_vistas.get(elegido, 0)
                        if vistas == 0:
                            text "Todavía no has pedido pistas para este reto." size 22
                        for nivel in range(1, vistas + 1):
                            text ("Pista %d de 3" % nivel) size 19 color "#a6ead5"
                            text PISTAS[elegido][nivel - 1] size 22 substitute False
                        if vistas < 3:
                            textbutton ("Pedir pista %d · −%d min" % (vistas + 1, COSTE_PISTA_S[vistas + 1] // 60)):
                                action Function(pedir_pista, elegido)
                                style "boton"
                                text_size 21
                        else:
                            text "Ya tienes todas las pistas de este reto." size 21 color "#a6ead5"
            textbutton "Colgar" action Hide("pistas") style "boton" xalign 1.0
    key "game_menu" action Hide("pistas")

screen candado(codigo, aviso):
    modal True
    default digitos = [int(c) for c in codigo]
    add Solid("#071e22c8")
    frame:
        align (0.5, 0.5)
        xsize 780
        padding (34, 30)
        background Solid("#10292e")
        vbox:
            spacing 18
            text "Candado de puesta en servicio" size 32
            text "En la tapa, alguien ha escrito a rotulador: «€ por vaso · vasos aceptados · segundos de espera · hora de la revisión»." size 22
            hbox:
                xalign 0.5
                spacing 26
                for posicion in range(4):
                    vbox:
                        spacing 6
                        textbutton "▲" id ("subir_%d" % posicion) action SetScreenVariable("digitos", girar_digito(digitos, posicion, 1)) style "boton" xsize 90 text_xalign 0.5
                        frame:
                            xsize 90
                            ysize 90
                            background Solid("#173b41")
                            text str(digitos[posicion]) size 54 align (0.5, 0.5)
                        textbutton "▼" id ("bajar_%d" % posicion) action SetScreenVariable("digitos", girar_digito(digitos, posicion, -1)) style "boton" xsize 90 text_xalign 0.5
            if aviso:
                text aviso size 23 color "#ffb1a7"
            text "Cada código erróneo resta 30 segundos." size 20 color "#a6ead5"
            hbox:
                spacing 16
                textbutton "Probar el código" action Return(codigo_de(digitos)) style "boton"
                textbutton "Cerrar" action Return(False) style "boton"
    key "game_menu" action Show("pausa")
