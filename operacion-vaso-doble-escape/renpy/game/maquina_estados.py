"""Simulador mínimo de máquinas de estados UML para el banco de pruebas.

Una transición es un diccionario con:
    id, origen, destino,
    evento: "llamada", "after", "at" o "when",
    nombre: nombre de la operación (solo en "llamada"), p. ej. "validarVaso",
    argumento: texto entre paréntesis de la llamada, p. ej. "altura" (opcional),
    parametro: segundos de after, instante de at (segundos desde las 00:00 del
        primer día) o nombre de la variable booleana de when,
    guarda: (variable, operador, valor) o None,
    accion: (nombre, valor, texto) o None.

Un caso del banco de pruebas es un diccionario con:
    nombre, eventos: lista de (t, tipo, nombre, datos) con tipo "llamada" o "cambio",
    fin: instante en que termina la simulación (por defecto, el último evento),
    variables: valores iniciales, espera: comprobaciones (ver comprobar()).

El módulo no depende de Ren'Py para poder probarlo por separado.
"""

OPERADORES = {
    ">": lambda a, b: a > b,
    ">=": lambda a, b: a >= b,
    "<": lambda a, b: a < b,
    "<=": lambda a, b: a <= b,
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
}
SIMBOLOS = {">=": "≥", "<=": "≤", "!=": "≠", "==": "="}
MAX_DISPAROS = 200


def numero(valor):
    """8 -> "8", 7.9 -> "7,9"."""
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    return str(valor).replace(".", ",")


def duracion(segundos):
    if segundos >= 3600 and segundos % 3600 == 0:
        return "%d h" % (segundos // 3600)
    if segundos >= 60 and segundos % 60 == 0:
        return "%d min" % (segundos // 60)
    return "%s s" % numero(segundos)


def hora(instante):
    """Segundos desde las 00:00 del primer día -> "07:35" o "mañana 08:00"."""
    dia, resto = divmod(int(instante), 86400)
    texto = "%02d:%02d" % (resto // 3600, resto % 3600 // 60)
    return ("mañana " + texto) if dia == 1 else texto


def texto_guarda(guarda):
    if guarda is None:
        return ""
    variable, operador, valor = guarda
    return "[%s %s %s]" % (variable, SIMBOLOS.get(operador, operador), numero(valor))


def texto_evento(t):
    evento = t["evento"]
    if evento == "after":
        return "after(%s)" % duracion(t["parametro"])
    if evento == "at":
        return "at(%s)" % hora(t["parametro"])
    if evento == "when":
        return "when(%s)" % t["parametro"]
    return "%s(%s)" % (t["nombre"], t.get("argumento") or "")


def etiqueta(t, lineas=2):
    """Texto de una transición: «evento [guarda] / acción»."""
    cabecera = texto_evento(t)
    if t.get("guarda"):
        cabecera += " " + texto_guarda(t["guarda"])
    if not t.get("accion"):
        return cabecera
    accion = "/ " + t["accion"][2]
    return cabecera + ("\n" if lineas == 2 else " ") + accion


def cumple_guarda(guarda, variables):
    if guarda is None:
        return True
    variable, operador, valor = guarda
    actual = variables.get(variable)
    if actual is None:
        return False
    return OPERADORES[operador](actual, valor)


def simular(transiciones, inicial, eventos, fin=None, variables=None):
    variables = dict(variables or {})
    resultado = dict(traza=[], acciones=[], conflictos=[], ignorados=[], estado_final=inicial)
    estado = [inicial, 0.0]  # estado actual e instante de entrada

    def disparar(transicion, instante):
        resultado["traza"].append((instante, transicion["id"], transicion["origen"], transicion["destino"]))
        if transicion.get("accion"):
            nombre, valor, _texto = transicion["accion"]
            resultado["acciones"].append((instante, nombre, valor))
        estado[0], estado[1] = transicion["destino"], instante

    def candidatas(filtro):
        return [t for t in transiciones if t["origen"] == estado[0] and filtro(t) and cumple_guarda(t.get("guarda"), variables)]

    def elegir(opciones, instante, motivo):
        if len(opciones) > 1:
            resultado["conflictos"].append((instante, motivo, [t["id"] for t in opciones]))
        return opciones[0] if opciones else None

    def proxima_temporal(hasta):
        mejor = None
        for t in transiciones:
            if t["origen"] != estado[0] or t["evento"] not in ("after", "at"):
                continue
            momento = estado[1] + t["parametro"] if t["evento"] == "after" else t["parametro"]
            if momento < estado[1] or momento > hasta:
                continue
            if mejor is None or momento < mejor[0]:
                mejor = (momento, t)
        return mejor

    ordenados = sorted(eventos, key=lambda e: e[0])
    limite = fin if fin is not None else (ordenados[-1][0] if ordenados else 0.0)
    disparos = 0
    for instante, tipo, nombre, datos in ordenados + [(limite, "fin", None, None)]:
        while disparos < MAX_DISPAROS:
            siguiente = proxima_temporal(instante)
            if siguiente is None:
                break
            if not cumple_guarda(siguiente[1].get("guarda"), variables):
                break
            disparar(siguiente[1], siguiente[0])
            disparos += 1
        if tipo == "fin":
            break
        if tipo == "cambio":
            anterior = variables.get(nombre)
            variables[nombre] = datos
            if not anterior and datos:
                elegida = elegir(candidatas(lambda t: t["evento"] == "when" and t["parametro"] == nombre), instante, "when(%s)" % nombre)
                if elegida:
                    disparar(elegida, instante)
        else:
            variables.update(datos or {})
            elegida = elegir(candidatas(lambda t: t["evento"] == "llamada" and t["nombre"] == nombre), instante, nombre + "()")
            if elegida:
                disparar(elegida, instante)
            else:
                resultado["ignorados"].append((instante, nombre))
        disparos += 1
    resultado["estado_final"] = estado[0]
    resultado["variables"] = variables
    return resultado


def abonado(resultado):
    return sum(valor for _t, nombre, valor in resultado["acciones"] if nombre == "abonar")


def comprobar(caso, resultado):
    """Devuelve (correcto, motivo). El motivo explica la primera discrepancia."""
    if resultado["conflictos"]:
        _t, motivo, ids = resultado["conflictos"][0]
        return False, "con %s se cumplen a la vez varias guardas (%s)" % (motivo, ", ".join(ids))
    espera = caso.get("espera", {})
    if "abonado" in espera:
        obtenido = abonado(resultado)
        if obtenido != espera["abonado"]:
            return False, "se abonan %s €; se esperaba %s €" % (numero(obtenido), numero(espera["abonado"]))
    if "estado_final" in espera and resultado["estado_final"] != espera["estado_final"]:
        return False, "termina en «%s»; se esperaba «%s»" % (resultado["estado_final"], espera["estado_final"])
    if "acciones" in espera:
        nombres = {n for n, _t in espera["acciones"]}
        obtenidas = [(n, t) for t, n, _v in resultado["acciones"] if n in nombres]
        if obtenidas != list(espera["acciones"]):
            return False, "acciones obtenidas: %s; se esperaba: %s" % (
                describir_acciones(obtenidas), describir_acciones(espera["acciones"]))
    return True, ""


def describir_acciones(acciones):
    if not acciones:
        return "ninguna"
    def cuando(t):
        texto = hora(t)
        return texto.replace("mañana ", "mañana a las ") if texto.startswith("mañana") else "a las " + texto
    return ", ".join("%s() %s" % (n, cuando(t)) for n, t in acciones)


def ejecutar_banco(transiciones, inicial, casos):
    """Ejecuta todos los casos. Devuelve una lista de (nombre, correcto, motivo)."""
    salida = []
    for caso in casos:
        resultado = simular(transiciones, inicial, caso["eventos"], caso.get("fin"), caso.get("variables"))
        correcto, motivo = comprobar(caso, resultado)
        salida.append((caso["nombre"], correcto, motivo))
    return salida
