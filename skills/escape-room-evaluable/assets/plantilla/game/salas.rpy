# Salas, inventario, reloj, cuaderno y pistas.

init -10 python:
    def fondo_de(sala):
        """Imagen de la sala con las capas que tocan en este momento."""
        hijos = [Transform("images/" + partida.datos_sala(sala)["archivo"], xysize=(1280, 720), fit="cover")]
        for capa in partida.capas(sala):
            hijos.append(Transform("images/" + capa["archivo"], xysize=(capa["ancho"], capa["alto"]),
                                   xpos=capa["x"], ypos=capa["y"]))
        return Fixed(*hijos, xysize=(1280, 720))

    def imagen_objeto(objeto, lado):
        return Transform("images/" + JUEGO["objetos"][objeto]["archivo"], xysize=(lado, lado), fit="contain")

    def hud_reloj(st, at):
        if reloj is None or not reloj.activo:
            return Null(), 1.0
        comprobar_reloj()
        restante = reloj.restante()
        rotulo = AJUSTES["rotulo_prorroga"] if restante <= 0 else AJUSTES["rotulo_reloj"]
        color = "#ff8f80" if restante <= 0 else ("#ffcd9a" if restante <= 300 else "#fff6e5")
        texto = "{size=13}" + tx(rotulo) + "{/size}\n" + reloj.texto()
        return Text(texto, color=color, size=32, textalign=0.5), 0.2

    def hud_penalizacion(st, at):
        ultima = reloj.ultima_penalizacion if reloj is not None else None
        if ultima and reloj.segundos_desde(ultima[1]) < 2.5:
            return Text(reloj.formato_penalizacion(ultima[0]), size=28, color="#ff8f80", bold=True,
                        outlines=[(2, "#071e22", 0, 0)]), 0.1
        return Null(), 0.2

    def aviso_agotado_activo():
        return reloj is not None and reloj.instante_agotado is not None and reloj.segundos_desde(reloj.instante_agotado) < 8

    def hud_agotado(st, at):
        if not aviso_agotado_activo():
            return Null(), 0.2
        texto = Text(tx(AJUSTES["aviso_agotado"]), size=24, color="#ff8f80", textalign=0.5, xmaximum=880)
        interior = Window(texto, style="empty", background=Solid("#071e22"), padding=(18, 6))
        return Window(interior, style="empty", background=Solid("#ff8f80"), padding=(2, 2)), 0.2

    def bajo_el_aviso(trans, st, at):
        """El aviso del inventario baja mientras se ve el de fin del tiempo."""
        trans.yoffset = 52 if aviso_agotado_activo() else 0
        return 0.05

    def contorno(ancho, alto, grosor=3, color="#ffcd9a"):
        """Marco que se dibuja sobre una zona al pasar el ratón."""
        return Fixed(
            Transform(Solid(color), xsize=ancho, ysize=grosor),
            Transform(Solid(color), xsize=ancho, ysize=grosor, ypos=alto - grosor),
            Transform(Solid(color), xsize=grosor, ysize=alto),
            Transform(Solid(color), xsize=grosor, ysize=alto, xpos=ancho - grosor),
            xysize=(ancho, alto),
        )

    def nombre_destino(sala):
        """El nombre que va debajo de la flecha, sobre fondo oscuro."""
        texto = Text(tx(JUEGO["salas"][sala]["nombre"]), size=18, color="#ffffff", layout="nobreak")
        return Window(texto, style="empty", background=Solid("#071e22"), padding=(10, 4))

    def sitio_destino(zona, sala):
        """(x, y, ancho, alto) del nombre: centrado bajo la flecha, sin salirse de la pantalla ni
        pisar la franja de abajo, donde van el botón de volver y la ayuda."""
        texto = Text(tx(JUEGO["salas"][sala]["nombre"]), size=18, layout="nobreak").size()
        ancho, alto = int(texto[0] + 0.999) + 20, int(texto[1] + 0.999) + 8
        centro_x, centro_y = zona["x"] + zona["ancho"] // 2, zona["y"] + zona["alto"] // 2
        x = max(8, min(1272 - ancho, centro_x - ancho // 2))
        y = centro_y + 30
        return x, (y if y + alto <= 640 else centro_y - 30 - alto), ancho, alto

    def sobresale(zona, sitio):
        """El nombre se sale de su zona: esa parte también tiene que responder."""
        x, y, ancho, alto = sitio
        return x < zona["x"] or y < zona["y"] or x + ancho > zona["x"] + zona["ancho"] or y + alto > zona["y"] + zona["alto"]

    def alternar_zonas():
        store.mostrar_zonas = not mostrar_zonas
        anotar_evento("ver_zonas", opcion=int(mostrar_zonas))

    def coste_pistas():
        costes = AJUSTES["coste_pista_s"]
        if AJUSTES["limite_s"] is None or not any(costes):
            return ""
        if partida.repaso:
            coste = costes[estado_partida.PISTA_REPASO - 1]
            return "Hay una pista por reto" + (" y cuesta " + segundos_en_palabras(coste) if coste else "") + "."
        return "Cada pista cuesta tiempo: " + ", ".join(segundos_en_palabras(c) for c in costes) + ", según el nivel."

image hud_reloj = DynamicDisplayable(hud_reloj)
image hud_penalizacion = DynamicDisplayable(hud_penalizacion)
image hud_agotado = DynamicDisplayable(hud_agotado)
image marca_zona = Transform("images/marca-zona.png", xysize=(72, 72), fit="contain")
image flecha_zona = Transform("images/flecha-zona.png", xysize=(72, 72), fit="contain")

transform quieta:
    anchor (0.5, 0.5)

transform latido:
    anchor (0.5, 0.5)
    alpha 0.7
    zoom 0.9
    block:
        ease 0.8 alpha 1.0 zoom 1.1
        ease 0.8 alpha 0.7 zoom 0.9
        repeat

transform sin_pisar_aviso:
    function bajo_el_aviso

transform aparecer_aviso:
    on show:
        alpha 0.0
        linear 0.25 alpha 1.0
    on hide:
        linear 0.5 alpha 0.0

# Por debajo de las ventanas emergentes, para no taparlas.
screen notify(message):
    zorder 60
    frame at aparecer_aviso, sin_pisar_aviso:
        xpos 24
        ypos 76
        padding (20, 10)
        background Solid("#103c3bf0")
        text "[message!tq]" size 22
    timer 3.25 action Hide("notify")

screen reloj_hud():
    zorder 90
    frame:
        xalign 1.0
        ypos 0
        xsize 180
        ysize 64
        background Solid("#071e22e6")
        add "hud_reloj" align (0.5, 0.5)
    add "hud_penalizacion" xpos 1262 xanchor 1.0 ypos 72
    add "hud_agotado" xalign 0.5 ypos 72

screen sala(nombre):
    for zona in partida.zonas(nombre):
        $ centro_zona = (zona["x"] + zona["ancho"] // 2, zona["y"] + zona["alto"] // 2)
        # La flecha sustituye a la marca: late mientras hay algo nuevo y después se queda.
        if partida.destino(zona):
            if partida.novedad(zona):
                add "flecha_zona" at latido pos centro_zona
            else:
                add "flecha_zona" at quieta pos centro_zona
        elif partida.novedad(zona):
            add "marca_zona" at latido pos centro_zona
        button:
            id ("zona_" + zona["id"])
            pos (zona["x"], zona["y"])
            xysize (zona["ancho"], zona["alto"])
            background (contorno(zona["ancho"], zona["alto"], 2, COLOR_ACENTO) if mostrar_zonas else None)
            hover_background Solid("#ffcd9a22")
            hover_foreground contorno(zona["ancho"], zona["alto"])
            tooltip zona["etiqueta"]
            action Return(("zona", zona["id"]))
            null

    # Los nombres, por encima de todas las zonas. No reciben pulsaciones: las recibe la zona.
    for zona in partida.zonas(nombre):
        $ destino_zona = partida.destino(zona)
        if destino_zona:
            $ sitio = sitio_destino(zona, destino_zona)
            add nombre_destino(destino_zona) pos (sitio[0], sitio[1])
            if sobresale(zona, sitio):
                button:
                    id ("destino_" + zona["id"])
                    pos (sitio[0], sitio[1])
                    xysize (sitio[2], sitio[3])
                    background None
                    hover_foreground contorno(sitio[2], sitio[3])
                    tooltip zona["etiqueta"]
                    action Return(("zona", zona["id"]))
                    null

    use barra_superior(nombre)

    $ salida = JUEGO["salas"][nombre].get("salida")
    if salida:
        textbutton "← " + tx(salida["etiqueta"]):
            id "salida"
            action Return(("salida", salida["a"]))
            style "boton"
            xpos 24
            yalign 0.97

    $ ayuda = GetTooltip()
    if ayuda:
        frame:
            xalign 0.5
            yalign 0.97
            padding (22, 10)
            background Solid("#071e22e0")
            text tx(ayuda) size 24

    key "z" action Function(alternar_zonas)
    key "game_menu" action Show("pausa")

screen barra_superior(nombre):
    fixed:
        xysize (1280 if not reloj.activo else 1100, 64)
        add Solid("#071e22c8")
        text tx(JUEGO["salas"][nombre]["nombre"]) size 22 color COLOR_ACENTO xpos 24 yalign 0.5 xmaximum 240
        hbox:
            xpos 270
            yalign 0.5
            spacing 6
            for objeto in partida.inventario:
                button:
                    id ("inventario_" + objeto)
                    padding (3, 3)
                    background Solid("#173b41")
                    hover_background Solid("#a6ead5")
                    tooltip JUEGO["objetos"][objeto]["nombre"]
                    action [Function(anotar_evento, "explorar", objeto=objeto, decision="inventario"), Show("examinar", objeto=objeto)]
                    add imagen_objeto(objeto, 52 if len(partida.inventario) <= 5 else 36)
        hbox:
            xalign 1.0
            xoffset -12
            yalign 0.5
            spacing 8
            textbutton "Ver zonas":
                id "ver_zonas"
                action Function(alternar_zonas)
                selected mostrar_zonas
                style "boton"
                text_size 19
                padding (12, 9)
                tooltip "Muestra todo lo que se puede pulsar (tecla Z)"
            textbutton "Cuaderno":
                id "cuaderno"
                action Show("cuaderno")
                style "boton"
                text_size 19
                padding (12, 9)
                tooltip "Lo que has conseguido hasta ahora"
            textbutton AJUSTES["texto_pistas"]:
                id "pedir_ayuda"
                action Show("pistas")
                style "boton"
                text_size 19
                padding (12, 9)

screen examinar(objeto):
    modal True
    zorder 70
    $ datos = JUEGO["objetos"][objeto]
    add Solid("#071e22b8")
    frame:
        align (0.5, 0.5)
        xsize 840
        padding (34, 30)
        background Solid(COLOR_FONDO)
        hbox:
            spacing 30
            add imagen_objeto(objeto, 300)
            vbox:
                xsize 440
                spacing 18
                text "Inventario" color COLOR_ACENTO size 22
                text tx(datos["nombre"]) size 34
                text tx(datos["descripcion"]) size 24
                if datos.get("reto") and datos["reto"] not in partida.retos:
                    textbutton "Estudiar" action [Hide("examinar"), Return(("reto", datos["reto"]))] style "boton"
                elif datos.get("reto"):
                    text ("Ya has superado este reto." if partida.superado(datos["reto"]) else RETO_TERMINADO) size 22 color COLOR_ACENTO
                textbutton "Cerrar" action Hide("examinar") style "boton"
    key "game_menu" action Hide("examinar")

screen cuaderno():
    modal True
    zorder 75
    add Solid("#071e22c8")
    frame:
        align (0.5, 0.5)
        xsize 860
        padding (34, 28)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 14
            xfill True
            text "Cuaderno" size 32
            if not partida.digitos and not partida.notas:
                text "Todavía no has anotado nada. Aquí aparecerán los dígitos y los datos que consigas." size 22
            for apunte in partida.digitos:
                hbox:
                    spacing 18
                    text apunte["digitos"] size 34 color COLOR_ACENTO min_width 70
                    vbox:
                        yalign 0.5
                        text tx(apunte["titulo"]) size 22
                        if apunte["descripcion"]:
                            text tx(apunte["descripcion"]) size 19 color COLOR_ACENTO
            for nota in partida.notas:
                text tx(nota["titulo"]) size 20 color COLOR_ACENTO
                text tx(nota["texto"]) size 22
            textbutton "Cerrar" id "cerrar_cuaderno" action Hide("cuaderno") style "boton" xalign 1.0
    key "game_menu" action Hide("cuaderno")

screen pistas(reto_actual=None):
    modal True
    zorder 80
    $ disponibles = partida.retos_con_pista()
    default elegido = reto_actual or (disponibles or [None])[0]
    add Solid("#071e22c8")
    frame:
        align (0.5, 0.5)
        xsize 1140
        padding (34, 28)
        background Solid(COLOR_FONDO)
        vbox:
            spacing 18
            xfill True
            text AJUSTES["texto_pistas"] size 32
            if coste_pistas():
                text coste_pistas() size 21 color COLOR_ACENTO
            if elegido is None:
                text "No quedan retos pendientes en las salas que conoces." size 24
            else:
                $ lista = JUEGO["retos"][elegido]["pistas"]
                $ vistas = partida.pistas_vistas(elegido)
                $ siguiente = partida.pista_siguiente(elegido)
                hbox:
                    spacing 30
                    vbox:
                        xsize 330
                        spacing 10
                        for reto in disponibles:
                            textbutton tx(JUEGO["retos"][reto]["titulo"]):
                                id ("pista_" + reto)
                                style "boton"
                                text_size 21
                                xfill True
                                selected elegido == reto
                                action SetScreenVariable("elegido", reto)
                    vbox:
                        xsize 700
                        spacing 12
                        if not vistas:
                            text ("Todavía no has pedido la pista de este reto." if partida.repaso else "Todavía no has pedido pistas para este reto.") size 22
                        for nivel in vistas:
                            text ("Pista" if partida.repaso else "Pista %d de %d" % (nivel, len(lista))) size 19 color COLOR_ACENTO
                            text tx(lista[nivel - 1]) size 22
                        if siguiente:
                            $ coste = AJUSTES["coste_pista_s"][siguiente - 1] if reloj.activo else 0
                            textbutton (("Pedir la pista" if partida.repaso else "Pedir pista %d" % siguiente) + (" · −" + segundos_en_palabras(coste) if coste else "")):
                                action Function(pedir_pista, elegido)
                                style "boton"
                                text_size 21
                        else:
                            text ("Ya tienes la pista de este reto." if partida.repaso else "Ya tienes todas las pistas de este reto.") size 21 color COLOR_ACENTO
            textbutton "Cerrar" action Hide("pistas") style "boton" xalign 1.0
    key "game_menu" action Hide("pistas")
