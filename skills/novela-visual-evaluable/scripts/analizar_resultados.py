"""Resume los CSV de una clase (uno por partida) generados por el juego.

Uso:
    python analizar_resultados.py <carpeta_o_ficheros_csv...> --salida <carpeta_informe>
                                  [--conceptos 01_analisis.md] [--incluir-incompletas]

Genera en --salida:
  partidas.csv     una fila por partida: estado, tiempos, aciertos, confianza pre/post
  preguntas.csv    por pregunta: alumnos, % acierto a la primera, intentos medios,
                   reparto de la PRIMERA opción elegida (detecta distractores)
  conceptos.csv    por concepto: % acierto a la primera, tiempo medio, confianza pre/post
                   y cambio medio EMPAREJADO (solo partidas con pre y post)
  encuesta.csv     medias de los ítems de experiencia y reparto de la dificultad
  abiertas.md      respuestas abiertas (dudas, mejoras) sin editar
  informe.md       resumen legible para el profesorado, con sus limitaciones

Solo biblioteca estándar. Acepta el esquema v2 (novela-visual-evaluable) y el v1
(escape-room-docente); las columnas ausentes se tratan como vacías.
"""
import argparse
import csv
import glob
import os
import re
import statistics
import sys
from collections import Counter, OrderedDict, defaultdict


def leer_csvs(rutas):
    ficheros = []
    for r in rutas:
        if os.path.isdir(r):
            ficheros += sorted(glob.glob(os.path.join(r, "**", "*.csv"), recursive=True))
        else:
            ficheros += sorted(glob.glob(r))
    partidas = OrderedDict()
    for f in ficheros:
        with open(f, encoding="utf-8-sig", newline="") as fh:
            filas = list(csv.DictReader(fh, delimiter=";"))
        if not filas or "partida_id" not in filas[0] or "evento" not in filas[0]:
            print(f"AVISO: {f} no parece un CSV del juego; se ignora.")
            continue
        for fila in filas:
            partidas.setdefault(fila["partida_id"], []).append(fila)
    return partidas


def num(x):
    try:
        return float(str(x).replace(",", "."))
    except (TypeError, ValueError):
        return None


def media(valores):
    v = [x for x in valores if x is not None]
    return round(statistics.mean(v), 2) if v else ""


def pct(a, b):
    return round(100.0 * a / b, 1) if b else ""


def nombres_conceptos(ruta):
    """Lee 'c01 | Nombre' de la tabla de 01_analisis.md (opcional)."""
    res = {}
    if not ruta or not os.path.exists(ruta):
        return res
    for linea in open(ruta, encoding="utf-8"):
        m = re.match(r"\|\s*(c\d+)\s*\|\s*([^|]+?)\s*\|", linea)
        if m:  # la primera tabla (conceptos clave) manda; otras tablas reutilizan los ids
            res.setdefault(m.group(1), m.group(2).replace("`", ""))
    return res


def analizar(partidas, incluir_incompletas):
    filas_partidas = []
    preg = defaultdict(lambda: {"concepto": "", "alumnos": 0, "primera_ok": 0, "intentos": [],
                                "primeras": Counter(), "textos": {}, "finales_ok": 0, "correcta_op": None})
    tiempos_reto = defaultdict(list)
    conf = defaultdict(lambda: {"pre": [], "post": [], "cambio": []})
    experiencia = defaultdict(list)
    dificultad = Counter()
    abiertas = defaultdict(list)
    estados = Counter()

    for pid, filas in partidas.items():
        estado = filas[-1].get("estado_partida", "")
        estados[estado] += 1
        if estado != "completada" and not incluir_incompletas:
            continue
        eventos = {f["evento"]: f for f in filas}
        t_ini = num(eventos.get("inicio_juego", {}).get("tiempo_total_s"))
        t_fin = num(eventos.get("fin_juego", {}).get("tiempo_total_s"))
        t_juego = round(t_fin - t_ini, 1) if t_ini is not None and t_fin is not None else ""
        t_total = num(filas[-1].get("tiempo_total_s"))

        pre, post = {}, {}
        por_pregunta = OrderedDict()
        for f in filas:
            ev, dec = f["evento"], f.get("decision", "")
            if ev == "fin_reto" and f.get("reto"):
                t = num(f.get("tiempo_reto_s"))
                if t is not None:
                    tiempos_reto[(pid, f["reto"])].append(t)
            if ev == "encuesta" and "." in dec:
                fase, clave = dec.split(".", 1)
                valor = f.get("opcion", "")
                if clave in ("dudas", "mejoras") or (num(valor) is None and valor):
                    if valor.strip():
                        abiertas[clave].append(valor.strip())
                elif fase == "pre":
                    pre[clave] = num(valor)
                elif fase == "post":
                    post[clave] = num(valor)
            if ev == "respuesta" and f.get("correcta", "") != "":
                por_pregunta.setdefault(dec, []).append(f)

        aciertos_primera = 0
        for dec, intentos in por_pregunta.items():
            p = preg[dec]
            p["concepto"] = intentos[0].get("reto", "")
            p["alumnos"] += 1
            primera = intentos[0]
            p["primeras"][primera.get("opcion", "")] += 1
            for i in intentos:
                p["textos"].setdefault(i.get("opcion", ""), i.get("texto_opcion", ""))
                if i.get("correcta") == "1" and i.get("opcion") not in ("", "texto"):
                    p["correcta_op"] = i.get("opcion")
            if primera.get("correcta") == "1":
                p["primera_ok"] += 1
                aciertos_primera += 1
            if any(i.get("correcta") == "1" for i in intentos):
                p["finales_ok"] += 1
            p["intentos"].append(len(intentos))

        for clave, v in pre.items():
            conf[clave]["pre"].append(v)
            if clave in post and v is not None and post[clave] is not None:
                conf[clave]["cambio"].append(post[clave] - v)
        for clave, v in post.items():
            if clave == "dificultad":
                dificultad[int(v) if v is not None else ""] += 1
            elif clave in pre:
                conf[clave]["post"].append(v)
            else:
                experiencia[clave].append(v)

        fila = OrderedDict(partida_id=pid, alias=filas[0].get("alias", ""), modo=filas[0].get("modo", ""),
                           estado=estado, tiempo_juego_s=t_juego, tiempo_total_s=t_total if t_total is not None else "",
                           preguntas=len(por_pregunta), aciertos_primera=aciertos_primera)
        for clave in sorted(set(pre) | set(post)):
            if clave in pre:
                fila["pre." + clave] = pre[clave]
            if clave in post:
                fila["post." + clave] = post[clave]
        filas_partidas.append(fila)

    return dict(partidas=filas_partidas, preguntas=preg, tiempos_reto=tiempos_reto, confianza=conf,
                experiencia=experiencia, dificultad=dificultad, abiertas=abiertas, estados=estados)


def escribir_csv(ruta, filas, campos=None):
    campos = campos or (list(OrderedDict.fromkeys(k for f in filas for k in f)) if filas else ["sin_datos"])
    with open(ruta, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campos, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(filas)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entradas", nargs="+")
    ap.add_argument("--salida", required=True)
    ap.add_argument("--conceptos", help="01_analisis.md para poner nombre a los conceptos")
    ap.add_argument("--incluir-incompletas", action="store_true", help="incluye partidas interrumpidas")
    a = ap.parse_args()

    partidas = leer_csvs(a.entradas)
    if not partidas:
        sys.exit("No se han encontrado CSV del juego.")
    r = analizar(partidas, a.incluir_incompletas)
    nombres = nombres_conceptos(a.conceptos)
    os.makedirs(a.salida, exist_ok=True)

    escribir_csv(os.path.join(a.salida, "partidas.csv"), r["partidas"])

    filas_preg = []
    for dec, p in sorted(r["preguntas"].items(), key=lambda kv: (kv[1]["concepto"], kv[0])):
        reparto = ", ".join(f"{op}:{n}" for op, n in p["primeras"].most_common())
        frecuente_mal = next((op for op, _ in p["primeras"].most_common()
                              if op not in ("", "texto") and op != p.get("correcta_op")), "")
        filas_preg.append(OrderedDict(
            pregunta=dec, concepto=p["concepto"], alumnos=p["alumnos"],
            pct_acierto_primera=pct(p["primera_ok"], p["alumnos"]),
            pct_acierto_final=pct(p["finales_ok"], p["alumnos"]),
            intentos_medios=media(p["intentos"]), reparto_primera_opcion=reparto,
            distractor_mas_elegido=frecuente_mal,
            texto_distractor=p["textos"].get(frecuente_mal, "") if frecuente_mal else ""))
    escribir_csv(os.path.join(a.salida, "preguntas.csv"), filas_preg)

    por_concepto = defaultdict(lambda: [0, 0])
    for f in filas_preg:
        c = por_concepto[f["concepto"]]
        p = r["preguntas"][f["pregunta"]]
        c[0] += p["primera_ok"]
        c[1] += p["alumnos"]
    tiempos = defaultdict(list)
    for (pid, reto), ts in r["tiempos_reto"].items():
        tiempos[reto].append(sum(ts))
    conceptos = sorted(set(por_concepto) | {k for k in r["confianza"] if re.fullmatch(r"c\d+", k)})
    filas_conc = []
    for c in conceptos:
        ok, tot = por_concepto.get(c, [0, 0])
        cf = r["confianza"].get(c, {"pre": [], "post": [], "cambio": []})
        filas_conc.append(OrderedDict(
            concepto=c, nombre=nombres.get(c, ""), respuestas=tot, pct_acierto_primera=pct(ok, tot),
            tiempo_medio_s=media(tiempos.get(c, [])), confianza_pre=media(cf["pre"]),
            confianza_post=media(cf["post"]), cambio_emparejado=media(cf["cambio"]), n_emparejado=len(cf["cambio"])))
    escribir_csv(os.path.join(a.salida, "conceptos.csv"), filas_conc)

    filas_enc = [OrderedDict(item=k, media=media(v), n=len([x for x in v if x is not None]))
                 for k, v in r["experiencia"].items()]
    for nivel, etiqueta in enumerate(["Muy baja", "Baja", "Adecuada", "Alta", "Muy alta"], 1):
        filas_enc.append(OrderedDict(item="dificultad: " + etiqueta, media="", n=r["dificultad"].get(nivel, 0)))
    escribir_csv(os.path.join(a.salida, "encuesta.csv"), filas_enc)

    with open(os.path.join(a.salida, "abiertas.md"), "w", encoding="utf-8") as fh:
        fh.write("# Respuestas abiertas\n\n")
        for clave, textos in r["abiertas"].items():
            fh.write(f"## {clave} ({len(textos)})\n\n")
            for t in textos:
                fh.write("- " + t.replace("\n", " ") + "\n")
            fh.write("\n")

    completas = sum(1 for f in r["partidas"] if f["estado"] == "completada")
    t_juego = [f["tiempo_juego_s"] for f in r["partidas"] if f["tiempo_juego_s"] != ""]
    with open(os.path.join(a.salida, "informe.md"), "w", encoding="utf-8") as fh:
        fh.write("# Informe de resultados\n\n")
        fh.write(f"- Partidas encontradas: {sum(r['estados'].values())} ({dict(r['estados'])}).\n")
        fh.write(f"- Analizadas: {len(r['partidas'])} ({completas} completadas).\n")
        if t_juego:
            fh.write(f"- Tiempo de juego (sin encuestas): mediana {round(statistics.median(t_juego) / 60, 1)} min, "
                     f"mín. {round(min(t_juego) / 60, 1)}, máx. {round(max(t_juego) / 60, 1)}.\n")
        fh.write("\n## Por concepto\n\n| Concepto | Acierto a la primera | Tiempo medio | Confianza pre → post (cambio emparejado, n) |\n|---|---|---|---|\n")
        for f in filas_conc:
            nombre = (f["concepto"] + " " + f["nombre"]).strip()
            fh.write(f"| {nombre} | {f['pct_acierto_primera']} % | {f['tiempo_medio_s']} s | "
                     f"{f['confianza_pre']} → {f['confianza_post']} ({f['cambio_emparejado']}, n={f['n_emparejado']}) |\n")
        fh.write("\n## Preguntas con más dificultad (acierto a la primera < 50 %)\n\n")
        dificiles = [f for f in filas_preg if f["pct_acierto_primera"] != "" and f["pct_acierto_primera"] < 50]
        if not dificiles:
            fh.write("Ninguna.\n")
        for f in dificiles:
            fh.write(f"- **{f['pregunta']}** ({f['concepto']}): {f['pct_acierto_primera']} % a la primera. "
                     f"Distractor más elegido: {f['distractor_mas_elegido']} — {f['texto_distractor']}\n")
        fh.write("\n## Cómo leer estos datos\n\n"
                 "- El acierto a la primera es el mejor indicador de comprensión; el acierto final depende de los reintentos.\n"
                 "- La confianza es autopercepción, no conocimiento. El cambio solo se calcula con partidas que tienen pre y post.\n"
                 "- Los tiempos incluyen lectura y pausas. Con pocos alumnos, las diferencias no permiten conclusiones causales.\n"
                 "- El distractor más elegido señala el error conceptual más frecuente: buen punto de partida para la siguiente clase.\n")
    print(f"Informe escrito en {a.salida} ({len(r['partidas'])} partidas analizadas).")


if __name__ == "__main__":
    main()
