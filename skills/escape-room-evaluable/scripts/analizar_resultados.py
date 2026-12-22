#!/usr/bin/env python3
"""Resume los CSV de una clase, uno por partida.

    python3 analizar_resultados.py <carpeta o CSV…> --salida <carpeta> [--juego <carpeta del juego>]

Escribe en --salida:
  informe.md      lo que hay que leer: conceptos, retos, pasos, decisiones y encuestas
  partidas.csv    una fila por partida, también las que no se completaron
  conceptos.csv   acierto a la primera, error más frecuente, pistas, tiempo y confianza
  retos.csv       lo mismo por reto
  pasos.csv       por paso, con todos los errores
  encuesta.csv    medias de antes y después, y cambio emparejado

Lee cuatro formatos, que distingue por sus columnas y no por el número de versión, porque hay
dos «versión 2»: la 3 de esta skill, la 2 del modo escape, la 2 de las novelas y la 1.
Si hay partidas de juegos, formatos o usos distintos, hace un informe para cada grupo.

Con --juego pone los nombres de los conceptos, los títulos de los retos y los textos de la encuesta
tal como los leyó el alumnado (necesita PyYAML).
Lo demás usa solo la biblioteca estándar.
"""
import argparse
import csv
import io
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

# Antes de importar nada propio: Python no debe dejar __pycache__ en la carpeta de la skill.
sys.dont_write_bytecode = True

import textos_encuesta

BASICAS = {"partida_id", "evento", "reto", "decision", "opcion", "correcta", "tiempo_total_s"}
FORMATOS = {"v3": "versión 3", "v2-escape": "versión 2 del modo escape", "v2-novela": "versión 2 de las novelas", "v1": "versión 1"}
ABIERTAS = {"mejoras": "¿Qué cambiarías para mejorar la actividad?", "dudas": "Dudas que quedan"}
DIFICULTAD = ("Muy baja", "Baja", "Adecuada", "Alta", "Muy alta")
FINALES = {"a_tiempo": "a tiempo", "prorroga": "en la prórroga", "completado": "sin reloj", "abandono": "abandono"}


class NoEsUnaPartida(Exception):
    pass


# Lectura

def detectar(columnas):
    """El formato, por las columnas que tiene."""
    c = set(columnas or ())
    if not BASICAS <= c:
        return None
    if {"juego", "concepto"} <= c:
        return "v3"
    if "reloj_restante_s" in c:
        return "v2-escape"
    if "texto_opcion" in c:
        return "v2-novela"
    return "v1"


def leer_texto(ruta):
    crudo = Path(ruta).read_bytes()
    try:
        return crudo.decode("utf-8-sig")
    except UnicodeDecodeError:
        return crudo.decode("cp1252", errors="replace")  # vuelto a guardar con una hoja de cálculo


def numero(texto):
    try:
        return float(str(texto).strip().replace(",", "."))
    except ValueError:
        return None


def leer_partida(ruta):
    lector = csv.DictReader(io.StringIO(leer_texto(ruta), newline=""), delimiter=";")
    formato = detectar(lector.fieldnames)
    if not formato:
        raise NoEsUnaPartida("no tiene las columnas de una partida")
    filas = [{k: v or "" for k, v in f.items() if k is not None} for f in lector]
    if not filas:
        raise NoEsUnaPartida("está vacío")
    if len({f["partida_id"] for f in filas}) > 1:
        raise NoEsUnaPartida("reúne varias partidas: hace falta un CSV por partida")
    return formato, filas


def buscar(entradas):
    rutas = []
    for entrada in entradas:
        entrada = Path(entrada)
        rutas += sorted(entrada.rglob("*.csv")) if entrada.is_dir() else [entrada]
    return list(dict.fromkeys(r.resolve() for r in rutas))


# Una partida

def paso_de(formato, fila):
    """Identificador del paso que se contesta. En las novelas, un «paso» es una pregunta."""
    if formato == "v2-escape" and fila.get("paso"):
        return "%s.%s" % (fila["reto"], fila["paso"])
    if formato == "v1":
        return "%s.%s" % (fila["reto"], fila["decision"])
    return fila["decision"]


class Partida:
    def __init__(self, ruta, formato, filas):
        self.ruta, self.formato, self.filas = Path(ruta), formato, filas
        primera, ultima = filas[0], filas[-1]
        self.id = primera["partida_id"]
        self.alias = primera.get("alias", "")
        self.modo = primera.get("modo", "")
        # Los formatos anteriores no guardan el juego: es el principio del nombre del archivo.
        nombre = self.ruta.stem
        self.juego = primera.get("juego") or (nombre[:nombre.index(self.id)].strip("_- ") if self.id and self.id in nombre else "") or "juego"
        self.estado = ultima.get("estado_partida") or "en_curso"
        self.completada = self.estado == "completada"
        self.pasos, self.decisiones = {}, {}
        self.conceptos = {}                 # reto -> concepto
        self.empezados, self.terminados = [], {}
        self.tiempos, self.pistas = {}, Counter()
        self.pre, self.post, self.abiertas = {}, {}, {}
        self.final = ""
        momentos = {}
        for f in filas:
            evento, reto = f["evento"], f["reto"]
            momentos[evento] = numero(f["tiempo_total_s"])
            if reto:
                # En las novelas, el reto es el concepto.
                self.conceptos.setdefault(reto, f.get("concepto") or (reto if formato == "v2-novela" else ""))
            if evento == "respuesta":
                if f["correcta"].strip() in ("0", "1"):
                    self.pasos.setdefault(paso_de(formato, f), []).append(f)
                else:
                    # Sin respuesta buena, como la del ODS: si se cambia de opción, vale la última.
                    self.decisiones[f["decision"]] = f
            elif evento == "inicio_reto" and reto not in self.empezados:
                self.empezados.append(reto)
            elif evento == "fin_reto":
                self.terminados[reto] = f["opcion"] if f["opcion"] in ("superado", "no_superado") else ""
                self.tiempos[reto] = numero(f["tiempo_reto_s"])
            elif evento == "pista":
                self.pistas[reto] += 1
            elif evento == "final":
                self.final = f["opcion"]
            elif evento == "encuesta":
                self.leer_encuesta(f)
        self.total = numero(ultima["tiempo_total_s"])
        inicio, fin = momentos.get("inicio_juego"), momentos.get("fin_juego")
        self.tiempo_juego = None if inicio is None or fin is None else fin - inicio

    def leer_encuesta(self, f):
        fase, _, item = f["decision"].partition(".")
        if item in ABIERTAS:
            if f["opcion"].strip():
                self.abiertas[item] = f["opcion"].strip()
        elif numero(f["opcion"]) is not None:
            (self.pre if fase == "pre" else self.post)[item] = numero(f["opcion"])

    def a_la_primera(self, paso):
        return self.pasos[paso][0]["correcta"].strip() == "1"

    def acertado(self, paso):
        return any(r["correcta"].strip() == "1" for r in self.pasos[paso])

    def errores(self, paso):
        """Los tipos de error cometidos, cada uno una vez. La versión 1 y las novelas no los
        clasifican: se usa la opción elegida."""
        return {r.get("error_tipo") or "opción " + r["opcion"] for r in self.pasos[paso] if r["correcta"].strip() == "0"}

    def donde_se_quedo(self):
        """El reto abierto que se tocó por última vez, o None."""
        abiertos = [r for r in self.empezados if r not in self.terminados]
        return next((f["reto"] for f in reversed(self.filas) if f["reto"] in abiertos), None)


# La clase

def media(valores):
    valores = [v for v in valores if v is not None]
    return statistics.mean(valores) if valores else None


def mediana(valores):
    valores = [v for v in valores if v is not None]
    return statistics.median(valores) if valores else None


def orden_natural(texto):
    return [(0, int(t), "") if t.isdigit() else (1, 0, t) for t in re.split(r"(\d+)", str(texto)) if t]


def orden_de_errores(errores):
    return sorted(errores.items(), key=lambda par: (-par[1], par[0]))


def mas_frecuente(errores):
    """Los empatados se dan todos."""
    if not errores:
        return ""
    maximo = max(errores.values())
    return ", ".join(e for e, n in orden_de_errores(errores) if n == maximo)


def analizar_pasos(partidas):
    pasos = {}
    for p in partidas:
        for paso, respuestas in p.pasos.items():
            d = pasos.setdefault(paso, dict(paso=paso, reto=respuestas[0]["reto"], tipo=respuestas[0].get("tipo_respuesta", ""),
                                            partidas=0, primera=0, acertado=0, intentos=[], errores=Counter()))
            d["partidas"] += 1
            d["primera"] += p.a_la_primera(paso)
            d["acertado"] += p.acertado(paso)
            d["intentos"].append(len(respuestas))
            d["errores"].update(p.errores(paso))
    return pasos


def reunir(partidas, clave_de):
    """Agrupa los pasos por reto o por concepto. Se acierta a la primera si se aciertan así
    todos los pasos con respuesta buena."""
    grupos = {}
    for p in partidas:
        propios = {}
        for paso, respuestas in p.pasos.items():
            propios.setdefault(clave_de(p, respuestas[0]["reto"]), []).append(paso)
        for clave, pasos in propios.items():
            if not clave:
                continue
            g = grupos.setdefault(clave, dict(partidas=0, primera=0, errores=Counter(), pistas=0, con_pistas=0, tiempos=[],
                                              con_resultado=0, superado=0, pasos=set()))
            retos = {r for r in p.conceptos if clave_de(p, r) == clave}
            g["partidas"] += 1
            g["primera"] += all(p.a_la_primera(x) for x in pasos)
            g["pasos"].update(pasos)
            cometidos = set().union(*(p.errores(x) for x in pasos))
            g["errores"].update(cometidos)
            pedidas = sum(p.pistas[r] for r in retos)
            g["pistas"] += pedidas
            g["con_pistas"] += bool(pedidas)
            tiempos = [p.tiempos[r] for r in retos if p.tiempos.get(r) is not None]
            g["tiempos"].append(sum(tiempos) if tiempos else None)
            resultados = [p.terminados[r] for r in retos if p.terminados.get(r)]
            if resultados:
                g["con_resultado"] += 1
                g["superado"] += all(x == "superado" for x in resultados)
    return grupos


def analizar_encuesta(partidas):
    items = {}
    for p in partidas:
        for fase, respuestas in (("pre", p.pre), ("post", p.post)):
            for item, valor in respuestas.items():
                items.setdefault(item, dict(pre=[], post=[], cambio=[]))[fase].append(valor)
        for item in p.pre.keys() & p.post.keys():
            items[item]["cambio"].append(p.post[item] - p.pre[item])
    return items


# Nombres del juego

TEMA_COMUN = "los contenidos de la actividad"  # si no se sabe cuál es el del juego


def textos_experiencia(tema=TEMA_COMUN, propios=None):
    textos = {i: textos_encuesta.texto_experiencia(i, t, tema, propios) for i, t in textos_encuesta.EXPERIENCIA}
    return dict(textos, **dict(textos_encuesta.ESCAPE + (textos_encuesta.DIFICULTAD,)))


def sin_nombres():
    return dict(conceptos={}, retos={}, tareas={}, experiencia=textos_experiencia())


def leer_nombres(carpeta):
    """{conceptos, retos, tareas, experiencia} de juego.yaml."""
    nombres = sin_nombres()
    if not carpeta:
        return nombres
    try:
        from leer_juego import ErrorDeLectura, leer_yaml
    except ImportError:
        sys.exit("Para usar --juego hace falta PyYAML.")
    ruta = Path(carpeta)
    try:
        juego = leer_yaml(ruta / "juego.yaml" if ruta.is_dir() else ruta)
        for i, c in (juego.get("conceptos") or {}).items():
            nombres["conceptos"][str(i)], nombres["tareas"][str(i)] = str(c.get("nombre", "")), str(c.get("tarea", ""))
        nombres["tareas"].update({str(i): str(t) for i, t in ((juego.get("encuestas") or {}).get("tareas_generales") or {}).items()})
        nombres["retos"] = {str(i): str(r.get("titulo", "")) for i, r in (juego.get("retos") or {}).items()}
        ficha = juego.get("juego") or {}
        nombres["id"] = str(ficha.get("id", ""))
        nombres["experiencia"] = textos_experiencia(str(ficha.get("tema") or TEMA_COMUN), (juego.get("encuestas") or {}).get("experiencia"))
    except (ErrorDeLectura, AttributeError) as error:
        sys.exit("No se puede leer el juego: %s" % error)
    return nombres


# Escritura

def decimal(valor, cifras=2):
    return "" if valor is None else ("%.*f" % (cifras, valor)).replace(".", ",")


def con_signo(valor):
    return "" if valor is None else ("+" if valor > 0 else "") + decimal(valor)


def minutos(segundos):
    if segundos is None:
        return ""
    segundos = int(segundos + 0.5)
    return "%d:%02d" % divmod(segundos, 60)


def porcentaje(parte, total):
    return decimal(100.0 * parte / total, 1) + " %" if total else ""


def fraccion(parte, total):
    return "%d de %d (%s)" % (parte, total, porcentaje(parte, total)) if total else ""


def celda(texto):
    return " ".join(str(texto).replace("|", "\\|").split())


def tabla(cabecera, filas):
    lineas = ["| " + " | ".join(cabecera) + " |", "|" + "---|" * len(cabecera)]
    return "\n".join(lineas + ["| " + " | ".join(celda(c) for c in fila) + " |" for fila in filas])


def escribir_csv(ruta, cabecera, filas):
    with open(ruta, "w", encoding="utf-8-sig", newline="") as fichero:
        escritor = csv.writer(fichero, delimiter=";")
        escritor.writerow(cabecera)
        # Las marcas de código solo sirven en el informe, que es Markdown.
        escritor.writerows([[c.replace("`", "") if isinstance(c, str) else c for c in fila] for fila in filas])


def con_nombre(identificador, nombres):
    nombre = nombres.get(identificador)
    return "%s · %s" % (identificador, nombre) if nombre else identificador


def errores_en_texto(errores):
    return ", ".join("%s (%d)" % par for par in orden_de_errores(errores))


def escribir_grupo(partidas, salida, nombres):
    salida.mkdir(parents=True, exist_ok=True)
    formato, modo = partidas[0].formato, partidas[0].modo
    if nombres.get("id") and formato == "v3" and nombres["id"] != partidas[0].juego:
        print("AVISO: --juego es «%s» y las partidas son de «%s»: no se usan sus nombres." % (nombres["id"], partidas[0].juego))
        nombres = sin_nombres()
    novela = formato == "v2-novela"
    completas = [p for p in partidas if p.completada]
    otras = [p for p in partidas if not p.completada]
    pasos = analizar_pasos(completas)
    retos = reunir(completas, lambda p, reto: reto)
    conceptos = reunir(completas, lambda p, reto: p.conceptos.get(reto, ""))
    encuesta = analizar_encuesta(completas)
    concepto_de = {r: c for p in completas for r, c in p.conceptos.items()}
    hay_resultado = any(g["con_resultado"] for g in retos.values())

    # El orden: el de juego.yaml si se conoce; si no, el natural de los identificadores.
    def ordenar(claves, conocidas):
        lugar = {k: n for n, k in enumerate(conocidas)}
        return sorted(claves, key=lambda k: (lugar.get(k, len(lugar)), orden_natural(k)))
    orden_retos = ordenar(retos, nombres["retos"])
    orden_conceptos = ordenar(conceptos, nombres["conceptos"])
    orden_pasos = sorted(pasos, key=lambda x: (orden_retos.index(pasos[x]["reto"]), orden_natural(x)))

    escribir_csv(salida / "partidas.csv",
                 ["partida_id", "alias", "modo", "estado", "final", "tiempo_total_s", "tiempo_juego_s", "pasos_contestados",
                  "pasos_a_la_primera", "retos_terminados", "retos_no_superados", "pistas", "se_quedo_en"],
                 [[p.id, p.alias, p.modo, p.estado, p.final, decimal(p.total, 1), decimal(p.tiempo_juego, 1), len(p.pasos),
                   sum(p.a_la_primera(x) for x in p.pasos), len(p.terminados), sum(x == "no_superado" for x in p.terminados.values()),
                   sum(p.pistas.values()), "" if p.completada else p.donde_se_quedo() or ""] for p in partidas])
    escribir_csv(salida / "pasos.csv", ["reto", "paso", "tipo", "partidas", "a_la_primera", "pct_a_la_primera", "acertado_al_final", "intentos_medios", "errores"],
                 [[d["reto"], x, d["tipo"], d["partidas"], d["primera"], decimal(100.0 * d["primera"] / d["partidas"], 1), d["acertado"],
                   decimal(media(d["intentos"])), errores_en_texto(d["errores"])] for x, d in ((x, pasos[x]) for x in orden_pasos)])

    def fila_csv(g):
        return [g["partidas"], g["primera"], decimal(100.0 * g["primera"] / g["partidas"], 1), g["superado"] if g["con_resultado"] else "",
                mas_frecuente(g["errores"]), g["con_pistas"], g["pistas"], decimal(mediana(g["tiempos"]), 1)]
    comunes = ["partidas", "a_la_primera", "pct_a_la_primera", "superado", "error_mas_frecuente", "partidas_con_pistas", "pistas", "tiempo_mediano_s"]
    escribir_csv(salida / "retos.csv", ["reto", "titulo", "concepto"] + comunes,
                 [[r, nombres["retos"].get(r, ""), concepto_de.get(r, "")] + fila_csv(retos[r]) for r in orden_retos])

    def confianza(item):
        e = encuesta.get(item, dict(pre=[], post=[], cambio=[]))
        return media(e["pre"]), media(e["post"]), media(e["cambio"]), len(e["cambio"])
    escribir_csv(salida / "conceptos.csv", ["concepto", "nombre"] + comunes + ["confianza_antes", "confianza_despues", "cambio", "partidas_emparejadas"],
                 [[c, nombres["conceptos"].get(c, "")] + fila_csv(conceptos[c]) + [decimal(x) for x in confianza(c)[:3]] + [confianza(c)[3]] for c in orden_conceptos])
    tareas = [i for i, e in encuesta.items() if e["pre"]]
    solo_despues = [i for i, e in encuesta.items() if not e["pre"]]
    escribir_csv(salida / "encuesta.csv", ["item", "texto", "media_antes", "n_antes", "media_despues", "n_despues", "cambio", "partidas_emparejadas"],
                 [[i, nombres["tareas"].get(i) or nombres["experiencia"].get(i, ""), decimal(media(encuesta[i]["pre"])), len(encuesta[i]["pre"]), decimal(media(encuesta[i]["post"])),
                   len(encuesta[i]["post"]), decimal(media(encuesta[i]["cambio"])), len(encuesta[i]["cambio"])] for i in tareas + solo_despues])

    # Informe
    t = ["# Resultados de %s" % partidas[0].juego, ""]
    t.append("%s%s. %s." % (FORMATOS[formato][0].upper() + FORMATOS[formato][1:], ", uso «%s»" % modo if modo else "",
                            "%d %s: %d %s" % (len(partidas), "partida" if len(partidas) == 1 else "partidas", len(completas), "completada" if len(completas) == 1 else "completadas")
                            + (" y %d sin completar, que se cuentan aparte" % len(otras) if otras else "")))
    if completas:
        t += ["", "## Tiempos", "", tabla(["", "Mínimo", "Mediana", "Media", "Máximo"], [
            [titulo, minutos(min(v)), minutos(mediana(v)), minutos(media(v)), minutos(max(v))]
            for titulo, v in (("Actividad completa, con encuestas", [p.total for p in completas if p.total is not None]),
                              ("Solo el juego", [p.tiempo_juego for p in completas if p.tiempo_juego is not None])) if v])]
        finales = Counter(p.final for p in completas if p.final)
        if finales:
            t += ["", "Finales: " + ", ".join("%d %s" % (n, FINALES.get(f, f)) for f, n in finales.most_common()) + "."]

    def filas_de(grupos, orden, titulos):
        filas = []
        for c in orden:
            g = grupos[c]
            fila = [con_nombre(c, titulos), fraccion(g["primera"], g["partidas"])]
            if hay_resultado:
                fila.append(fraccion(g["superado"], g["con_resultado"]))
            filas.append(fila + [mas_frecuente(g["errores"]) or "—", "%d, en %d %s" % (g["pistas"], g["con_pistas"], "partida" if g["con_pistas"] == 1 else "partidas") if g["pistas"] else "—",
                                 minutos(mediana(g["tiempos"])) or "—"])
        return filas
    cabecera = ["A la primera"] + ["Superado"] * hay_resultado + ["Error más frecuente", "Pistas", "Tiempo mediano"]
    if conceptos:
        filas = filas_de(conceptos, orden_conceptos, nombres["conceptos"])
        for c, fila in zip(orden_conceptos, filas):
            antes, despues, cambio, n = confianza(c)
            fila.append("%s → %s (%s, n = %d)" % (decimal(antes), decimal(despues), con_signo(cambio) or "0,00", n) if n else "—")
        t += ["", "## Por concepto", "", tabla(["Concepto"] + cabecera + ["Confianza antes → después"], filas)]
    if retos and not novela:
        t += ["", "## Por reto", "", "Un reto se acierta a la primera si se aciertan así todos sus pasos.", "",
              tabla(["Reto"] + cabecera, filas_de(retos, orden_retos, nombres["retos"]))]
    if pasos:
        t += ["", "## Por pregunta" if novela else "## Por paso", "",
              "Entre paréntesis, en cuántas partidas se cometió cada error." if formato in ("v3", "v2-escape")
              else "Este formato no clasifica los errores: se dan las opciones falladas y en cuántas partidas se eligieron.", "",
              tabla(["Pregunta" if novela else "Paso", "A la primera", "Acertado al final", "Intentos medios", "Errores"],
                    [[x, fraccion(pasos[x]["primera"], pasos[x]["partidas"]), fraccion(pasos[x]["acertado"], pasos[x]["partidas"]),
                      decimal(media(pasos[x]["intentos"])), errores_en_texto(pasos[x]["errores"]) or "—"] for x in orden_pasos])]
    decisiones = {}
    for p in completas:
        for decision, f in p.decisiones.items():
            decisiones.setdefault(decision, Counter())[f.get("respuesta_texto") or f.get("texto_opcion") or f["opcion"]] += 1
    if decisiones:
        t += ["", "## Decisiones sin una única respuesta buena", "", "Si se cambió de opción, vale la última.", "",
              tabla(["Decisión", "Opción", "Partidas"], [[d, o, n] for d in sorted(decisiones) for o, n in orden_de_errores(decisiones[d])])]
    if tareas:
        t += ["", "## Confianza", "", "De 1 (ninguna) a 5 (mucha). El cambio se calcula con las partidas que contestaron las dos veces.", "",
              tabla(["Tarea", "Antes", "Después", "Cambio"],
                    [[con_nombre(i, nombres["tareas"]), decimal(confianza(i)[0]), decimal(confianza(i)[1]), con_signo(confianza(i)[2])] for i in tareas])]
    if solo_despues:
        t += ["", "## Experiencia", "", "Acuerdo de 1 a 5, salvo la dificultad, en la que 3 es la adecuada.", "",
              tabla(["Pregunta", "Media", "Respuestas"], [[con_nombre(i, nombres["experiencia"]), decimal(media(encuesta[i]["post"])), len(encuesta[i]["post"])] for i in solo_despues])]
        niveles = Counter(encuesta.get("dificultad", dict(post=[]))["post"])
        if niveles:
            t += ["", "Dificultad: " + ", ".join("%s (%d)" % (d.lower(), niveles[n]) for n, d in enumerate(DIFICULTAD, 1) if niveles[n]) + "."]
    for clave, pregunta in ABIERTAS.items():
        textos = [p.abiertas[clave] for p in completas if clave in p.abiertas]
        if textos:
            t += ["", "## " + pregunta, "", "%d de %d partidas. Los textos van sin corregir." % (len(textos), len(completas))]
            for texto in textos:
                t += [""] + ["> " + linea for linea in texto.splitlines()]
    if otras:
        filas = []
        for p in otras:
            reto = p.donde_se_quedo()
            filas.append([p.alias or p.id[:8], p.estado.replace("_", " "), con_nombre(reto, nombres["retos"]) if reto else "Ninguno a medias",
                          len(p.terminados), minutos(p.total)])
        quedaron = Counter(f[2] for f in filas)
        t += ["", "## Partidas sin completar", "", "No entran en los datos anteriores. «Interrumpida» es una partida que se cerró sin abandonarla.", "",
              tabla(["Partida", "Estado", "Reto en que se quedó", "Retos terminados", "Tiempo"], filas),
              "", "Dónde se quedaron: " + ", ".join("%s (%d)" % par for par in orden_de_errores(quedaron)) + "."]
    t += ["", "## Cómo leerlo", "",
          "- El acierto a la primera es lo que mejor indica qué se sabe. El acierto final depende de los intentos."]
    if formato in ("v3", "v2-escape"):
        t.append("- El tiempo de un reto va desde que se estudia por primera vez hasta que se termina. Incluye lo que se haga entre medias, también otros retos.")
    t += ["- La confianza es lo que cada persona cree saber, no lo que sabe.",
          "- Con pocas partidas, una sola cambia mucho los porcentajes.", ""]
    (salida / "informe.md").write_text("\n".join(t), encoding="utf-8")
    return completas, otras


def leer_todas(entradas, avisar=print):
    """Una partida por identificador. Si está repetida, vale el CSV con más filas."""
    partidas = {}
    for ruta in buscar(entradas):
        try:
            p = Partida(ruta, *leer_partida(ruta))
        except (NoEsUnaPartida, OSError, csv.Error) as motivo:
            avisar("AVISO: se ignora %s: %s." % (ruta.name, motivo))
            continue
        otra = partidas.get(p.id)
        if otra:
            avisar("AVISO: %s y %s son la misma partida: se usa el más completo." % (otra.ruta.name, ruta.name))
            if len(p.filas) <= len(otra.filas):
                continue
        partidas[p.id] = p
    return list(partidas.values())


def main():
    argumentos = argparse.ArgumentParser(description="Resume los CSV de una clase, uno por partida.")
    argumentos.add_argument("entradas", nargs="+", help="carpetas o archivos CSV")
    argumentos.add_argument("--salida", type=Path, required=True, help="carpeta del informe")
    argumentos.add_argument("--juego", help="carpeta con juego.yaml, para poner los nombres")
    opciones = argumentos.parse_args()
    partidas = leer_todas(opciones.entradas)
    if not partidas:
        sys.exit("No hay ninguna partida que analizar.")
    nombres = leer_nombres(opciones.juego)
    grupos = {}
    for p in partidas:
        grupos.setdefault((p.juego, p.formato, p.modo), []).append(p)
    for clave, grupo in sorted(grupos.items()):
        carpeta = opciones.salida
        if len(grupos) > 1:
            carpeta = carpeta / re.sub(r"[^\w-]+", "-", "-".join(x for x in clave if x))
        completas, otras = escribir_grupo(grupo, carpeta, nombres)
        print("%s (%s): %d completadas y %d sin completar. Informe en %s" % (clave[0], FORMATOS[clave[1]], len(completas), len(otras), carpeta / "informe.md"))


if __name__ == "__main__":
    main()
