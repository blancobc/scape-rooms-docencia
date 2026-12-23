"""Resumen de resultados que se ve después de la encuesta final. Independiente de Ren'Py.

En adquisición dice cómo ha ido cada concepto. En repaso añade, de cada paso fallado, la
explicación de los errores cometidos y, de cada reto, la solución razonada.
"""
import correccion

ESTADOS = dict(superado="Superado", no_superado="No superado", sin_terminar="Sin terminar")


def estado_reto(partida, reto):
    if reto not in partida.retos:
        return "sin_terminar"
    return "superado" if partida.superado(reto) else "no_superado"


def errores_de(paso, fallos):
    """Las respuestas falladas, juntas las que tienen la misma explicación. En la última se señala
    lo que estaba mal."""
    grupos = []
    for numero, fallo in enumerate(fallos, 1):
        explicacion = correccion.explicacion_resumen(paso, fallo["respuesta"], fallo["error"])
        marcas = correccion.marcas_de_fallo(paso, fallo["respuesta"], True) if numero == len(fallos) else None
        mal = marcas["mal"] if marcas else []
        dada = dict(numero=numero, respuesta=fallo["respuesta"], mal=mal, texto=correccion.legible(paso, fallo["respuesta"], mal))
        for grupo in grupos:
            if grupo["explicacion"] == explicacion:
                grupo["respuestas"].append(dada)
                break
        else:
            grupos.append(dict(respuestas=[dada], explicacion=explicacion))
    for grupo in grupos:
        numeros = [d["numero"] for d in grupo["respuestas"]]
        if len(fallos) == 1:
            grupo["titulo"] = "Tu respuesta"
        elif len(numeros) == len(fallos):
            grupo["titulo"] = "Tus dos respuestas" if len(fallos) == 2 else "Tus respuestas"
        else:
            grupo["titulo"] = "Respuesta " + " y ".join(str(n) for n in numeros)
    return grupos


def resumen_reto(partida, reto):
    datos = partida.juego["retos"][reto]
    r = dict(id=reto, titulo=datos["titulo"], estado=estado_reto(partida, reto), pasos=[], solucion="",
             fallos=sum(len(partida.fallos.get((reto, n), ())) for n in range(len(datos["pasos"]))))
    if not partida.repaso:
        return r
    r["solucion"] = datos["solucion"]
    for n, paso in enumerate(datos["pasos"]):
        fallos = partida.fallos.get((reto, n))
        if fallos:
            r["pasos"].append(dict(numero=n + 1, de=len(datos["pasos"]), paso=paso, errores=errores_de(paso, fallos),
                                   agotado=partida.agotado(reto, n)))
    return r


def detalle(estado, fallos):
    cuantos = "1 fallo" if fallos == 1 else "%d fallos" % fallos
    if estado == "superado" and not fallos:
        return "Superado a la primera"
    return ESTADOS[estado] + (" · " + cuantos if fallos else "")


def resumen(partida):
    """Un elemento por concepto, en el orden de juego.yaml."""
    conceptos = []
    for i, concepto in partida.juego["conceptos"].items():
        retos = [resumen_reto(partida, r) for r, d in partida.juego["retos"].items() if d["concepto"] == i]
        estados = {r["estado"] for r in retos}
        estado = next((e for e in ("no_superado", "sin_terminar") if e in estados), "superado")
        conceptos.append(dict(id=i, nombre=concepto["nombre"], estado=estado, retos=retos,
                              detalle=detalle(estado, sum(r["fallos"] for r in retos))))
    return conceptos
