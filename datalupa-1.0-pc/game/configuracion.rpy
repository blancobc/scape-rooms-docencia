## configuracion.rpy — opciones pedagógicas y de evaluación del juego
## (CONCEPTOS se define en historia.rpy; las preguntas de encuesta en encuestas_items.rpy)

## Propósito del juego:
##   "adquisicion" -> explicación antes de preguntar, reintentos con pista
##   "evaluacion"  -> evaluación inicial: un intento, opción "No lo sé", feedback al final
##   "repaso"      -> pregunta primero, dos intentos, explicación si falla
define MODO = "repaso"

define TITULO_JUEGO = "DataLupa: la estafa de las entradas"

## Prefijo de los ficheros CSV (único por juego: minúsculas y _)
define PREFIJO_CSV = "datalupa"

## Pedir un alias al empezar. El CSV ya lleva un identificador aleatorio de partida;
## el alias solo hace falta si el profesorado necesita saber de quién es cada fichero.
define PEDIR_ALIAS = False

## Encuestas (preguntas en encuestas_items.rpy)
define ENCUESTA_PREVIA = True
define ENCUESTA_POSTERIOR = True

## Formato de las escalas: True = tabla (ítems en filas, escala 1-5 en columnas, una
## pantalla por escala); False = una pregunta por pantalla. El CSV es el mismo.
define ENCUESTA_MATRIZ = True
## Filas por pantalla en la tabla (si hay más ítems, se reparten en varias pantallas)
define ITEMS_POR_PAGINA = 5

## Portada (menú principal, en portada.rpy). Usa imágenes ya definidas en imagenes.rpy.
## Fondo: el de la escena más representativa, o "bg portada" si se genera una a medida.
define PORTADA_FONDO = "bg comisaria"
## De 1 a 3 protagonistas, en expresión normal o feliz
define PORTADA_PERSONAJES = ("dani informatico contento", "lucia detective sonrisa_ligera")
## Una frase con la premisa de la historia (de 02_tematica.md)
define PORTADA_SUBTITULO = "Primer día de prácticas en una agencia de detectives de datos: atrapa con MongoDB al estafador de entradas antes del festival."
## Asignatura y curso (vacío para no mostrarlo)
define PORTADA_ETIQUETA = "Bases de Datos Avanzadas · MongoDB"
## Color de acento de la portada (el mismo que la interfaz)
define PORTADA_ACENTO = "#2f6690"

## Mostrar la pantalla de aciertos por concepto antes de la encuesta final
define MOSTRAR_RESULTADOS = True

## Barajar el orden de las opciones de cada pregunta (el CSV guarda la letra original)
define BARAJAR_OPCIONES = True

## Intentos por pregunta en modo repaso
define INTENTOS_REPASO = 2

## Textos de la interfaz de preguntas
define PREFIJO_PREGUNTA = "{b}Pregunta:{/b} "
define TEXTO_NO_SE = "No lo sé"
define MENSAJE_NEUTRO = "¡Anotado! Lo vemos al final."

init -3 python:
    ## Si no hay gui.rpy (proyecto mínimo), fijamos 1920x1080.
    if not renpy.loadable("gui.rpy") and not renpy.loadable("gui.rpyc"):
        config.screen_width = 1920
        config.screen_height = 1080

init 1 python:
    ## Solo si el proyecto no tiene options.rpy propio que ya lo defina.
    if not config.name:
        config.name = TITULO_JUEGO
    if not config.window_title or config.window_title == "A Ren'Py Game":
        config.window_title = TITULO_JUEGO
