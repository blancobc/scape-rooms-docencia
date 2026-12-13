# Datos del modo escape: salas, zonas, objetos, retos y parámetros del reloj.
# Todo lo que se ajusta en el pilotaje está aquí (DISENO.md, secciones 2, 3 y 5).

init -20 python:
    import reloj_partida

# Tiempo límite y penalizaciones (sección 2).
define LIMITE_S = 30 * 60
define COSTE_PISTA_S = {1: 60, 2: 120, 3: 180}
define PENALIZACION_CANDADO_S = 30
# Cada reparación superada (retos 1 a 4) da un dígito del candado.
define DIGITOS = {1: 1, 2: 2, 3: 5, 4: 8}
define DESCRIPCION_DIGITO = {1: "€ por vaso", 2: "vasos aceptados", 3: "segundos de espera", 4: "hora de la revisión"}
define CODIGO_CANDADO = "".join(str(DIGITOS[n]) for n in (1, 2, 3, 4))

define RETOS = {
    1: "Un vaso, dos euros",
    2: "Le falta un milímetro",
    3: "Cinco segundos",
    4: "Revisión programada",
    5: "Todavía cabe uno más",
}

define NOMBRES_SALA = {
    "cafeteria": "Cafetería",
    "maquina": "Máquina de devolución",
    "panel": "Panel técnico",
}

# Zonas clicables en coordenadas de 1280 × 720: (id, etiqueta, x, y, ancho, alto).
# Al sustituir los marcadores por las imágenes definitivas hay que revisar las del panel.
define ZONAS = {
    "cafeteria": (
        ("maquina", "Máquina de devolución", 905, 145, 205, 555),
        ("bandeja", "Bandeja de vasos", 1120, 305, 160, 230),
        ("mostrador", "Mostrador", 0, 250, 370, 250),
        ("mesas", "Mesas", 520, 340, 370, 190),
        ("papelera", "Papelera", 790, 555, 95, 135),
    ),
    "maquina": (
        ("pantalla", "Pantalla", 505, 70, 285, 160),
        ("compuerta", "Compuerta", 445, 250, 390, 400),
        ("cerradura", "Cerradura del panel", 875, 365, 110, 110),
        ("rejilla", "Rejilla del depósito", 1040, 505, 70, 150),
    ),
    "panel": (
        ("editor", "Editor de transiciones", 60, 110, 700, 520),
        ("banco", "Banco de pruebas", 800, 110, 420, 250),
        ("candado", "Candado de puesta en servicio", 800, 400, 420, 230),
    ),
}

# Botón para volver desde cada sala: (destino, etiqueta).
define SALIDAS = {
    "maquina": ("cafeteria", "Volver a la cafetería"),
    "panel": ("maquina", "Cerrar el panel"),
}

# Objetos de inventario (sección 3). "reto" indica el reto que desbloquean.
define OBJETOS = {
    "llave": dict(
        nombre="Llave del panel",
        corto="Llave",
        descripcion="La llave que te ha dado la encargada. Abre el panel técnico del lateral de la máquina.",
        reto=None,
    ),
    "ticket": dict(
        nombre="Ticket de la máquina",
        corto="Ticket",
        descripcion="Una tira larga impresa por la máquina con el registro de eventos de anoche.",
        reto=1,
    ),
    "vasos": dict(
        nombre="Tres vasos de prueba",
        corto="Vasos",
        descripcion="Tres vasos marcados con cinta de colores: 7,9 cm, 8,0 cm y 8,1 cm.",
        reto=2,
    ),
    "nota": dict(
        nombre="Nota de la encargada",
        corto="Nota",
        descripcion="«Revisión semanal: mañana a las 08:00 en punto. Ni antes ni después.»",
        reto=4,
    ),
}
define ORDEN_INVENTARIO = ("llave", "ticket", "vasos", "nota")

# Estado de la partida. Se reinicia en cada Start().
default reloj = reloj_partida.Reloj(LIMITE_S)
default sala_actual = "cafeteria"
default inventario = []
default retos_resueltos = set()
default pistas_vistas = {}
default zonas_visitadas = set()
default panel_abierto = False
default maquina_en_servicio = False
default candado_abierto = False
default intentos_candado = 0
default mostrar_zonas = False
