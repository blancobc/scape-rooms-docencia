define config.rollback_enabled = False
define config.name = "Operación Vaso Doble · Modo escape (biblioteca)"
define config.save_directory = "operacion-vaso-doble-escape-biblioteca"
define build.name = "operacion-vaso-doble-escape-biblioteca"
define config.window_title = "Operación Vaso Doble · Modo escape (biblioteca)"
define encargada = Character("Encargada", color="#a6ead5")

init python:
    gui.init(1280, 720)

image cafeteria = Transform("images/cafeteria.png", xysize=(1280, 720), fit="cover")
image maquina con_vaso = Transform("images/maquina.png", xysize=(1280, 720), fit="cover")
image maquina vacia = Transform("images/maquina-vacia.png", xysize=(1280, 720), fit="cover")

define cambio_vaso = Dissolve(0.2)
image encargada hablando = Transform("images/encargada-neutra.webp", xysize=(660, 610), fit="contain")
image encargada contenta = Transform("images/encargada-contenta.webp", xysize=(660, 610), fit="contain")
image encargada preocupada = Transform("images/encargada-preocupada.webp", xysize=(660, 610), fit="contain")
image encargada llave = Transform("images/encargada-preocupada.webp", xysize=(660, 610), fit="contain")

transform junto_mostrador:
    xalign 0.16
    yalign 1.0

label start:
    $ iniciar_registro()
    call encuesta_confianza("pre")
    $ registro_actual.anotar("inicio_juego")
    call introduccion
    # La cuenta atrás empieza cuando el jugador toma el control, tras la presentación.
    $ registro_actual.cuenta_atras = reloj
    $ reloj.iniciar()
    $ registro_actual.anotar("inicio_reloj")
    show screen reloj_hud
    jump explorar

label introduccion:
    scene fondo_cafeteria with dissolve
    "Son las 07:30. La cafetería de la facultad abre a las 08:00 y todavía no hay nadie en las mesas."
    "Anoche, el técnico instaló una actualización del controlador de la máquina de devolución de vasos y se marchó sin probarla. Desde entonces circula por el grupo de clase el vídeo «Cómo financiar el café de todo el cuatrimestre»: la máquina abona dos euros por cada vaso."
    "Antes del cierre, varios estudiantes estuvieron devolviendo los mismos vasos una y otra vez. El depósito ha amanecido lleno."
    show encargada hablando at junto_mostrador with dissolve
    encargada "Menos mal que llegas. Necesito la máquina en servicio antes de abrir. Como se corra más la voz, hoy nos van a salir caros los cafés."
    show encargada llave at junto_mostrador with dissolve
    "Te entrega la llave del panel técnico."
    $ recoger("llave")
    encargada "Y ya que estás, deja programada la revisión semanal para mañana. Te he dejado los detalles en el mostrador."
    hide encargada with dissolve
    "Tienes media hora. Explora la cafetería, encuentra lo que necesitas y deja la máquina en servicio antes de que abran las puertas."
    "Si te atascas, puedes llamar a la encargada, pero cada pista te costará tiempo. Cada código erróneo en un candado, también."
    "Lo que todavía no has mirado tiene una marca que destella. Si no encuentras algo, pulsa «Ver zonas» o la tecla Z."
    return
