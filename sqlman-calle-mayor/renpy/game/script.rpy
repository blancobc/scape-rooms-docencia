## script.rpy — punto de entrada y cierre. La historia está en historia.rpy.
##
## Orden de eventos en el CSV:
##   inicio_partida → [alias] → encuesta pre → inicio_juego → retos (conceptos) y
##   respuestas → fin_juego → encuesta post → fin_partida
## tiempo de juego = diferencia entre inicio_juego y fin_juego (sin encuestas).

label start:
    $ iniciar_registro()
    $ resultados = []
    $ conceptos_vistos = set()
    if PEDIR_ALIAS:
        $ alias_alumno = renpy.input("Escribe un alias (no hace falta tu nombre completo):", length=30).strip() or "anonimo"
        $ reg().poner_alias(alias_alumno)
    if ENCUESTA_PREVIA:
        call encuesta_previa
    $ anotar("inicio_juego")
    jump historia

## Todos los finales saltan aquí
label resultados_finales:
    $ cerrar_reto()
    $ anotar("fin_juego")
    if MOSTRAR_RESULTADOS:
        call mostrar_resultados
    if ENCUESTA_POSTERIOR:
        call encuesta_posterior
    $ terminar_registro()
    call screen exportar_registro
    "¡Gracias por jugar!"
    return
