"""Cuánto ocupa un texto en pantalla, sin abrir Ren'Py. Independiente de Ren'Py.

Los anchos son los que dibuja Ren'Py 8.6.2 con DejaVu Sans, medidos letra a letra. No se pueden
calcular a partir del tamaño, porque cada letra se ajusta a píxeles enteros. Si se usa un tamaño
nuevo, hay que medirlo comparando estas cuentas con lo que dibuja Ren'Py.
"""
from marcas import CODIGO, MAXIMO_SIN_PARTIR

LETRAS = ' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~\xa0¡¿ºª·«»áéíóúüñçÁÉÍÓÚÜÑÇàèìòùâêîôû–—‑“”‘’…•×÷±²³°€£≤≥≠≈→←↔∞√∑µπαβγδεθλσωΔΩ½¼✓'
# Un dígito en base 36 por letra, en el orden de LETRAS.
ANCHOS = {
    17: "578eahd5679f5656bbbbbbbbbb66efe9hcccebadd55bafdebecbacchcac667e99bcabb7bb55a5hbbcb898baeaa9b6be579885abbb5bbbbacb5eccdcbb5bbbb5bb9h68955ibeff679bbeeeeeelebbbbbbbb9babecehhe",
    19: "689fdie6879g6766cccccccccc66gggajeddfcbff66dbhffbfdccedjdcd867gaaccacc7cc66b6jcccc9a8dbgbbac6cg68a986bccc6cddcaec6feefdcc6cdcc6cdaj7aa65icggg77accggggggogcddcccccacbcfdfiig",
    20: "68aiejf688ah6767dddddddddd66hhhakfdefccgf66dchffcfeccfekece878haacdbdc8dd66c6kdcdd9a9dcgccbc7dh68a996ddcc6cdddbfc6ffffecc6cdcc6cdak7ba67kchhh88addhhhhhhphdddcddccaccdgegkkh",
    21: "78aiekg688bh6867dddddddddd66hhhbkfefgdcgg66eciggdgfddgelece878ibbddbdd8de66c6keddd9b9echccbe8eh78ba96dddd6deeebfd6ggggfdd6dedd6deal8bb77kcihh88addiiiiiiqideedeeddbdcdhegkli",
    24: "8abkfnj799bl8888ffffffffff88llldphggifdii77fekiieigffhgogeg989kccefdff9ff77e7ofeffacafekeecf8fl8adac8feef7efffdhf7ihhigef7efef7efco8cc77ofklla9bffkkkkkkukfgffgfeeeeeflgionk",
}
ANCHOS = {tamano: dict(zip(LETRAS, (int(d, 36) for d in anchos))) for tamano, anchos in ANCHOS.items()}
ALTO_LINEA = {14: 17, 15: 18, 16: 19, 17: 21, 18: 22, 19: 23, 20: 24, 21: 25, 24: 29}
# Ancho de un carácter de DejaVu Sans Mono respecto al tamaño de la letra.
ANCHO_CARACTER = 0.6021


def ancho_caracter(tamano):
    """Ren'Py ajusta cada carácter a píxeles enteros: a tamaño 16 ocupa 10 y no 9,63."""
    exacto = tamano * ANCHO_CARACTER
    return max(exacto, round(exacto))


def _letras(texto, tamano, es_codigo):
    """[(letra, ancho, se puede partir la línea después)], con el `código` ya en su letra."""
    mono, normal = round(tamano * ANCHO_CARACTER), ANCHOS[tamano]
    resultado = []
    for n, trozo in enumerate([texto] if es_codigo else CODIGO.split(texto)):
        codigo = es_codigo or n % 2
        # Como en `marcas.py`: un trozo corto de código no se parte.
        junto = n % 2 and len(trozo) <= MAXIMO_SIN_PARTIR
        for i, letra in enumerate(trozo):
            siguiente = trozo[i + 1:i + 2]
            corte = not junto and letra == " " or letra in "-/" and not n % 2 and siguiente.isalpha()
            resultado.append((letra, mono if codigo else normal.get(letra, tamano), corte))
    return resultado


def ancho(texto, tamano, es_codigo=False):
    """Píxeles que ocupa un texto en una sola línea."""
    return sum(a for _letra, a, _corte in _letras(texto, tamano, es_codigo))


def partir(texto, tamano, maximo, es_codigo=False):
    """El ancho de cada línea al partir el texto por palabras."""
    anchos = []
    for parrafo in str(texto).split("\n"):
        # `linea` y `palabra` cuentan el espacio del final; `visto`, no.
        linea = palabra = visto = 0
        for letra, a, corte in _letras(parrafo, tamano, es_codigo):
            palabra += a
            fin = palabra - (a if letra == " " else 0)
            if linea and linea + fin > maximo:
                anchos.append(visto)
                linea = 0
            if corte:
                visto = linea + fin
                linea, palabra = linea + palabra, 0
        anchos.append(linea + palabra)
    return anchos


def lineas(texto, tamano, maximo, es_codigo=False):
    return len(partir(texto, tamano, maximo, es_codigo))


def ancho_partido(texto, tamano, maximo, es_codigo=False):
    """El de la línea más larga: un botón con el texto partido se ajusta a ella."""
    return min(maximo, max(partir(texto, tamano, maximo, es_codigo)))


def alto(texto, tamano, maximo, es_codigo=False):
    return lineas(texto, tamano, maximo, es_codigo) * ALTO_LINEA[tamano]
