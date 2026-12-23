"""Medidas del material y de los pasos de un reto. Independiente de Ren'Py.

Las usan la pantalla y `comprobar_juego.py`, para que coincidan.
"""
import correccion
import medidas_texto
from marcas import sin_marcas
from medidas_texto import ancho_caracter

ANCHO, ALTO = 540, 590
# Sin soporte hay más sitio: caben 50 caracteres a tamaño 16.
ANCHO_LIBRE = 550
TAMANO_CODIGO = 16
TAMANO_CODIGO_MINIMO = 14


def caja(material):
    """(ancho, alto, márgenes) del soporte ajustado al hueco, en píxeles."""
    soporte = material.get("soporte")
    if not soporte:
        return ANCHO_LIBRE, ALTO, (24, 20, 24, 20)
    ancho, alto = soporte["tamano"]
    escala = min(ANCHO / ancho, ALTO / alto)
    ancho, alto = int(ancho * escala), int(alto * escala)
    izquierda, arriba, derecha, abajo = soporte["margen"]
    return ancho, alto, (int(ancho * izquierda), int(alto * arriba), int(ancho * derecha), int(alto * abajo))


def ancho_util(material):
    ancho, _alto, margen = caja(material)
    return ancho - margen[0] - margen[2]


def ancho_codigo(texto, tamano):
    """Píxeles que ocupa la línea más larga, con uno de holgura."""
    return int(max(len(linea) for linea in texto.splitlines()) * ancho_caracter(tamano)) + 1


def codigo(material):
    """(tamaño de letra, cabe). El código no se parte: se reduce la letra hasta el
    mínimo legible y, si aun así no cabe, se desplaza en horizontal."""
    util = ancho_util(material)
    tamano = material.get("tamano_texto", TAMANO_CODIGO)
    minimo = min(tamano, TAMANO_CODIGO_MINIMO)
    while tamano > minimo and ancho_codigo(material["texto"], tamano) > util:
        tamano -= 1
    return tamano, ancho_codigo(material["texto"], tamano) <= util


def caracteres_por_linea(material):
    return int((ancho_util(material) - 1) / ancho_caracter(TAMANO_CODIGO_MINIMO))


# `senalar`: cada línea que se pulsa tiene que ser cómoda en una pantalla táctil.
ALTO_PULSABLE = 32
# El número de línea y la marca van en el margen, para no quitar sitio al código.
ANCHO_NUMERO = 24
ALTO_TITULO = 34


def alto_util(material):
    _ancho, alto, margen = caja(material)
    return alto - margen[1] - margen[3]


def para_senalar(material):
    """El código que se pulsa va siempre a tamaño 16. Si no cabe en el soporte y sin él
    sí, o al menos hay más ancho, se muestra en el panel sin soporte."""
    if material["tipo"] != "codigo" or not material.get("soporte"):
        return material
    libre = {k: v for k, v in material.items() if k != "soporte"}
    if not cabe_a_lo_ancho(material) or (not cabe_a_lo_alto(material) and cabe_a_lo_alto(libre)):
        return libre
    return material


def cabe_a_lo_ancho(material):
    return ancho_codigo(material["texto"], TAMANO_CODIGO) <= ancho_util(material)


def cabe_a_lo_alto(material):
    titulo = ALTO_TITULO if material.get("titulo") else 0
    return titulo + ALTO_PULSABLE * len(material["texto"].splitlines()) <= alto_util(material)


def ajustar(tamano, ancho, alto):
    """(ancho, alto, escala) de una imagen dentro de un hueco, sin deformarla."""
    escala = min(ancho / tamano[0], alto / tamano[1])
    return int(tamano[0] * escala), int(tamano[1] * escala), escala


def imagen(material):
    """La imagen de un material, con sitio para el título y el texto."""
    return ajustar(material["tamano"], ancho_util(material), alto_util(material) - 60)


# `completar`: hueco del panel derecho.
ANCHO_PLANTILLA = 610
ALTO_IMAGEN_PLANTILLA = 330
MARGEN_HUECO = 10
ALTO_HUECO = 34


def ancho_hueco(piezas, tamano):
    """El hueco mide desde el principio lo que la pieza más larga: el código no se mueve."""
    return max(44, max(ancho_codigo(p or "nada", tamano) for p in piezas) + 2 * MARGEN_HUECO)


def ancho_linea(linea, huecos, tamano):
    return sum(huecos[v] if clase == "hueco" else ancho_codigo(v, tamano) for palabra in linea for clase, v in palabra)


def plantilla_codigo(paso):
    """(tamaño de letra, cabe) del código con huecos."""
    for tamano in range(TAMANO_CODIGO, TAMANO_CODIGO_MINIMO - 1, -1):
        huecos = {h["id"]: ancho_hueco(h["piezas"], tamano) for h in paso["huecos"]}
        if max(ancho_linea(linea, huecos, tamano) for linea in paso["plantilla"]) <= ANCHO_PLANTILLA:
            return tamano, True
    return TAMANO_CODIGO_MINIMO, False


# El paso: pregunta, aviso de error si lo hay y respuesta, uno debajo de otro.
ANCHO_PASO, ALTO_PASO = 615, 500
SEPARACION_PASO = 16
ANCHO_AVISO, MARGEN_AVISO = 583, 10
TAMANO_AVISO, TAMANO_AVISO_ANTERIOR = 21, 17
TAMANO_AYUDA = 17


def alto_aviso(aviso, repaso):
    """Se reserva el sitio del mayor de sus dos textos: el actual y el de la respuesta anterior."""
    return 2 * MARGEN_AVISO + max(medidas_texto.alto(aviso, TAMANO_AVISO, ANCHO_AVISO),
                                  medidas_texto.alto(correccion.aviso_anterior(aviso, repaso), TAMANO_AVISO_ANTERIOR, ANCHO_AVISO))


def aviso_mas_alto(paso, repaso):
    """En repaso el aviso no lleva la explicación, que se lee al final."""
    return max(alto_aviso(a, repaso) for a in correccion.avisos_de_error(paso, repaso))


def alto_paso(paso, repaso=False, con_aviso=True):
    """Lo que ocupa el paso entero. Con aviso, el más largo que puede salir."""
    aviso = aviso_mas_alto(paso, repaso) + SEPARACION_PASO if con_aviso else 0
    respuesta = {"tabla": alto_tabla, "completar": alto_completar, "ordenar": alto_ordenar}[paso["tipo"]](paso, repaso, con_aviso)
    return medidas_texto.alto(paso["pregunta"], 24, ANCHO_PASO) + SEPARACION_PASO + aviso + respuesta


def filas_de_botones(anchos, separacion, maximo=ANCHO_PASO):
    """Los botones que van en cada línea, como índices. El que no cabe pasa a la siguiente."""
    filas, usado = [], 0
    for n, ancho in enumerate(anchos):
        if filas and usado + separacion + ancho <= maximo:
            filas[-1].append(n)
            usado += separacion + ancho
        else:
            filas.append([n])
            usado = ancho
    return filas


# `tabla`
ANCHO_TABLA = 610
MARGEN_OPCION = 14  # a cada lado del texto
SEPARACION_OPCIONES = 8
SEPARACION_LINEAS_OPCIONES = 6
NORMAL = dict(entre_filas=SEPARACION_PASO, bajo_texto=6, margen_opcion=8)
# Si así no cabe con el aviso, las filas se juntan. Los botones siguen midiendo más de 32 px.
JUNTA = dict(entre_filas=11, bajo_texto=2, margen_opcion=4)


def opciones_en_linea(paso):
    """Con opciones cortas, como Sí y No, van junto al texto: caben más filas sin desplazarse."""
    return sum(len(sin_marcas(o)) + 4 for o in paso["opciones"]) <= 14


def filas_cortas(paso):
    """También van en línea si el texto de las filas es muy corto y cabe todo a lo ancho."""
    opciones = sum(len(sin_marcas(o)) for o in paso["opciones"]) * 12 + 36 * len(paso["opciones"])
    return opciones + 14 + ancho_filas_cortas(paso) <= ANCHO_TABLA


def ancho_filas_cortas(paso):
    return 12 * max((len(sin_marcas(f["texto"])) for f in paso["filas"]), default=0)


def tamano_opcion(paso):
    return 19 if filas_cortas(paso) and not opciones_en_linea(paso) else 21


def _alto_tabla(paso, medidas):
    en_linea = opciones_en_linea(paso) or filas_cortas(paso)
    ancho_texto = ANCHO_TABLA
    if en_linea:
        ancho_texto = 440 if opciones_en_linea(paso) else ancho_filas_cortas(paso)
    tamano = tamano_opcion(paso)
    maximo = ANCHO_PASO - (ancho_texto + 14 if en_linea else 0)
    interior = maximo - 2 * MARGEN_OPCION
    anchos = [medidas_texto.ancho_partido(o, tamano, interior) + 2 * MARGEN_OPCION for o in paso["opciones"]]
    altos = [medidas_texto.alto(o, tamano, interior) + 2 * medidas["margen_opcion"] for o in paso["opciones"]]
    lineas = filas_de_botones(anchos, SEPARACION_OPCIONES, maximo)
    opciones = sum(max(altos[n] for n in linea) for linea in lineas) + SEPARACION_LINEAS_OPCIONES * (len(lineas) - 1)
    textos = [medidas_texto.alto(f["texto"], 20, ancho_texto, paso.get("codigo")) for f in paso["filas"]]
    if en_linea:
        return sum(max(t, opciones) for t in textos) + 8 * (len(textos) - 1)
    return sum(textos) + len(textos) * (medidas["bajo_texto"] + opciones) + medidas["entre_filas"] * (len(textos) - 1)


def medidas_tabla(paso, repaso):
    """Las de siempre si el paso cabe con su aviso más largo; si no, las juntas. No dependen de si
    el aviso está a la vista: al fallar, los botones no cambian de tamaño."""
    # Con el material de una extensión la pantalla es otra, y sus medidas también.
    if paso.get("pantalla") or opciones_en_linea(paso) or filas_cortas(paso):
        return NORMAL
    fijo = medidas_texto.alto(paso["pregunta"], 24, ANCHO_PASO) + 2 * SEPARACION_PASO + aviso_mas_alto(paso, repaso)
    return NORMAL if fijo + _alto_tabla(paso, NORMAL) <= ALTO_PASO else JUNTA


def alto_tabla(paso, repaso, _con_aviso):
    return _alto_tabla(paso, medidas_tabla(paso, repaso))


# `completar`: la plantilla, la frase de ayuda y las piezas del hueco elegido.
ANCHO_MINIMO_HUECO = 90
ANCHO_MAXIMO_HUECO = 560
ANCHO_MAXIMO_PIEZA = 600
SEPARACION_PIEZAS = 8


def alto_piezas(hueco, es_codigo):
    interior = ANCHO_MAXIMO_PIEZA - 2 * MARGEN_OPCION
    # La pieza vacía se ve como «nada», con la letra normal.
    piezas = [(p or "nada", es_codigo and bool(p)) for p in hueco["piezas"]]
    anchos = [medidas_texto.ancho_partido(p, 20, interior, c) + 2 * MARGEN_OPCION for p, c in piezas]
    altos = [medidas_texto.alto(p, 20, interior, c) + 16 for p, c in piezas]
    lineas = filas_de_botones(anchos, SEPARACION_PIEZAS)
    return sum(max(altos[n] for n in linea) for linea in lineas) + SEPARACION_PIEZAS * (len(lineas) - 1)


def rellenos(paso):
    """Maneras de llenar los huecos con las piezas más largas: {hueco: pieza}. En una lista común
    cada pieza se usa una vez, así que se prueba la más larga en cada sitio."""
    def largo(pieza):
        return medidas_texto.ancho(pieza or "nada", 21)

    ids = [h["id"] for h in paso["huecos"]]
    if paso.get("comunes") and not paso.get("repetir") and ids:
        largas = sorted(paso["huecos"][0]["piezas"], key=largo, reverse=True)
        return [dict(zip(ids[n:] + ids[:n], largas)) for n in range(len(ids))]
    return [{h["id"]: max(h["piezas"], key=largo) for h in paso["huecos"]}]


def alto_plantilla(paso, puestas):
    """El texto o el código con los huecos llenos."""
    if paso["codigo"]:
        # El código no se parte y el hueco mide siempre lo que su pieza más larga.
        altos = [0 if not linea else ALTO_HUECO if any(c == "hueco" for palabra in linea for c, _v in palabra) else ALTO_HUECO - 6
                 for linea in paso["plantilla"]]
        separacion = 2
    else:
        separacion = 8
        altos = []
        for linea in paso["plantilla"]:
            anchos, suyos = [], []
            for palabra in linea:
                ancho, alto = 0, ALTO_HUECO
                for clase, valor in palabra:
                    if clase == "hueco":
                        pieza = puestas.get(valor) or "nada"
                        interior = ANCHO_MAXIMO_HUECO - 2 * MARGEN_HUECO
                        ancho += max(ANCHO_MINIMO_HUECO, medidas_texto.ancho_partido(pieza, 21, interior) + 2 * MARGEN_HUECO)
                        alto = max(alto, medidas_texto.alto(pieza, 21, interior) + 6)
                    else:
                        ancho += medidas_texto.ancho(valor, 21)
                anchos.append(ancho)
                suyos.append(alto)
            lineas = filas_de_botones(anchos, 0)
            altos.append(sum(max(suyos[n] for n in fila) for fila in lineas) + 4 * max(0, len(lineas) - 1))
    # Una línea vacía deja un hueco de 16 px, además de su propia separación.
    vacias = sum(not linea for linea in paso["plantilla"])
    return sum(altos) + 16 * vacias + separacion * (len(altos) + vacias - 1)


def alto_completar(paso, _repaso=False, _con_aviso=True):
    """Con el hueco cuyas piezas ocupan más y los huecos llenos con las más largas."""
    if paso.get("imagen"):
        plantilla = ajustar(paso["tamano"], ANCHO_PLANTILLA, ALTO_IMAGEN_PLANTILLA)[1]
    else:
        plantilla = max(alto_plantilla(paso, puestas) for puestas in rellenos(paso))
    ayuda = medidas_texto.ALTO_LINEA[TAMANO_AYUDA] + SEPARACION_PASO if len(paso["huecos"]) > 1 else 0
    return plantilla + SEPARACION_PASO + ayuda + max(alto_piezas(h, paso["codigo"]) for h in paso["huecos"])


# `ordenar`: las dos listas, la de los puestos y la de los elementos.
SEPARACION_ORDEN = 10


def alto_fila_orden(paso):
    """Todas las filas miden lo mismo, vacías o no, para que nada se mueva al colocar."""
    cabe = 56 if paso["codigo"] else 48
    return 34 if all(len(e["texto"] if paso["codigo"] else sin_marcas(e["texto"])) <= cabe for e in paso["elementos"]) else 56


def alto_ordenar(paso, _repaso=False, con_aviso=True):
    """Mientras se colocan los elementos. Con el aviso a la vista no está la frase de ayuda."""
    lista = len(paso["elementos"]) * (alto_fila_orden(paso) + 4) - 4
    ayuda = 0 if con_aviso else medidas_texto.ALTO_LINEA[TAMANO_AYUDA] + SEPARACION_ORDEN
    return 2 * lista + SEPARACION_ORDEN + ayuda
