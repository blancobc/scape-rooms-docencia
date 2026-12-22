"""Corrección de los pasos de un reto. Independiente de Ren'Py.

Cada tipo de reto se registra con una función que normaliza la respuesta del
jugador. La comparación con las soluciones y los errores previstos es común.
Una extensión puede registrar en su lugar una función `corregir` propia.
"""
import re
import unicodedata
from decimal import Decimal, InvalidOperation

from marcas import sin_marcas

TIPOS = {}

# 1.500 o 12.000,5: en español el punto separa los miles. 0.125 y 2.5 no encajan.
MILES = re.compile(r"[+-]?[1-9]\d{0,2}(\.\d{3})+(,\d*)?")


class RespuestaNoValida(ValueError):
    """La respuesta está incompleta o mal escrita: se avisa y no cuenta como intento."""


def registrar(nombre, normalizar=None, corregir=None, a_texto=None, legible=None, explicar=None):
    """normalizar(paso, respuesta) -> {campo: valor} con valores comparables.
    corregir(paso, respuesta) -> (correcta, error_tipo, opcion, respuesta_texto).
    legible(paso, respuesta) -> la respuesta como la lee el jugador, en una o varias líneas.
    explicar(paso, respuesta) -> la explicación del resumen, si no sale de `explicaciones`."""
    TIPOS[nombre] = dict(normalizar=normalizar, corregir=corregir, a_texto=a_texto, legible=legible, explicar=explicar)


# Normalización de lo escrito

def leer_numero(texto):
    limpio = str(texto).strip().replace("\u2212", "-").replace(" ", "")
    if MILES.fullmatch(limpio):
        raise RespuestaNoValida("Usa la coma para los decimales y no separes los miles.")
    limpio = limpio.replace(",", ".")
    if not re.fullmatch(r"[+-]?(\d+(\.\d*)?|\.\d+)", limpio):
        raise RespuestaNoValida("Escribe un número.")
    try:
        valor = Decimal(limpio)
    except InvalidOperation:
        raise RespuestaNoValida("Escribe un número.")
    if valor == 0:
        return "0"
    fijo = format(valor, "f")
    return fijo.rstrip("0").rstrip(".") if "." in fijo else fijo


def leer_hora(texto):
    partes = re.fullmatch(r"(\d{1,2})[:.](\d{2})(?:[:.](\d{2}))?", str(texto).strip())
    if not partes:
        raise RespuestaNoValida("Escribe una hora, como 9:05.")
    horas, minutos, segundos = int(partes[1]), int(partes[2]), int(partes[3] or 0)
    if horas > 23 or minutos > 59 or segundos > 59:
        raise RespuestaNoValida("Esa hora no existe.")
    return "%02d:%02d:%02d" % (horas, minutos, segundos)


def leer_texto(texto, estricto=False):
    limpio = " ".join(str(texto).split())
    if not limpio:
        raise RespuestaNoValida("Completa la respuesta.")
    if estricto:
        return limpio
    # Ni mayúsculas ni tildes cuentan, salvo que el campo sea `estricto`.
    sin_marcas = unicodedata.normalize("NFKD", limpio)
    return "".join(c for c in sin_marcas if not unicodedata.combining(c)).casefold()


def normalizar_campo(campo, valor):
    if not str(valor).strip():
        raise RespuestaNoValida("Completa la respuesta.")
    formato = campo.get("formato", "texto")
    if formato == "numero":
        return leer_numero(valor)
    if formato == "hora":
        return leer_hora(valor)
    return leer_texto(valor, campo.get("estricto", False))


def normalizar_escribir(paso, respuesta):
    return {c["id"]: normalizar_campo(c, respuesta.get(c["id"], "")) for c in paso["campos"]}


def texto_escribir(paso, respuesta):
    partes = []
    for campo in paso["campos"]:
        valor = str(respuesta.get(campo["id"], "")).strip()
        partes.append(valor if len(paso["campos"]) == 1 else "%s: %s" % (sin_marcas(campo.get("etiqueta") or campo["id"]), valor))
    return " | ".join(partes)


def normalizar_tabla(paso, respuesta):
    if any(not respuesta.get(f["id"]) for f in paso["filas"]):
        raise RespuestaNoValida("Elige una opción en cada fila.")
    return {f["id"]: respuesta[f["id"]] for f in paso["filas"]}


def texto_tabla(paso, respuesta):
    return " | ".join("%s: %s" % (f["texto"], respuesta[f["id"]]) for f in paso["filas"])


def normalizar_completar(paso, respuesta):
    # Una pieza vacía es una respuesta: significa que ahí no va nada.
    if any(respuesta.get(h["id"]) is None for h in paso["huecos"]):
        raise RespuestaNoValida("Completa todos los huecos.")
    return {h["id"]: respuesta[h["id"]] for h in paso["huecos"]}


def texto_completar(paso, respuesta):
    return " | ".join("%s: %s" % (h["id"], respuesta[h["id"]] or "nada") for h in paso["huecos"])


def normalizar_ordenar(paso, respuesta):
    """La respuesta es {puesto: elemento}; el valor comparable, {elemento: puesto}."""
    puestos = range(1, len(paso["elementos"]) + 1)
    if any(not respuesta.get(n) for n in puestos):
        raise RespuestaNoValida("Coloca todos los elementos.")
    return {respuesta[n]: n for n in puestos}


def texto_ordenar(paso, respuesta):
    textos = {e["id"]: e["texto"] for e in paso["elementos"]}
    return " | ".join("%d. %s" % (n, textos[respuesta[n]]) for n in range(1, len(textos) + 1))


def normalizar_senalar(paso, respuesta):
    """`marca` es línea, celda o zona, según el material."""
    if not respuesta.get(paso["marca"]):
        raise RespuestaNoValida("Pulsa antes en el material.")
    return {paso["marca"]: respuesta[paso["marca"]]}


def texto_senalar(paso, respuesta):
    return next(p["texto"] for p in paso["pulsables"] if p["id"] == respuesta[paso["marca"]])


# Las respuestas como las lee el jugador: en la solución de un paso y en el resumen final.

def legible_escribir(paso, respuesta):
    lineas = []
    for campo in paso["campos"]:
        valor = str(respuesta.get(campo["id"], "")).strip()
        lineas.append(" ".join(t for t in (sin_marcas(campo["etiqueta"]) + ":" if campo.get("etiqueta") else "", valor, sin_marcas(campo.get("unidad", ""))) if t))
    return "\n".join(lineas)


def legible_tabla(paso, respuesta):
    return "\n".join("%s → %s" % (f["texto"], respuesta[f["id"]]) for f in paso["filas"])


def legible_completar(paso, respuesta):
    """La plantilla ya rellena. Con una imagen, la pantalla la dibuja; esto es solo su texto."""
    if paso.get("imagen"):
        return "\n".join("%s: %s" % (h["id"], respuesta[h["id"]] or "nada") for h in paso["huecos"])
    return "\n".join("".join(respuesta[valor] if clase == "hueco" else valor for palabra in linea for clase, valor in palabra).rstrip()
                     for linea in paso["plantilla"])


def legible_ordenar(paso, respuesta):
    textos = {e["id"]: e["texto"] for e in paso["elementos"]}
    return "\n".join("%d. %s" % (n, textos[respuesta[n]]) for n in range(1, len(textos) + 1))


registrar("escribir", normalizar=normalizar_escribir, a_texto=texto_escribir, legible=legible_escribir)
registrar("tabla", normalizar=normalizar_tabla, a_texto=texto_tabla, legible=legible_tabla)
registrar("completar", normalizar=normalizar_completar, a_texto=texto_completar, legible=legible_completar)
registrar("ordenar", normalizar=normalizar_ordenar, a_texto=texto_ordenar, legible=legible_ordenar)
registrar("senalar", normalizar=normalizar_senalar, a_texto=texto_senalar, legible=texto_senalar)


# Corrección común

def cumple_relacion(relacion, valores):
    """[elemento, operación, puesto u otro elemento]. `<` es «va antes que»."""
    elemento, operacion, otro = relacion
    if operacion == "<":
        return valores[elemento] < valores[otro]
    return (valores[elemento] == otro) == (operacion == "=")


def coincide(condicion, valores):
    """Todas las claves de la condición tienen el valor indicado; las demás no importan.
    En `ordenar`, un error es una lista de relaciones y se tienen que cumplir todas."""
    if isinstance(condicion, list):
        return all(cumple_relacion(r, valores) for r in condicion)
    return all(valores.get(k) == v for k, v in condicion.items())


def clasificar(paso, valores):
    """Devuelve (correcta, error_tipo). Los errores se miran en orden: vale el primero que coincide."""
    if any(coincide(c, valores) for c in paso["correctas"]):
        return True, ""
    for error in paso.get("errores", ()):
        if coincide(error["cuando"], valores):
            return False, error["error"]
    return False, "otro"


def corregir(paso, respuesta):
    """Corrige un paso. Lanza RespuestaNoValida si la respuesta está sin terminar."""
    tipo = TIPOS[paso["tipo"]]
    if tipo["corregir"]:
        correcta, error, opcion, texto = tipo["corregir"](paso, respuesta)
    else:
        valores = tipo["normalizar"](paso, respuesta)
        correcta, error = clasificar(paso, valores)
        opcion = ",".join("%s=%s" % par for par in valores.items())
        texto = tipo["a_texto"](paso, respuesta)
        if not paso.get("codigo") and paso["tipo"] != "escribir":
            # En el CSV, el texto sin marcas de código.
            opcion, texto = sin_marcas(opcion), sin_marcas(texto)
    return dict(correcta=bool(correcta), error="" if correcta else (error or "otro"), opcion=opcion, texto=texto)


EXPLICACION_OTRO = "No es correcto. Vuelve al material y compruébalo paso a paso."


QUEDA_UNO = "Te queda un intento."
AVISO_REPASO = "No es correcto. " + QUEDA_UNO
AVISO_REPETIDA = "Es la misma respuesta. " + QUEDA_UNO


def explicacion(paso, error):
    textos = paso.get("explicaciones", {})
    return textos.get(error) or textos.get("otro") or EXPLICACION_OTRO


def avisos_de_error(paso, repaso):
    """Todos los que pueden salir al fallar. En repaso no se explica nada hasta el resumen final."""
    if repaso:
        return [AVISO_REPASO, AVISO_REPETIDA]
    return list(dict.fromkeys(explicacion(paso, e) for e in [e["error"] for e in paso["errores"]] + ["otro"]))


def aviso_anterior(aviso, repaso):
    """El mismo aviso cuando la respuesta ya ha cambiado."""
    return "Respuesta anterior: " + ("no es correcta. " + QUEDA_UNO if repaso else aviso)


def legible(paso, respuesta):
    return TIPOS[paso["tipo"]]["legible"](paso, respuesta)


EXPLICACION_RESUMEN = "No es correcto. Compara tu respuesta con la solución."


def explicacion_resumen(paso, respuesta, error):
    """La del resumen final, cuando ya no se puede volver al material."""
    explicar = TIPOS[paso["tipo"]]["explicar"]
    if explicar:
        return explicar(paso, respuesta)
    textos = paso.get("explicaciones", {})
    return textos.get(error) or textos.get("otro") or EXPLICACION_RESUMEN
