"""Corrección del tipo `diagrama-estados`: la respuesta se prueba en el simulador.

Independiente de Ren'Py. Lo usan el juego y lector.py. No hay lista de respuestas
correctas: lo es cualquier diagrama que supere todos los casos.
"""
import correccion
import maquina_estados

TIPO = "diagrama-estados"


def transiciones(paso, respuesta):
    return maquina_estados.aplicar_piezas(paso["diagrama"]["transiciones"], paso["piezas"], respuesta)


def probar(paso, respuesta):
    """[(caso, correcto, motivo)] del banco de pruebas."""
    return maquina_estados.ejecutar_banco(transiciones(paso, respuesta), paso["diagrama"]["inicial"], paso["casos"], paso.get("frases_total"))


def clasificar(paso, respuesta):
    """El primer error previsto cuyas piezas coinciden; cada una admite varias opciones."""
    for error in paso["errores"]:
        if all(respuesta[ranura] in opciones for ranura, opciones in error["cuando"].items()):
            return error["error"]
    return paso.get("otros") or "otro"


def corregir(paso, respuesta):
    correcta = all(bien for _caso, bien, _motivo in probar(paso, respuesta))
    texto = "; ".join("%s → %s: %s" % (t["origen"], t["destino"], maquina_estados.etiqueta(t, 1))
                      for t in transiciones(paso, respuesta) if t["id"] in paso["piezas"])
    return correcta, "" if correcta else clasificar(paso, respuesta), ",".join("%s=%d" % par for par in sorted(respuesta.items())), texto


def legible(paso, respuesta):
    """Las transiciones que se pueden cambiar, una por línea."""
    return "\n".join("%s → %s: %s" % (t["origen"], t["destino"], maquina_estados.etiqueta(t, 1) or "sin evento")
                     for t in transiciones(paso, respuesta) if t["id"] in paso["piezas"])


def explicar(paso, respuesta):
    """Los casos del banco de pruebas, con el motivo de los que fallan."""
    return "\n".join("✓ " + caso if bien else "✗ %s: %s" % (caso, motivo) for caso, bien, motivo in probar(paso, respuesta))


correccion.registrar(TIPO, corregir=corregir, legible=legible, explicar=explicar)
