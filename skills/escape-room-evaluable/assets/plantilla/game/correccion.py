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
    En los tipos que se marcan al fallar, admite además la lista de partes que están mal.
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

# Rodean lo que está mal. No se escriben con el teclado: la pantalla los cambia por una ✗ y un color.
ABRE_MAL, CIERRA_MAL = "\ue000", "\ue001"


def _si_mal(texto, parte, mal):
    return ABRE_MAL + texto + CIERRA_MAL if parte in mal else texto


def legible_escribir(paso, respuesta, mal=()):
    lineas = []
    for campo in paso["campos"]:
        valor = _si_mal(str(respuesta.get(campo["id"], "")).strip(), campo["id"], mal)
        lineas.append(" ".join(t for t in (sin_marcas(campo["etiqueta"]) + ":" if campo.get("etiqueta") else "", valor, sin_marcas(campo.get("unidad", ""))) if t))
    return "\n".join(lineas)


def legible_tabla(paso, respuesta, mal=()):
    return "\n".join("%s → %s" % (f["texto"], _si_mal(respuesta[f["id"]], f["id"], mal)) for f in paso["filas"])


def legible_completar(paso, respuesta, mal=()):
    """La plantilla ya rellena. Con una imagen, la pantalla la dibuja; esto es solo su texto."""
    if paso.get("imagen"):
        return "\n".join("%s: %s" % (h["id"], _si_mal(respuesta[h["id"]] or "nada", h["id"], mal)) for h in paso["huecos"])
    return "\n".join("".join(_si_mal(respuesta[valor], valor, mal) if clase == "hueco" else valor for palabra in linea for clase, valor in palabra).rstrip()
                     for linea in paso["plantilla"])


def legible_ordenar(paso, respuesta, mal=()):
    textos = {e["id"]: e["texto"] for e in paso["elementos"]}
    return "\n".join("%d. %s" % (n, _si_mal(textos[respuesta[n]], respuesta[n], mal)) for n in range(1, len(textos) + 1))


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


def error_previsto(paso, valores):
    """Los errores se miran en orden: vale el primero que coincide. None si no lo hace ninguno."""
    return next((e for e in paso.get("errores", ()) if coincide(e["cuando"], valores)), None)


def clasificar(paso, valores):
    """Devuelve (correcta, error_tipo)."""
    if any(coincide(c, valores) for c in paso["correctas"]):
        return True, ""
    error = error_previsto(paso, valores)
    return False, error["error"] if error else "otro"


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


# Qué se marca al fallar un paso con varias partes, y de cuáles habla el mensaje.

PARTES = dict(escribir="campos", tabla="filas", completar="huecos", ordenar="elementos")


def partes(paso):
    return paso.get(PARTES.get(paso["tipo"]), ())


def se_marca(paso):
    """Con una sola parte ya se sabe cuál está mal. `senalar` y las extensiones no se marcan."""
    return len(partes(paso)) > 1


def marcas_de_fallo(paso, respuesta, repaso=False):
    """Para una respuesta fallada, o None si el paso no se marca:
    mal       -> las partes que están mal, en el orden en que se leen
    foco      -> aquellas de las que habla el mensaje
    borde     -> si hay que distinguir las del foco de las demás
    comienzo  -> las primeras palabras del mensaje
    por_marca -> si el comienzo remite a la marca y no al nombre de la parte"""
    if not se_marca(paso):
        return None
    valores = TIPOS[paso["tipo"]]["normalizar"](paso, respuesta)
    # Si hay varias soluciones, se compara con la que más se parece.
    correcta = max(paso["correctas"], key=lambda c: sum(valores[k] == v for k, v in c.items()))
    mal = [p["id"] for p in partes(paso) if valores[p["id"]] != correcta[p["id"]]]
    error = error_previsto(paso, valores)
    if paso["tipo"] == "ordenar":
        # Mover un elemento descoloca otros: solo se marcan los que nombra el error, o el primero.
        mal.sort(key=valores.get)
        nombrados = {e for relacion in error["cuando"] for e in relacion} if error else ()
        mal = foco = [e for e in mal if e in nombrados] or mal[:1]
    else:
        foco = [i for i in mal if error and i in error["cuando"]] or mal
    if repaso:
        foco = mal
    borde = len(foco) < len(mal)
    inicio = comienzo(paso, foco, borde)
    return dict(mal=mal, foco=foco, borde=borde, comienzo=inicio, por_marca="«" not in inicio)


def comienzo(paso, foco, borde):
    if paso["tipo"] == "ordenar":
        return "En lo marcado: "
    if paso["tipo"] == "completar":
        # Un mismo hueco puede salir varias veces en la plantilla, y se marca en todas.
        veces = [v for linea in paso.get("plantilla", ()) for palabra in linea for clase, v in palabra if clase == "hueco"] or foco
        if sum(v in foco for v in veces) > 1:
            return "En los huecos con borde: " if borde else "En los huecos marcados: "
        return "En el hueco con borde: " if borde else "En el hueco marcado: "
    nombre = nombre_parte(paso, foco[0]) if len(foco) == 1 else ""
    if nombre:
        return "En «%s»: " % nombre
    return "En lo que lleva borde: " if borde else "En lo marcado: "


def nombre_parte(paso, identificador):
    """El texto de la fila o la etiqueta del campo, para citarlo entre comillas."""
    parte = next(p for p in partes(paso) if p["id"] == identificador)
    nombre = parte.get("texto") or parte.get("etiqueta") or ""
    if paso.get("codigo"):
        return "`%s`" % nombre if "`" not in nombre else nombre
    return nombre.strip().rstrip(":").replace("«", "“").replace("»", "”")


def comienzos(paso, error):
    """Los que puede llevar el mensaje de un error previsto, o de `otro` si es None."""
    if not se_marca(paso):
        return [""]
    if paso["tipo"] == "ordenar":
        return ["En lo marcado: "]
    ids = [p["id"] for p in partes(paso)]
    # De un error se habla por sus claves que están mal; sin ninguna, por todo lo que está mal.
    focos = [[i for i in ids if i in error["cuando"] and error["cuando"][i] != c[i]] for c in paso["correctas"]] if error else [[]]
    resultado = [comienzo(paso, foco, borde) for foco in focos if foco for borde in (False, True) if not borde or len(foco) < len(ids)]
    if not all(focos):
        resultado += [comienzo(paso, foco, False) for foco in [[i] for i in ids if error or _falla_sola(paso, i)] + [ids]]
    return list(dict.fromkeys(resultado))


def _falla_sola(paso, identificador):
    """Con todo lo demás bien, hay un valor de esa parte que ningún error prevé."""
    if paso["tipo"] == "escribir":
        return True
    valores = paso["opciones"] if paso["tipo"] == "tabla" else next(h["piezas"] for h in paso["huecos"] if h["id"] == identificador)
    for correcta in paso["correctas"]:
        usadas = [v for k, v in correcta.items() if k != identificador] if paso.get("comunes") and not paso.get("repetir") else ()
        if any(clasificar(paso, {**correcta, identificador: v}) == (False, "otro") for v in valores if v not in usadas):
            return True
    return False


def sigue_marcada(paso, marcas, identificador, respuesta, corregida):
    """La marca de una parte se quita al cambiarla; las demás siguen."""
    if not marcas or corregida is None or identificador not in marcas["mal"]:
        return False
    if paso["tipo"] == "ordenar":
        return any(e == identificador and respuesta.get(n) == e for n, e in corregida.items())
    return respuesta.get(identificador) == corregida.get(identificador)


EXPLICACION_OTRO = "No es correcto. Vuelve al material y compruébalo paso a paso."


QUEDA_UNO = "Te queda un intento."
AVISO_REPASO = "No es correcto. " + QUEDA_UNO
AVISO_REPASO_MARCADO = "Lo marcado no es correcto. " + QUEDA_UNO
AVISO_REPETIDA = "Es la misma respuesta. " + QUEDA_UNO


def explicacion(paso, error):
    textos = paso.get("explicaciones", {})
    return textos.get(error) or textos.get("otro") or EXPLICACION_OTRO


def aviso_de_fallo(paso, error, marcas, repaso):
    """Lo que se lee al fallar. En repaso no se explica nada hasta el resumen final."""
    if repaso:
        return AVISO_REPASO_MARCADO if marcas else AVISO_REPASO
    return (marcas["comienzo"] if marcas else "") + explicacion(paso, error)


def avisos_de_error(paso, repaso):
    """Todos los que pueden salir al fallar, con su comienzo."""
    if repaso:
        return [AVISO_REPASO_MARCADO if se_marca(paso) else AVISO_REPASO, AVISO_REPETIDA]
    return list(dict.fromkeys(c + explicacion(paso, e["error"] if e else "otro")
                              for e in [*paso["errores"], None] for c in comienzos(paso, e)))


def aviso_sin_marca(paso, marcas, aviso, respuesta, corregida):
    """El aviso sin su comienzo, si ya no se ve ninguna de las marcas a las que remite."""
    if not marcas or not marcas["por_marca"] or any(sigue_marcada(paso, marcas, i, respuesta, corregida) for i in marcas["foco"]):
        return aviso
    return aviso[len(marcas["comienzo"]):] if aviso.startswith(marcas["comienzo"]) else aviso


def aviso_anterior(aviso, repaso):
    """El mismo aviso cuando la respuesta ya ha cambiado."""
    return "Respuesta anterior: " + ("no es correcta. " + QUEDA_UNO if repaso else aviso)


def legible(paso, respuesta, mal=()):
    """`mal` son las partes que hay que señalar, de `marcas_de_fallo`."""
    funcion = TIPOS[paso["tipo"]]["legible"]
    return funcion(paso, respuesta, mal) if mal else funcion(paso, respuesta)


EXPLICACION_RESUMEN = "No es correcto. Compara tu respuesta con la solución."


def explicacion_resumen(paso, respuesta, error):
    """La del resumen final, cuando ya no se puede volver al material."""
    explicar = TIPOS[paso["tipo"]]["explicar"]
    if explicar:
        return explicar(paso, respuesta)
    textos = paso.get("explicaciones", {})
    return textos.get(error) or textos.get("otro") or EXPLICACION_RESUMEN
