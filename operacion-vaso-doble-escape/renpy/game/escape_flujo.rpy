# Bucle de exploración del modo escape y reacciones de cada zona.

init python:
    def anotar_evento(evento, **datos):
        if registro_actual is not None and registro_actual.estado == "en_curso":
            registro_actual.anotar(evento, **datos)

    def recoger(objeto):
        if objeto in inventario:
            return
        inventario.append(objeto)
        anotar_evento("recoger", objeto=objeto)
        renpy.notify("Al inventario: " + OBJETOS[objeto]["nombre"])

    def penalizar(segundos, motivo, **datos):
        reloj.penalizar(segundos)
        anotar_evento("penalizacion", decision=motivo, opcion=segundos, **datos)

    def retos_con_pista():
        pendientes = [n for n in (1, 2, 3, 4) if n not in retos_resueltos]
        if maquina_en_servicio and 5 not in retos_resueltos:
            pendientes.append(5)
        return pendientes

    def pedir_pista(numero):
        nivel = pistas_vistas.get(numero, 0) + 1
        if nivel > 3:
            return
        pistas_vistas[numero] = nivel
        anotar_evento("pista", reto=numero, pista_nivel=nivel)
        penalizar(COSTE_PISTA_S[nivel], "pista", reto=numero, pista_nivel=nivel)

    def girar_digito(digitos, posicion, paso):
        nuevos = list(digitos)
        nuevos[posicion] = (nuevos[posicion] + paso) % 10
        return nuevos

    def codigo_de(digitos):
        return "".join(str(d) for d in digitos)

    def comprobar_reloj():
        if reloj.comprobar_agotado():
            anotar_evento("reloj_agotado")

default final_pendiente = False

label explorar:
    $ sala_mostrada = None
    while True:
        $ comprobar_reloj()
        call mostrar_sala(sala_mostrada != sala_actual)
        $ sala_mostrada = sala_actual
        call screen sala(sala_actual)
        $ tipo, valor = _return
        if tipo == "salida":
            $ anotar_evento("explorar", decision=sala_actual, objeto="salida", opcion=valor)
            $ sala_actual = valor
        elif tipo == "zona":
            $ anotar_evento("explorar", decision=sala_actual, objeto=valor)
            $ zonas_visitadas.add(valor)
            call expression ("zona_" + valor)
        elif tipo == "reto":
            call expression ("reto_%d" % valor)
        if final_pendiente:
            jump final_provisional

label mostrar_sala(transicion=False):
    if sala_actual == "cafeteria":
        hide screen pantalla_maquina
        scene fondo_cafeteria
        show capa_papelera at en_posicion(790, 555)
    elif sala_actual == "maquina":
        if maquina_en_servicio:
            scene fondo_maquina_abierta
            show screen pantalla_maquina("Inserta el vaso")
        else:
            scene fondo_maquina_cerrada
            show screen pantalla_maquina("Fuera de servicio")
    else:
        hide screen pantalla_maquina
        scene fondo_panel
    if transicion:
        with dissolve
    return

# Cafetería

label zona_maquina:
    $ sala_actual = "maquina"
    return

label zona_mostrador:
    show encargada hablando at junto_mostrador with dissolve
    if "nota" not in inventario:
        encargada "La revisión semanal tiene que quedar programada para mañana a las ocho en punto. Te lo he apuntado aquí."
        $ recoger("nota")
        encargada "Que no se ponga a revisar en plena cola, que ya nos conocemos."
    elif maquina_en_servicio:
        encargada "¡Ya devuelve vasos! Mira el depósito, que anoche lo dejaron hasta arriba."
    elif reloj.restante() <= 300:
        encargada "Ya hay gente esperando en la puerta. ¿Cómo lo llevas?"
    else:
        encargada "Si te atascas, llámame. Eso sí, mientras te lo explico, el reloj no se para."
    hide encargada with dissolve
    return

label zona_mesas:
    "Sobre una mesa alguien ha olvidado una servilleta con cuentas a boli: «14 devoluciones × 2 € = 28 €. Café gratis hasta marzo»."
    return

label zona_bandeja:
    if "vasos" in inventario:
        "En la bandeja solo quedan vasos limpios para el desayuno."
    else:
        "En la bandeja, junto a la máquina, hay tres vasos marcados con cinta de colores: 7,9 cm, 8,0 cm y 8,1 cm. Son los vasos de prueba del técnico."
        $ recoger("vasos")
    return

label zona_papelera:
    if "ticket" in inventario:
        "En la papelera solo quedan servilletas y sobres de azúcar."
    else:
        "Entre servilletas y sobres de azúcar asoma una tira de papel larga. Es un ticket de la máquina con el registro de eventos de anoche."
        $ recoger("ticket")
    return

# Frontal de la máquina

label zona_pantalla:
    if maquina_en_servicio:
        "La pantalla muestra «Inserta el vaso». Desde el menú de mantenimiento sigue disponible el registro de la última devolución de anoche."
    else:
        "La pantalla muestra «Fuera de servicio». Desde el menú de mantenimiento se puede consultar el registro de la última devolución de anoche, con la hora de cada evento."
    if 3 not in retos_resueltos:
        call reto_3
    return

label zona_compuerta:
    if maquina_en_servicio:
        "La compuerta está abierta y espera un vaso."
    else:
        "La compuerta está cerrada. Fuera de servicio, la máquina no admite vasos."
    return

label zona_cerradura:
    if "llave" not in inventario:
        "La cerradura del panel técnico. Necesitas una llave."
        return
    if not panel_abierto:
        "Giras la llave de la encargada. El panel lateral se abre y deja a la vista el editor de transiciones, el banco de pruebas y un candado de cuatro dígitos sobre el interruptor de puesta en servicio."
        $ panel_abierto = True
    $ sala_actual = "panel"
    return

label zona_rejilla:
    if not maquina_en_servicio:
        "Por la rejilla se ve el depósito lleno hasta arriba con los vasos de anoche. Junto al sensor de lleno parpadea un piloto rojo."
    elif 5 in retos_resueltos:
        "El depósito está lleno y la máquina lo sabe: la pantalla pide que se vacíe antes de seguir."
    else:
        "Por la rejilla ves el depósito a rebosar. El piloto del sensor de lleno está encendido, pero la pantalla sigue pidiendo vasos."
        call reto_5
    return

# Panel técnico

label zona_editor:
    $ disponibles = retos_en_editor()
    if not disponibles:
        "El editor de transiciones permite componer cada transición con piezas: tipo de evento, parámetro, guarda y acción."
        "Todavía no sabes qué reparar. Estudia primero lo que has encontrado."
        return
    call screen elegir_reto_editor(disponibles)
    if _return is not False:
        call editar_reto(_return)
    return

label zona_banco:
    call screen tablero_banco
    return

label zona_candado:
    if maquina_en_servicio:
        "El candado cuelga abierto. La máquina ya está en servicio."
        return
    if candado_abierto:
        call interruptor
        return
    $ codigo_candado = "0000"
    $ aviso_candado = ""
    while True:
        call screen candado(codigo_candado, aviso_candado)
        if _return is False:
            return
        $ codigo_candado = _return
        $ intentos_candado += 1
        $ acierto = codigo_candado == CODIGO_CANDADO
        $ anotar_evento("candado", opcion=codigo_candado, correcta=int(acierto), intento=intentos_candado)
        if acierto:
            $ candado_abierto = True
            "El candado se abre. Debajo está el interruptor de puesta en servicio."
            call interruptor
            return
        $ penalizar(PENALIZACION_CANDADO_S, "candado")
        $ aviso_candado = "El candado no se abre con " + codigo_candado + ". Pierdes 30 segundos."

# El interruptor solo pone la máquina en servicio si las cuatro reparaciones están en verde.
label interruptor:
    $ pendientes = [n for n in (1, 2, 3, 4) if n not in retos_resueltos]
    $ anotar_evento("candado", decision="interruptor", correcta=int(not pendientes), opcion=",".join(str(n) for n in pendientes))
    if pendientes:
        $ lista_pendientes = ", ".join("«" + RETOS[n] + "»" for n in pendientes)
        "Levantas el interruptor. La máquina arranca, pero el banco de pruebas la detiene en el acto: falla [lista_pendientes]."
        "Cuando todas las reparaciones estén en verde, podrás volver a intentarlo."
        return
    call puesta_en_servicio
    return

label puesta_en_servicio:
    $ maquina_en_servicio = True
    $ sala_actual = "maquina"
    scene fondo_maquina_abierta with dissolve
    show screen pantalla_maquina("En servicio")
    "Levantas el interruptor y la máquina arranca con un pitido. La compuerta se abre."
    "Para probarla, devuelves un vaso de la bandeja. La máquina lo acepta, aunque el depósito ya estaba lleno con los vasos de anoche."
    "Merece la pena mirar el depósito por la rejilla."
    return

# Retos. El 1 está implementado (escape_reto1.rpy); el resto son marcadores hasta el paso 4.

label reto_1:
    if 1 in retos_resueltos:
        "Ya has reparado el abono. El banco de pruebas lo marca en verde."
    elif 1 in diagnosticos:
        "Ya sabes qué falla: la máquina abona en más de una transición. La reparación se hace en el editor del panel técnico."
    else:
        call diagnosticar(1)
    return

label reto_2:
    call reto_provisional(2)
    return

label reto_3:
    call reto_provisional(3)
    return

label reto_4:
    call reto_provisional(4)
    return

label reto_5:
    call reto_provisional(5)
    return

label reto_provisional(numero):
    call screen reto_provisional(numero)
    if _return:
        $ diagnosticos.add(numero)
        $ retos_resueltos.add(numero)
        $ anotar_evento("prueba_resuelto", reto=numero)
        if numero == 5:
            $ final_pendiente = True
    return

# Final provisional: los tres finales y la decisión del ODS llegan en el paso 4.

label final_provisional:
    $ reloj.detener()
    $ tipo_final = "a_tiempo" if reloj.restante() > 0 else "prorroga"
    hide screen reloj_hud
    hide screen pantalla_maquina
    scene fondo_cafeteria with dissolve
    show encargada hablando at junto_mostrador with dissolve
    if tipo_final == "a_tiempo":
        encargada "¡Y antes de las ocho! Un vaso, un euro, y el depósito avisando cuando se llena. Así da gusto abrir."
    else:
        encargada "Hemos abierto con la máquina a medias, pero ya funciona. La cola casi ni se ha enterado."
    $ anotar_evento("final", opcion=tipo_final)
    call screen tarjeta("Final provisional", "Operación Vaso Doble · Modo escape", "Los finales definitivos y la decisión del aviso (ODS 12) llegan en el paso 4.", "Responder encuesta final")
    $ registro_actual.cerrar_reto()
    $ registro_actual.anotar("fin_juego")
    call encuesta_posterior
    $ registro_actual.terminar()
    call screen exportar_registro
    return
