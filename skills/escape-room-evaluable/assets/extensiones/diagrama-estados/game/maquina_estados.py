"""Simulador mínimo de máquinas de estados UML para el banco de pruebas.

Una transición es un diccionario con:
    id, origen, destino,
    evento: "llamada", "after", "at", "when" o "completion" (sin evento: se dispara
        al entrar en el estado de origen),
    nombre: nombre de la operación (solo en "llamada"), p. ej. "abrirPuerta",
    argumento: texto entre paréntesis de la llamada, p. ej. "codigo" (opcional),
    parametro: segundos de after, instante de at (segundos desde las 00:00 del
        primer día) o condición de when: "variable" o "not variable",
    guarda: (variable, operador, valor) o None,
    accion: (nombre, valor, texto) o None.

Un caso del banco de pruebas es un diccionario con:
    nombre, eventos: lista de (t, tipo, nombre, datos) con tipo "llamada" o "cambio",
    inicio: instante en que la máquina entra en el estado inicial (por defecto, 0),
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
    """Segundos desde las 00:00 del primer día -> "07:35", "07:12:06" o "mañana 08:00"."""
    dia, resto = divmod(int(instante), 86400)
    texto = "%02d:%02d" % (resto // 3600, resto % 3600 // 60)
    if resto % 60:
        texto += ":%02d" % (resto % 60)
    return ("mañana " + texto) if dia == 1 else texto


def texto_guarda(guarda):
    if guarda is None:
        return ""
    variable, operador, valor = guarda
    if valor is True and operador == "==":
        return "[%s]" % variable
    return "[%s %s %s]" % (variable, SIMBOLOS.get(operador, operador), numero(valor))


def texto_evento(t):
    evento = t["evento"]
    if evento == "after":
        return "after(%s)" % duracion(t["parametro"])
    if evento == "at":
        return "at(%s)" % hora(t["parametro"])
    if evento == "when":
        return "when(%s)" % t["parametro"]
    if evento == "completion":
        return ""
    return "%s(%s)" % (t["nombre"], t.get("argumento") or "")


def etiqueta(t, lineas=2):
    """Texto de una transición: «evento [guarda] / acción»."""
    cabecera = texto_evento(t)
    if t.get("guarda"):
        cabecera += " " + texto_guarda(t["guarda"])
    if not t.get("accion"):
        return cabecera
    accion = "/ " + t["accion"][2]
    if not cabecera:
        return accion
    return cabecera + ("\n" if lineas == 2 else " ") + accion


def cumple_guarda(guarda, variables):
    if guarda is None:
        return True
    variable, operador, valor = guarda
    actual = variables.get(variable)
    if actual is None:
        return False
    return OPERADORES[operador](actual, valor)


def condicion(texto, variables):
    if texto.startswith("not "):
        return not variables.get(texto[4:].strip())
    return bool(variables.get(texto))


def simular(transiciones, inicial, eventos, fin=None, variables=None, inicio=0.0):
    variables = dict(variables or {})
    resultado = dict(traza=[], acciones=[], conflictos=[], ignorados=[], estado_final=inicial, bucle=False)
    estado = [inicial, inicio]  # estado actual e instante de entrada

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
            resultado["conflictos"].append((instante, motivo, [texto_guarda(t.get("guarda")) or texto_evento(t) for t in opciones]))
        return opciones[0] if opciones else None

    def proxima_temporal(hasta):
        mejor = None
        for t in transiciones:
            if t["origen"] != estado[0] or t["evento"] not in ("after", "at", "completion"):
                continue
            if t["evento"] == "at":
                momento = t["parametro"]
            else:
                momento = estado[1] + (t["parametro"] if t["evento"] == "after" else 0)
            if momento < estado[1] or momento > hasta:
                continue
            if mejor is None or momento < mejor[0]:
                mejor = (momento, t)
        return mejor

    ordenados = sorted(eventos, key=lambda e: e[0])
    limite = fin if fin is not None else (ordenados[-1][0] if ordenados else inicio)
    disparos = 0
    for instante, tipo, nombre, datos in ordenados + [(limite, "fin", None, None)]:
        while True:
            if disparos >= MAX_DISPAROS:
                resultado["bucle"] = True
                break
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
            # when(c) se dispara cuando su condición pasa de falsa a verdadera.
            antes = {t["id"]: condicion(t["parametro"], variables) for t in transiciones if t["evento"] == "when"}
            variables[nombre] = datos
            elegida = elegir(candidatas(lambda t: t["evento"] == "when" and not antes[t["id"]]
                                        and condicion(t["parametro"], variables)), instante, "when")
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


def total(resultado, accion):
    """Suma de los valores con los que se ha ejecutado una acción."""
    return sum(valor or 0 for _t, nombre, valor in resultado["acciones"] if nombre == accion)


def comprobar(caso, resultado, frases=None):
    """Devuelve (correcto, motivo). El motivo explica la primera discrepancia.
    `frases` es {acción: texto con {obtenido} y {esperado}} para los totales."""
    if resultado["bucle"]:
        return False, "una transición temporal vuelve a su propio estado sin esperar y se repite sin fin"
    if resultado["conflictos"]:
        _t, motivo, textos = resultado["conflictos"][0]
        return False, "con %s se cumplen a la vez %s" % (motivo, " y ".join(textos))
    espera = caso.get("espera", {})
    # total: {nombre de la acción: suma esperada}.
    for accion, esperado in espera.get("total", {}).items():
        obtenido = total(resultado, accion)
        if obtenido != esperado:
            frase = (frases or {}).get(accion) or accion + "() suma {obtenido}; se esperaba {esperado}"
            return False, frase.replace("{obtenido}", numero(obtenido)).replace("{esperado}", numero(esperado))
    # acciones: {nombre: [instantes esperados]}. Se comprueban antes que el estado final
    # porque explican mejor el fallo.
    for nombre, instantes in espera.get("acciones", {}).items():
        obtenidos = [t for t, n, _v in resultado["acciones"] if n == nombre]
        if obtenidos != list(instantes):
            return False, "%s() %s; se esperaba %s" % (nombre, cuando(obtenidos), cuando(instantes))
    if "estado_final" in espera and resultado["estado_final"] != espera["estado_final"]:
        motivo = "termina en «%s»; se esperaba «%s»" % (resultado["estado_final"], espera["estado_final"])
        if resultado["ignorados"]:
            motivo += " (con %s() no se cumple ninguna guarda)" % resultado["ignorados"][0][1]
        return False, motivo
    return True, ""


def cuando(instantes):
    """[] -> "nunca"; [27300] -> "a las 07:35"; [115200] -> "mañana a las 08:00"."""
    if not instantes:
        return "nunca"
    textos = []
    if len(instantes) > 3:
        return "%d veces (la primera %s)" % (len(instantes), cuando(instantes[:1]))
    for t in instantes:
        texto = hora(t)
        textos.append(texto.replace("mañana ", "mañana a las ") if texto.startswith("mañana") else "a las " + texto)
    return ", ".join(textos)


def ejecutar_banco(transiciones, inicial, casos, frases=None):
    """Ejecuta todos los casos. Devuelve una lista de (nombre, correcto, motivo)."""
    salida = []
    for caso in casos:
        resultado = simular(transiciones, inicial, caso["eventos"], caso.get("fin"),
                            caso.get("variables"), caso.get("inicio", 0.0))
        correcto, motivo = comprobar(caso, resultado, frases)
        salida.append((caso["nombre"], correcto, motivo))
    return salida


def aplicar_piezas(transiciones, piezas, respuesta):
    """Diagrama resultante de elegir piezas. piezas: {id de transición: [ranura, …]}, con
    ranura = dict(id, opciones=[(cambios, texto), …]); respuesta: {"transición.ranura": índice}.
    Las piezas guarda_operador y guarda_valor cambian esa parte de la guarda."""
    salida = []
    for base in transiciones:
        t = dict(base)
        for ranura in piezas.get(t["id"], ()):
            t.update(ranura["opciones"][respuesta["%s.%s" % (t["id"], ranura["id"])]][0])
        if "guarda_operador" in t or "guarda_valor" in t:
            variable, operador, valor = t["guarda"]
            t["guarda"] = (variable, t.pop("guarda_operador", operador), t.pop("guarda_valor", valor))
        salida.append(t)
    return salida
