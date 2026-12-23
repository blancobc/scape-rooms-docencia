"""Lee de juego.yaml lo que aporta esta extensión. Lo carga leer_juego.py.

Material `diagrama-estados`: el diagrama tal como está, más un papel con texto.

    material:
      tipo: diagrama-estados
      titulo: Diagrama instalado
      estados: [Cerrada, Abierta]          # en el orden en que se dibujan; el primero es el inicial
      transiciones:
        t1: {de: Cerrada, a: Abierta, evento: abrir(codigo), guarda: codigo == 7, accion: avisar()}
        t2: {de: Abierta, a: Cerrada, evento: after(5 s)}
      papel: {titulo: Registro, texto: "…"}

Eventos: `operacion()`, `after(5 s)`, `at(08:00)`, `at(mañana 08:00)`, `when(x)`, `when(not x)` o ninguno.

Paso `diagrama-estados`: se cambian piezas de ese diagrama y se prueba con unos casos.

    - tipo: diagrama-estados
      pregunta: Que se cierre sola a los tres segundos.      # el objetivo
      piezas:
        t2: {plazo: [5 s, 3 s]}            # o {nombre: Plazo, opciones: [...]}
      casos:
        - nombre: Abrir y esperar
          eventos: {0: abrir(codigo = 7)}  # segundos u hora; "x = verdadero" cambia una variable
          fin: 60
          espera: {estado_final: Cerrada, acciones: {avisar: [0]}}
      errores: [{cuando: {t2.plazo: 5 s}, error: sin_cambios}]
      otros: varios_cambios                # nombre de los errores que no están en la lista

Ranuras: accion, origen, destino, operador y valor (de la guarda), plazo (de after) y evento, que
puede llevar su guarda: `comprobar() [lleno]`. La pieza con la que se empieza es la del diagrama.
"""
import re
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "game"))

import diagrama_estados  # noqa: E402
import maquina_estados  # noqa: E402

CLAVES_PASO = {"piezas", "casos", "errores", "otros", "frases_total"}
NOMBRES = dict(accion="Acción", origen="Estado de origen", destino="Estado de destino", operador="Operador", valor="Valor",
               plazo="Plazo", evento="Evento")
OPERADORES = {"≥": ">=", "≤": "<=", "≠": "!=", "=": "=="}
UNIDADES = {"s": 1, "min": 60, "h": 3600}
MAX_COMBINACIONES = 5000


class NoSeEntiende(ValueError):
    pass


def numero(texto):
    try:
        valor = float(str(texto).strip().replace(",", "."))
    except ValueError:
        raise NoSeEntiende("«%s» no es un número" % texto)
    return int(valor) if valor.is_integer() else valor


def duracion(texto):
    partes = re.fullmatch(r"\s*(\d+(?:[.,]\d+)?)\s*(s|min|h)\s*", str(texto))
    if not partes:
        raise NoSeEntiende("«%s» no es un plazo, como 5 s, 10 min u 8 h" % texto)
    return numero(numero(partes[1]) * UNIDADES[partes[2]])


def instante(valor):
    """Segundos, o una hora como 07:12:06 o «mañana 08:00»."""
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        return valor
    partes = re.fullmatch(r"\s*(mañana\s+)?(\d{1,2}):(\d{2})(?::(\d{2}))?\s*", str(valor))
    if not partes or int(partes[2]) > 23 or int(partes[3]) > 59 or int(partes[4] or 0) > 59:
        raise NoSeEntiende("«%s» no es un instante: usa segundos o una hora, como 07:35 o mañana 08:00" % valor)
    return 86400 * bool(partes[1]) + int(partes[2]) * 3600 + int(partes[3]) * 60 + int(partes[4] or 0)


def leer_guarda(texto):
    if texto in (None, ""):
        return None
    texto = str(texto).strip()
    if re.fullmatch(r"\w+", texto):
        return [texto, "==", True]
    partes = re.fullmatch(r"(\w+)\s*(>=|<=|==|!=|[><≥≤≠=])\s*(\S+)", texto)
    if not partes:
        raise NoSeEntiende("la guarda «%s» no se entiende: usa «altura >= 8» o «lleno»" % texto)
    return [partes[1], OPERADORES.get(partes[2], partes[2]), numero(partes[3])]


def leer_evento(texto):
    """Los campos del evento, con su guarda si la lleva entre corchetes."""
    campos = dict(evento="completion", nombre="", argumento="", parametro=0, guarda=None)
    if texto in (None, ""):
        return campos
    partes = re.fullmatch(r"\s*(\w+)\((.*?)\)\s*(?:\[(.+)\])?\s*", str(texto))
    if not partes:
        raise NoSeEntiende("el evento «%s» no se entiende: usa operacion(), after(5 s), at(08:00) o when(x)" % texto)
    nombre, dentro, guarda = partes.groups()
    campos["guarda"] = leer_guarda(guarda)
    if nombre == "after":
        campos.update(evento="after", parametro=duracion(dentro))
    elif nombre == "at":
        campos.update(evento="at", parametro=instante(dentro))
    elif nombre == "when":
        if not re.fullmatch(r"(?:not )?\w+", dentro.strip()):
            raise NoSeEntiende("«when(%s)» no se entiende: usa when(x) o when(not x)" % dentro)
        campos.update(evento="when", parametro=dentro.strip())
    else:
        campos.update(evento="llamada", nombre=nombre, argumento=dentro.strip(), parametro=None)
    return campos


def leer_accion(texto):
    if texto in (None, ""):
        return None
    partes = re.fullmatch(r"\s*(\w+)\((.*)\)\s*", str(texto))
    if not partes:
        raise NoSeEntiende("la acción «%s» no se entiende: usa operacion() u operacion(1 €)" % texto)
    valor = re.match(r"\s*(\d+(?:[.,]\d+)?)", partes[2])
    return [partes[1], numero(valor[1]) if valor else None, str(texto).strip()]


def leer_suceso(cuando, texto):
    """Lo que ocurre en un caso: una llamada, con sus datos, o el cambio de una variable."""
    texto = str(texto).strip()
    cambio = re.fullmatch(r"(\w+)\s*=\s*(verdadero|falso)", texto)
    if cambio:
        return [instante(cuando), "cambio", cambio[1], cambio[2] == "verdadero"]
    llamada = re.fullmatch(r"(\w+)\((.*)\)", texto)
    if not llamada:
        raise NoSeEntiende("«%s» no se entiende: usa operacion(), operacion(dato = 7,9) o «variable = verdadero»" % texto)
    datos = {}
    for dato in filter(None, re.split(r",\s+", llamada[2].strip())):
        partes = re.fullmatch(r"(\w+)\s*=\s*(\S+)", dato)
        if not partes:
            raise NoSeEntiende("«%s» no se entiende: usa «dato = 7,9»" % dato)
        datos[partes[1]] = numero(partes[2])
    return [instante(cuando), "llamada", llamada[1], datos]


# Material

def leer_material(lector, valor, donde):
    m = lector.mapa(valor, donde, {"tipo", "titulo", "estados", "inicial", "transiciones", "papel"}, ("estados", "transiciones", "papel"))
    estados = [str(e) for e in lector.lista(m.get("estados"), donde + ".estados")]
    if not 2 <= len(estados) <= 5 or len(set(estados)) != len(estados):
        lector.error("formato", donde + ".estados", "tienen que ser de dos a cinco, y distintos")
    inicial = str(m.get("inicial") or (estados or [""])[0])
    transiciones = []
    for i, t in lector.mapa(m.get("transiciones"), donde + ".transiciones").items():
        lugar = "%s.transiciones.%s" % (donde, i)
        t = lector.mapa(t, lugar, {"de", "a", "evento", "guarda", "accion"}, ("de", "a"))
        try:
            campos = leer_evento(t.get("evento"))
            campos["guarda"] = leer_guarda(t.get("guarda")) or campos["guarda"]
            campos["accion"] = leer_accion(t.get("accion"))
        except NoSeEntiende as motivo:
            lector.error("diagrama", lugar, str(motivo))
            continue
        transiciones.append(dict(campos, id=str(i), origen=str(t.get("de")), destino=str(t.get("a"))))
    for e in {inicial} | {t[k] for t in transiciones for k in ("origen", "destino")}:
        if e not in estados:
            lector.error("diagrama", donde, "no existe el estado «%s»" % e)
    papel = lector.mapa(m.get("papel"), donde + ".papel", {"titulo", "texto"}, ("texto",))
    return dict(titulo=str(m.get("titulo") or ""), diagrama=dict(estados=estados, inicial=inicial, transiciones=transiciones),
                papel=dict(titulo=str(papel.get("titulo") or ""), lineas=str(papel.get("texto") or "").rstrip("\n").split("\n")))


# Paso

def leer_opcion(ranura, valor, estados):
    """(cambios sobre la transición, texto de la pieza)."""
    if ranura == "accion":
        accion = leer_accion(valor)
        return dict(accion=accion), "/ " + accion[2] if accion else "Sin acción"
    if ranura == "evento":
        return leer_evento(valor), str(valor) if valor else "Sin evento"
    if ranura in ("origen", "destino"):
        if str(valor) not in estados:
            raise NoSeEntiende("no existe el estado «%s»" % valor)
        return {ranura: str(valor)}, str(valor)
    if ranura == "operador":
        operador = OPERADORES.get(str(valor), str(valor))
        if operador not in maquina_estados.OPERADORES:
            raise NoSeEntiende("«%s» no es un operador" % valor)
        return dict(guarda_operador=operador), maquina_estados.SIMBOLOS.get(operador, operador)
    if ranura == "valor":
        return dict(guarda_valor=numero(valor)), maquina_estados.numero(numero(valor))
    return dict(parametro=duracion(valor)), str(valor)


def leer_piezas(lector, valor, diagrama, donde):
    base = {t["id"]: t for t in diagrama["transiciones"]}
    piezas, inicial = {}, {}
    for i, ranuras in lector.mapa(valor, donde).items():
        i = str(i)
        if i not in base:
            lector.error("diagrama", donde, "no existe la transición «%s»" % i)
            continue
        t = base[i]
        actual = dict(t, guarda_operador=(t["guarda"] or [0, 0, 0])[1], guarda_valor=(t["guarda"] or [0, 0, 0])[2])
        piezas[i] = []
        for r, opciones in lector.mapa(ranuras, "%s.%s" % (donde, i), set(NOMBRES)).items():
            lugar = "%s.%s.%s" % (donde, i, r)
            if r not in NOMBRES:
                continue
            if r in ("operador", "valor") and not t["guarda"] or r == "plazo" and t["evento"] != "after":
                lector.error("diagrama", lugar, "la transición no tiene %s" % ("guarda" if r != "plazo" else "un after(…)"))
                continue
            nombre = NOMBRES[r]
            if isinstance(opciones, dict):
                datos = lector.mapa(opciones, lugar, {"nombre", "opciones"}, ("opciones",))
                nombre, opciones = str(datos.get("nombre") or nombre), datos.get("opciones")
            leidas = []
            for opcion in lector.lista(opciones, lugar):
                try:
                    leidas.append(leer_opcion(r, opcion, diagrama["estados"]))
                except NoSeEntiende as motivo:
                    lector.error("diagrama", lugar, str(motivo))
            if len(leidas) < 2 or len({texto for _c, texto in leidas}) != len(leidas):
                lector.error("piezas", lugar, "hacen falta al menos dos piezas distintas")
            partida = next((n for n, (cambios, _t) in enumerate(leidas) if all(actual.get(k) == v for k, v in cambios.items())), None)
            if partida is None:
                lector.error("diagrama", lugar, "ninguna pieza es la que tiene ahora el diagrama")
                partida = 0
            inicial["%s.%s" % (i, r)] = partida
            piezas[i].append(dict(id=r, nombre=nombre, opciones=[list(o) for o in leidas]))
    return piezas, inicial


def leer_caso(lector, valor, diagrama, donde):
    c = lector.mapa(valor, donde, {"nombre", "eventos", "inicio", "fin", "variables", "espera"}, ("nombre", "eventos", "espera"))
    caso = dict(nombre=str(c.get("nombre", "")), eventos=[], espera={})
    e = lector.mapa(c.get("espera"), donde + ".espera", {"estado_final", "acciones", "total"})
    try:
        caso["eventos"] = [leer_suceso(cuando, que) for cuando, que in lector.mapa(c.get("eventos"), donde + ".eventos").items()]
        for clave in ("inicio", "fin"):
            if clave in c:
                caso[clave] = instante(c[clave])
        if e.get("acciones"):
            caso["espera"]["acciones"] = {str(a): [instante(x) for x in lector.lista(momentos, donde + ".espera")]
                                          for a, momentos in lector.mapa(e["acciones"], donde + ".espera").items()}
        if e.get("total"):
            caso["espera"]["total"] = {str(a): numero(x) for a, x in lector.mapa(e["total"], donde + ".espera").items()}
    except NoSeEntiende as motivo:
        lector.error("diagrama", donde, str(motivo))
    if e.get("estado_final"):
        caso["espera"]["estado_final"] = e["estado_final"]
        if e["estado_final"] not in diagrama["estados"]:
            lector.error("diagrama", donde, "no existe el estado «%s»" % e["estado_final"])
    caso["variables"] = {}
    for variable, valor_inicial in lector.mapa(c.get("variables"), donde + ".variables").items():
        if valor_inicial not in ("verdadero", "falso"):
            lector.error("diagrama", donde + ".variables", "«%s» tiene que ser verdadero o falso" % variable)
        caso["variables"][str(variable)] = valor_inicial == "verdadero"
    return caso


def leer_errores(lector, valor, piezas, donde):
    ranuras = {"%s.%s" % (i, r["id"]): r for i, lista in piezas.items() for r in lista}
    errores = []
    for n, e in enumerate(lector.lista(valor, donde), 1):
        e = lector.mapa(e, donde, {"cuando", "error"}, ("cuando", "error"))
        cuando = {}
        for clave, elegidas in lector.mapa(e.get("cuando"), donde).items():
            if clave not in ranuras:
                lector.error("respuesta", donde, "no existe «%s». Hay: %s" % (clave, ", ".join(ranuras)))
                continue
            cuando[clave] = []
            for elegida in elegidas if isinstance(elegidas, list) else [elegidas]:
                try:
                    texto = leer_opcion(ranuras[clave]["id"], elegida, [elegida])[1]
                except NoSeEntiende:
                    texto = None
                indice = next((k for k, o in enumerate(ranuras[clave]["opciones"]) if o[1] == texto), None)
                if indice is None:
                    lector.error("respuesta", donde, "«%s» no es una de las piezas de «%s»" % (elegida, clave))
                else:
                    cuando[clave].append(indice)
        lector.nombre_de_error(e.get("error"), donde)
        errores.append(dict(cuando=cuando, error=str(e.get("error"))))
    return errores


def leer_paso(lector, p, donde, material):
    paso = dict(diagrama=dict(estados=[], inicial="", transiciones=[]), piezas={}, casos=[], errores=[], inicial={}, conserva=True, ver_acierto=True)
    if material.get("tipo") != diagrama_estados.TIPO:
        lector.error("formato", donde, "necesita un material «tipo: %s»" % diagrama_estados.TIPO)
        return paso
    antes = len(lector.errores)
    paso["diagrama"] = material["diagrama"]
    paso["piezas"], paso["inicial"] = leer_piezas(lector, p.get("piezas"), material["diagrama"], donde + ".piezas")
    paso["casos"] = [leer_caso(lector, c, material["diagrama"], "%s.casos[%d]" % (donde, n))
                     for n, c in enumerate(lector.lista(p.get("casos"), donde + ".casos"), 1)]
    paso["errores"] = leer_errores(lector, p.get("errores"), paso["piezas"], donde + ".errores")
    paso["frases_total"] = {str(a): str(t) for a, t in lector.mapa(p.get("frases_total"), donde + ".frases_total").items()}
    if p.get("otros"):
        paso["otros"] = str(p["otros"])
        lector.nombre_de_error(p["otros"], donde + ".otros")
    if not paso["inicial"] or not paso["casos"]:
        lector.error("falta", donde, "hacen falta «piezas» y «casos»")
    if len(lector.errores) == antes:
        probar_todo(lector, paso, donde)
    return paso


def probar_todo(lector, paso, donde):
    """Prueba todas las combinaciones: alguna tiene que ser correcta, y no la de partida."""
    tamanos = {"%s.%s" % (i, r["id"]): len(r["opciones"]) for i, lista in paso["piezas"].items() for r in lista}
    combinaciones = 1
    for n in tamanos.values():
        combinaciones *= n
    if diagrama_estados.corregir(paso, paso["inicial"])[0]:
        lector.error("diagrama_correcto", donde, "el diagrama ya supera todos los casos: no hay nada que reparar")
    if combinaciones > MAX_COMBINACIONES:
        lector.aviso("sin_comprobar", donde, "hay %d combinaciones de piezas: no se han probado todas" % combinaciones)
        if lector.repaso:
            lector.error("sin_comprobar", donde, "en repaso hay que enseñar la respuesta correcta: deja menos de %d combinaciones" % MAX_COMBINACIONES)
        return
    vistos, correctas = set(), 0
    for indices in product(*map(range, tamanos.values())):
        respuesta = dict(zip(tamanos, indices))
        correcta, error = diagrama_estados.corregir(paso, respuesta)[:2]
        if correcta and not correctas:
            paso["texto_correcto"] = diagrama_estados.legible(paso, respuesta)
        correctas += correcta
        vistos.add(error)
    if not correctas:
        lector.error("sin_solucion_correcta", donde, "ninguna combinación de piezas supera todos los casos")
    for nombre in dict.fromkeys(e["error"] for e in paso["errores"]):
        if nombre not in vistos:
            lector.aviso("error_inalcanzable", donde + ".errores", "«%s» no se registrará nunca" % nombre)
