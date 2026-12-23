"""Lee juego.yaml y lo convierte en los datos que usa Ren'Py, anotando errores y avisos.

Lo usan comprobar_juego.py y crear_juego.py. No escribe nada.
"""
import ast
import importlib.util
import re
import struct
import sys
from functools import lru_cache
from itertools import permutations
from pathlib import Path

sys.dont_write_bytecode = True

import yaml

SKILL = Path(__file__).resolve().parent.parent
PLANTILLA = SKILL / "assets" / "plantilla"
EXTENSIONES = SKILL / "assets" / "extensiones"
sys.path.insert(0, str(PLANTILLA / "game"))

import correccion  # noqa: E402
import marcas  # noqa: E402
import medidas_material  # noqa: E402
from estado_partida import Partida  # noqa: E402
from textos_encuesta import ESCAPE, EXPERIENCIA, texto_experiencia  # noqa: E402

ID = re.compile(r"[a-z0-9][a-z0-9_-]*\Z")
ACCIONES = {"da": "objetos", "reto": "retos", "cerradura": "cerraduras", "va_a": None}

# Márgenes del texto sobre cada primer plano: izquierda, arriba, derecha y abajo, en proporción.
MARGENES = {
    "folio-blanco": (0.07, 0.06, 0.07, 0.05),
    "ficha-blanca": (0.07, 0.06, 0.07, 0.19),
    "nota-blanca": (0.08, 0.17, 0.08, 0.06),
    "carta-blanca": (0.08, 0.06, 0.08, 0.05),
    "ticket-blanco": (0.08, 0.05, 0.08, 0.08),
    "plano-blanco": (0.06, 0.07, 0.06, 0.07),
}


class ErrorDeLectura(Exception):
    pass


class Cargador(yaml.SafeLoader):
    """YAML sin sorpresas: «No» es un texto y no `false`, 12:30 no es un número y 2021-05-01 no es una fecha."""


Cargador.yaml_implicit_resolvers = {}
for _tag, _patron, _inicio in (
    ("bool", r"^(?:true|false)$", "tf"),
    ("int", r"^-?(?:0|[1-9][0-9]*)$", "-0123456789"),
    ("float", r"^-?(?:0|[1-9][0-9]*)\.[0-9]+$", "-0123456789"),
    ("null", r"^(?:~|null|)$", ["~", "n", ""]),
):
    Cargador.add_implicit_resolver("tag:yaml.org,2002:" + _tag, re.compile(_patron), list(_inicio))


def _mapa(cargador, nodo):
    resultado = {}
    for nodo_clave, nodo_valor in nodo.value:
        clave = cargador.construct_object(nodo_clave, deep=True)
        if isinstance(clave, (dict, list)) or clave in resultado:
            raise ErrorDeLectura("línea %d: clave repetida o no válida: %s" % (nodo_clave.start_mark.line + 1, clave))
        resultado[clave] = cargador.construct_object(nodo_valor, deep=True)
    return resultado


Cargador.add_constructor("tag:yaml.org,2002:map", _mapa)


def _decimal(cargador, nodo):
    """1.500 se queda como texto, para poder avisar: como número perdería los ceros."""
    return nodo.value if correccion.MILES.fullmatch(nodo.value) else float(nodo.value)


Cargador.add_constructor("tag:yaml.org,2002:float", _decimal)


def leer_yaml(ruta):
    try:
        with open(ruta, encoding="utf-8") as fichero:
            return yaml.load(fichero, Loader=Cargador)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
        raise ErrorDeLectura("%s: %s" % (ruta, error))


@lru_cache(maxsize=None)
def leer_catalogo(carpeta):
    """Se lee una vez por ejecución: nadie lo modifica."""
    return (leer_yaml(carpeta / "catalogo.yaml") or {}).get("assets", {})


@lru_cache(maxsize=None)
def leer_extension(nombre):
    """Módulo lector.py de una extensión, o None si no existe. La extensión se llama como el
    tipo que añade: `leer_material(lector, valor, donde)` y `leer_paso(lector, valor, donde, material)`.
    El paso lleva `texto_correcto`, la respuesta que se enseña en repaso al agotar los intentos."""
    ruta = EXTENSIONES / str(nombre) / "lector.py"
    if not ID.match(str(nombre)) or not ruta.is_file():
        return None
    especificacion = importlib.util.spec_from_file_location("lector_" + nombre.replace("-", "_"), ruta)
    modulo = importlib.util.module_from_spec(especificacion)
    especificacion.loader.exec_module(modulo)
    return modulo


def buscar_biblioteca(ruta=None):
    carpeta = Path(ruta).expanduser().resolve() if ruta else SKILL / "assets" / "biblioteca"
    if not (carpeta / "catalogo.yaml").is_file():
        raise ErrorDeLectura("No hay catalogo.yaml en %s. Indica la biblioteca con --biblioteca." % carpeta)
    return carpeta


def tamano_imagen(ruta):
    """(ancho, alto) de un PNG, JPEG o WebP, o None si no se reconoce."""
    b = Path(ruta).read_bytes()
    if b[:8] == b"\x89PNG\r\n\x1a\n" and len(b) >= 24:
        return struct.unpack(">II", b[16:24])
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP" and len(b) >= 30:
        if b[12:16] == b"VP8X":
            return int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1
        if b[12:16] == b"VP8L":
            n = int.from_bytes(b[21:25], "little")
            return (n & 0x3FFF) + 1, (n >> 14 & 0x3FFF) + 1
        if b[12:16] == b"VP8 ":
            ancho, alto = struct.unpack("<HH", b[26:30])
            return ancho & 0x3FFF, alto & 0x3FFF
    if b[:2] == b"\xff\xd8":
        i = 2
        while i + 9 <= len(b) and b[i] == 0xFF:
            if b[i + 1] in range(0xC0, 0xD0) and b[i + 1] not in (0xC4, 0xC8, 0xCC):
                alto, ancho = struct.unpack(">HH", b[i + 5:i + 9])
                return ancho, alto
            i += 2 + int.from_bytes(b[i + 2:i + 4], "big")
    return None


def etiquetas_de(texto):
    return re.findall(r"^\s*label\s+([A-Za-z_]\w*)", texto, re.M)


def llamadas_a_decidir(texto):
    """[(línea, ast.Call o None)] de cada «call decidir(…)» del guion."""
    resultado = []
    for encontrada in re.finditer(r"""^[ \t]*call\s+(?:decidir\b|expression\s+["']decidir["'](?:\s+pass)?)[ \t]*""", texto, re.M):
        resto, llamada = texto[encontrada.end():], None
        if resto.startswith("("):
            for cierre in re.finditer(r"\)", resto):
                # El primer paréntesis que deja una expresión válida es el que cierra.
                try:
                    llamada = ast.parse("decidir" + resto[:cierre.end()], mode="eval").body
                    break
                except (SyntaxError, ValueError):
                    continue
        resultado.append((texto.count("\n", 0, encontrada.start()) + 1, llamada))
    return resultado


def como_lista(valor):
    if valor is None:
        return []
    return valor if isinstance(valor, list) else [valor]


class Lector:
    """`datos` es el contenido de datos_juego.json. `imagenes` es {destino: origen}."""

    def __init__(self, carpeta, biblioteca):
        self.carpeta = Path(carpeta)
        self.biblioteca = Path(biblioteca)
        self.errores = []
        self.avisos = []
        self.imagenes = {}
        self.personajes = {}
        self.extensiones = set()
        self.datos = None
        self.catalogo = leer_catalogo(self.biblioteca)
        self.yaml = leer_yaml(self.carpeta / "juego.yaml")
        if not isinstance(self.yaml, dict):
            raise ErrorDeLectura("juego.yaml está vacío o no tiene el formato esperado.")
        guion = self.carpeta / "guion.rpy"
        self.guion = guion.read_text(encoding="utf-8") if guion.is_file() else ""
        self.etiquetas = set(etiquetas_de(self.guion))

    # Avisos y comprobaciones sueltas

    def error(self, codigo, donde, mensaje):
        self.errores.append((codigo, donde, mensaje))

    def aviso(self, codigo, donde, mensaje):
        self.avisos.append((codigo, donde, mensaje))

    def mapa(self, valor, donde, permitidas=None, obligatorias=()):
        """Devuelve un diccionario aunque el original esté mal, para seguir comprobando."""
        if valor is None:
            valor = {}
        if not isinstance(valor, dict):
            self.error("formato", donde, "se esperaba un bloque de clave: valor")
            valor = {}
        if permitidas is not None:
            for clave in valor:
                if clave not in permitidas:
                    self.error("clave_desconocida", donde, "«%s» no se reconoce. Valen: %s" % (clave, ", ".join(sorted(permitidas))))
        for clave in obligatorias:
            if valor.get(clave) in (None, "", [], {}):
                self.error("falta", donde, "falta «%s»" % clave)
        return valor

    def lista(self, valor, donde):
        if valor is None:
            return []
        if not isinstance(valor, list):
            self.error("formato", donde, "se esperaba una lista")
            return []
        return valor

    def seccion(self, nombre):
        """Sección cuyos elementos se nombran con un identificador."""
        resultado = {}
        for clave, valor in self.mapa(self.yaml.get(nombre), nombre).items():
            clave = str(clave)
            if not ID.match(clave):
                self.error("identificador", nombre, "«%s»: usa minúsculas sin tildes, números, guiones y guiones bajos" % clave)
            resultado[clave] = valor
        return resultado

    def existe(self, valor, coleccion, tipo, donde):
        if valor is None:
            return False
        if not isinstance(valor, str) or valor not in coleccion:
            self.error("%s_inexistente" % tipo, donde, "no existe %s «%s»" % (tipo, valor))
            return False
        return True

    def asset(self, identificador, tipo, donde, carpeta_destino=""):
        ficha = self.catalogo.get(identificador)
        if not ficha or ficha.get("tipo") != tipo:
            self.error("imagen_inexistente", donde, "la biblioteca no tiene «%s» de tipo %s" % (identificador, tipo))
            return None
        origen = self.biblioteca / ficha["archivo"]
        if not origen.is_file():
            self.error("imagen_inexistente", donde, "falta el archivo %s" % ficha["archivo"])
            return None
        nombre = origen.name
        self.imagenes[nombre] = origen
        return dict(ficha, archivo=nombre)

    def imagen_propia(self, nombre, donde):
        raiz = (self.carpeta / "material").resolve()
        origen = (raiz / str(nombre)).resolve()
        if raiz not in origen.parents or not origen.is_file():
            self.error("imagen_inexistente", donde, "no está material/%s" % nombre)
            return None
        destino = "material-" + str(nombre).replace("/", "-")
        self.imagenes[destino] = origen
        return destino

    def imagen_medida(self, nombre, donde):
        """(archivo, [ancho, alto]) de una imagen de material/, o (None, None)."""
        destino = self.imagen_propia(nombre, donde)
        if not destino:
            return None, None
        tamano = tamano_imagen(self.imagenes[destino])
        if not tamano or not all(tamano):
            self.error("imagen_no_valida", donde, "no se reconoce «%s»: tiene que ser PNG, JPEG o WebP" % nombre)
            return destino, None
        return destino, list(tamano)

    def etiqueta(self, nombre, donde):
        if nombre and nombre not in self.etiquetas:
            self.error("guion_inexistente", donde, "guion.rpy no tiene «label %s»" % nombre)

    def textos(self, valor, donde):
        """Texto o lista de textos; cada uno puede ser {personaje: frase}."""
        for texto in como_lista(valor):
            if isinstance(texto, dict):
                for quien in texto:
                    self.existe(quien, self.yaml.get("personajes") or {}, "personaje", donde)
            elif isinstance(texto, list):
                self.error("formato", donde, "hay una lista dentro de otra")
        return valor

    def condicion(self, valor, donde):
        colecciones = dict(objetos=self.ids["objetos"], retos=self.ids["retos"], cerraduras=self.ids["cerraduras"],
                           zonas=self.claves_zona)
        valor = self.mapa(valor, donde, set(colecciones))
        resultado = {}
        for clave, coleccion in colecciones.items():
            elementos = como_lista(valor.get(clave))
            for elemento in elementos:
                self.existe(elemento, coleccion, clave[:-1] if clave != "cerraduras" else "cerradura", donde)
            if elementos:
                resultado[clave] = elementos
        if not resultado:
            self.error("falta", donde, "la condición está vacía")
        return resultado

    # Lectura completa

    def leer(self):
        y = self.mapa(self.yaml, "juego.yaml", {
            "juego", "ajustes", "conceptos", "personajes", "salas", "objetos", "cerraduras", "retos", "encuestas", "inicio",
            "objetos_iniciales"}, ("juego", "conceptos", "salas", "retos"))
        secciones = {n: self.seccion(n) for n in ("conceptos", "personajes", "salas", "objetos", "cerraduras", "retos")}
        self.ids = {n: set(s) for n, s in secciones.items()}
        self.claves_zona = {"%s.%s" % (s, z) for s, d in secciones["salas"].items() if isinstance(d, dict)
                            for z in (d.get("zonas") or {})}
        juego = self.mapa(y.get("juego"), "juego", {"id", "titulo", "subtitulo", "tema", "uso", "portada", "creditos", "final"},
                          ("id", "titulo", "tema", "uso"))
        if juego.get("id") and not ID.match(str(juego["id"])):
            self.error("identificador", "juego.id", "usa minúsculas sin tildes, números y guiones")
        if juego.get("uso") not in (None, "adquisicion", "repaso"):
            self.error("uso", "juego.uso", "el uso tiene que ser «adquisicion» o «repaso»")
        self.repaso = juego.get("uso") == "repaso"

        datos = dict(id=str(juego.get("id", "")), titulo=str(juego.get("titulo", "")), subtitulo=juego.get("subtitulo") or "",
                     uso=juego.get("uso", ""))
        final = self.mapa(juego.get("final"), "juego.final", {"completada", "abandonada"})
        datos["final"] = dict(completada=str(final.get("completada") or ("Has terminado todos los retos." if self.repaso else "Has superado todos los retos.")),
                              abandonada=str(final.get("abandonada") or "Lo que has hecho hasta ahora queda registrado."))
        datos["ajustes"] = self.leer_ajustes(y.get("ajustes"))
        self.leer_personajes(secciones["personajes"])
        datos["objetos"] = {i: self.leer_objeto(i, d) for i, d in secciones["objetos"].items()}
        datos["conceptos"] = {i: self.mapa(d, "conceptos." + i, {"nombre", "tarea"}, ("nombre",)) for i, d in secciones["conceptos"].items()}
        datos["salas"] = {i: self.leer_sala(i, d) for i, d in secciones["salas"].items()}
        datos["retos"] = {i: self.leer_reto(i, d) for i, d in secciones["retos"].items()}
        datos["cerraduras"] = {i: self.leer_cerradura(i, d, datos) for i, d in secciones["cerraduras"].items()}
        datos["inicio"] = y.get("inicio") or next(iter(datos["salas"]), None)
        self.existe(datos["inicio"], datos["salas"], "sala", "inicio")
        datos["objetos_iniciales"] = [o for o in self.lista(y.get("objetos_iniciales"), "objetos_iniciales")
                                      if self.existe(o, datos["objetos"], "objeto", "objetos_iniciales")]
        datos["encuestas"] = self.leer_encuestas(y.get("encuestas"), datos, str(juego.get("tema", "")))
        portada = juego.get("portada") or (datos["inicio"] in datos["salas"] and datos["salas"][datos["inicio"]].get("imagen"))
        ficha = self.asset(portada, "sala", "juego.portada") if portada else None
        datos["portada"] = ficha["archivo"] if ficha else ""
        datos["creditos"] = [str(c) for c in como_lista(juego.get("creditos"))] + ["Imágenes generadas con FLUX.2 [klein] 4B."]
        self.datos = datos
        self.comprobar_guion(datos)
        self.comprobar_contenido(datos)
        self.comprobar_marcas(datos)
        if not self.errores:
            self.exigir_retos(datos)
            self.comprobar_recorrido(datos)
        return self

    def leer_ajustes(self, valor):
        a = self.mapa(valor, "ajustes", {"reloj", "coste_pista_s", "penalizacion_codigo_s", "alias", "texto_pistas"})
        reloj = a.get("reloj", {})
        limite = None
        r = {}
        if reloj is not False:
            r = self.mapa(reloj, "ajustes.reloj", {"limite_min", "rotulo", "rotulo_prorroga", "aviso_agotado"}, ("limite_min",))
            limite = r.get("limite_min")
            if not isinstance(limite, (int, float)) or isinstance(limite, bool) or limite <= 0:
                self.error("formato", "ajustes.reloj", "«limite_min» tiene que ser un número de minutos. Para quitar el reloj: reloj: false")
                limite = 1
        costes = a.get("coste_pista_s", [60, 120, 180])
        if not (isinstance(costes, list) and len(costes) == 3 and all(type(c) is int and c >= 0 for c in costes)):
            self.error("formato", "ajustes.coste_pista_s", "tienen que ser tres números de segundos")
            costes = [0, 0, 0]
        codigo = a.get("penalizacion_codigo_s", 30)
        if type(codigo) is not int or codigo < 0:
            self.error("formato", "ajustes.penalizacion_codigo_s", "tiene que ser un número de segundos")
            codigo = 0
        return dict(limite_s=None if limite is None else int(limite * 60), coste_pista_s=costes, penalizacion_codigo_s=codigo,
                    alias=a.get("alias") is True, texto_pistas=a.get("texto_pistas") or "Pedir una pista",
                    rotulo_reloj=r.get("rotulo") or "TIEMPO", rotulo_prorroga=r.get("rotulo_prorroga") or "PRÓRROGA",
                    aviso_agotado=r.get("aviso_agotado") or "Se ha acabado el tiempo. Termina los retos en la prórroga.")

    def leer_personajes(self, seccion):
        for i, d in seccion.items():
            donde = "personajes." + i
            if not i.isidentifier():
                self.error("identificador", donde, "el nombre se usa en guion.rpy: no puede llevar guiones")
            d = self.mapa(d, donde, {"nombre", "color", "imagen", "expresiones"}, ("nombre",))
            expresiones = {}
            for e in self.lista(d.get("expresiones"), donde + ".expresiones"):
                ficha = self.asset("%s-%s" % (d.get("imagen") or i, e), "personaje", donde)
                if ficha:
                    expresiones[e] = ficha["archivo"]
            color = d.get("color") or "#a6ead5"
            if not re.match(r"#[0-9a-fA-F]{6}\Z", str(color)):
                self.error("formato", donde, "el color tiene que ser como \"#a6ead5\", entre comillas")
            self.personajes[i] = dict(nombre=str(d.get("nombre", i)), color=color, expresiones=expresiones)
            for e in set(re.findall(r"^\s*show\s+%s\s+([a-z_]+)" % re.escape(i), self.guion, re.M)) - {"at", "with"}:
                if e not in expresiones:
                    self.error("imagen_inexistente", "guion.rpy", "se muestra «%s %s», que no está en %s.expresiones" % (i, e, donde))

    def leer_objeto(self, i, d):
        donde = "objetos." + i
        d = self.mapa(d, donde, {"nombre", "descripcion", "imagen", "reto"}, ("nombre", "descripcion"))
        ficha = self.asset(d.get("imagen") or i, "objeto", donde)
        if d.get("reto"):
            self.existe(d["reto"], self.ids["retos"], "reto", donde)
        return dict(nombre=d.get("nombre", i), descripcion=d.get("descripcion", ""), reto=d.get("reto"),
                    archivo=ficha["archivo"] if ficha else "")

    # Salas y zonas

    def leer_sala(self, i, d):
        donde = "salas." + i
        d = self.mapa(d, donde, {"nombre", "imagen", "vista_de", "salida", "capas", "zonas", "recompensa", "variantes"},
                      ("nombre", "zonas"))
        imagen = d.get("imagen") or i
        fichas = [self.asset(imagen, "sala", donde)]
        sala = dict(nombre=d.get("nombre", i), imagen=imagen, archivo=fichas[0]["archivo"] if fichas[0] else "")
        imagenes = {imagen}
        if d.get("vista_de") and self.existe(d["vista_de"], self.ids["salas"], "sala", donde):
            sala["vista_de"] = d["vista_de"]
            if (self.yaml["salas"][d["vista_de"]] or {}).get("vista_de"):
                self.error("formato", donde, "«vista_de» tiene que ser una sala, no otra vista")
        variantes = []
        for n, v in enumerate(self.lista(d.get("variantes"), donde + ".variantes"), 1):
            lugar = "%s.variantes[%d]" % (donde, n)
            v = self.mapa(v, lugar, {"si", "imagen"}, ("si", "imagen"))
            ficha = self.asset(v.get("imagen"), "sala", lugar)
            fichas.append(ficha)
            imagenes.add(v.get("imagen"))
            variantes.append(dict(si=self.condicion(v.get("si"), lugar), archivo=ficha["archivo"] if ficha else ""))
        if variantes:
            sala["variantes"] = variantes
        if d.get("salida"):
            s = self.mapa(d["salida"], donde + ".salida", {"a", "etiqueta"}, ("a", "etiqueta"))
            self.existe(s.get("a"), self.ids["salas"], "sala", donde + ".salida")
            sala["salida"] = dict(a=s.get("a"), etiqueta=s.get("etiqueta", ""))
        sala["capas"] = self.leer_capas(d.get("capas"), donde, imagenes)
        if d.get("recompensa"):
            if sala.get("vista_de"):
                self.error("formato", donde, "la recompensa va en la sala, no en su vista cercana")
            sala["recompensa"] = self.leer_recompensa(d["recompensa"], donde + ".recompensa")
        sala["zonas"] = {}
        for z, zona in self.mapa(d.get("zonas"), donde + ".zonas").items():
            sala["zonas"][str(z)] = self.leer_zona(str(z), zona, i, [f for f in fichas if f])
        return sala

    def leer_capas(self, valor, donde, imagenes):
        capas = []
        declaradas = self.mapa(valor, donde + ".capas")
        for c, reglas in declaradas.items():
            lugar = "%s.capas.%s" % (donde, c)
            ficha = self.asset(c, "capa", lugar)
            if not ficha:
                continue
            if ficha["sala"] not in imagenes:
                self.error("imagen_inexistente", lugar, "esa capa es de la imagen «%s»" % ficha["sala"])
            reglas = self.mapa(reglas, lugar, {"desde", "hasta"})
            capa = dict(id=c, archivo=ficha["archivo"], **ficha["posicion"])
            for clave in ("desde", "hasta"):
                if reglas.get(clave):
                    capa[clave] = self.condicion(reglas[clave], lugar + "." + clave)
            capas.append(capa)
        for c, ficha in self.catalogo.items():
            if ficha["tipo"] == "capa" and ficha["sala"] in imagenes and c not in declaradas:
                self.aviso("capa_sin_usar", donde, "la imagen va sin la capa «%s»: si tiene que verse, añádela a «capas»" % c)
        return capas

    def leer_zona(self, z, valor, sala, fichas):
        donde = "%s.%s" % (sala, z)
        propias = {"etiqueta", "texto", "despues", "guion"} | set(ACCIONES)
        d = self.mapa(valor, donde, propias | {"variantes", "area", "pasos"})
        zona = {}
        for n, ficha in enumerate(fichas):
            en_catalogo = {c["id"]: c for c in ficha.get("zonas", ())}
            if z not in en_catalogo:
                self.error("zona_inexistente", donde, "la imagen %s no tiene la zona «%s». Tiene: %s"
                           % (ficha["archivo"], z, ", ".join(en_catalogo)))
                continue
            original = en_catalogo[z]
            geometria = {k: original[k] for k in ("x", "y", "ancho", "alto")}
            if d.get("area"):
                geometria = self.recortar(d["area"], geometria, donde)
            if n == 0:
                zona = dict(geometria, etiqueta=d.get("etiqueta") or original["etiqueta"])
            elif geometria != {k: zona.get(k) for k in geometria}:
                self.aviso("zona_distinta", donde, "la zona cambia de sitio entre las imágenes de la sala; se usa la primera")
        zona.setdefault("etiqueta", d.get("etiqueta") or z)
        zona.update(self.leer_acciones(d, donde))
        if "pasos" in d:
            t = self.mapa(d["pasos"], donde + ".pasos", {"titulo", "pregunta", "vacio", "pendiente", "superado", "no_superado"})
            self.textos(t.get("vacio"), donde + ".pasos")
            zona["pasos"] = dict(titulo=t.get("titulo") or zona["etiqueta"], pregunta=t.get("pregunta") or "¿Qué reto quieres seguir?",
                                 vacio=t.get("vacio") or "Todavía no hay nada que hacer aquí.",
                                 pendiente=t.get("pendiente") or "Falta este paso", superado=t.get("superado") or "Superado",
                                 no_superado=t.get("no_superado") or "No superado")
        variantes = []
        for n, v in enumerate(self.lista(d.get("variantes"), donde + ".variantes"), 1):
            lugar = "%s.variantes[%d]" % (donde, n)
            v = self.mapa(v, lugar, propias | {"si"}, ("si",))
            variante = dict(self.leer_acciones(v, lugar), si=self.condicion(v.get("si"), lugar))
            if v.get("etiqueta"):
                variante["etiqueta"] = v["etiqueta"]
            # Una variante no puede quitar algo que el jugador quizá no haya hecho todavía.
            for clave, coleccion in ACCIONES.items():
                if clave not in variante:
                    continue
                for anterior in [zona] + variantes:
                    previo = anterior.get(clave)
                    if previo and previo != variante[clave] and (coleccion is None or previo not in variante["si"].get(coleccion, ())):
                        self.error("accion_perdida", lugar, "quita «%s: %s» antes de asegurarse de que ya está hecho" % (clave, previo))
            variantes.append(variante)
        if variantes:
            zona["variantes"] = variantes
        return zona

    def recortar(self, area, original, donde):
        if not (isinstance(area, list) and len(area) == 4 and all(type(n) is int for n in area)):
            self.error("formato", donde, "«area» tiene que ser [x, y, ancho, alto]")
            return original
        x, y, ancho, alto = area
        if x < original["x"] or y < original["y"] or x + ancho > original["x"] + original["ancho"] or y + alto > original["y"] + original["alto"]:
            self.error("zona_fuera", donde, "«area» se sale de la zona del catálogo")
        if ancho < 70 or alto < 70:
            self.error("zona_fuera", donde, "la zona tiene que medir al menos 70 × 70")
        return dict(x=x, y=y, ancho=ancho, alto=alto)

    def leer_acciones(self, d, donde):
        acciones = {k: d[k] for k in ("texto", "despues", "guion", *ACCIONES) if k in d}
        self.textos(d.get("texto"), donde)
        self.textos(d.get("despues"), donde)
        self.etiqueta(d.get("guion"), donde)
        for clave, coleccion, tipo in (("da", "objetos", "objeto"), ("reto", "retos", "reto"),
                                       ("cerradura", "cerraduras", "cerradura"), ("va_a", "salas", "sala")):
            self.existe(d.get(clave), self.ids[coleccion], tipo, donde)
        return acciones

    # Retos

    def leer_recompensa(self, valor, donde):
        r = self.mapa(valor, donde, {"digito", "digitos", "descripcion", "objeto", "objetos", "informacion", "texto", "guion"})
        digitos = como_lista(r.get("digitos", r.get("digito")))
        if any(type(n) is not int or not 0 <= n <= 9 for n in digitos):
            self.error("formato", donde, "los dígitos van del 0 al 9; si son varios: digitos: [8, 3]")
        objetos = como_lista(r.get("objetos", r.get("objeto")))
        for o in objetos:
            self.existe(o, self.ids["objetos"], "objeto", donde)
        self.etiqueta(r.get("guion"), donde)
        resultado = dict(digitos=digitos, objetos=objetos)
        resultado.update({k: r[k] for k in ("descripcion", "informacion", "texto", "guion") if r.get(k)})
        return resultado

    def extension(self, tipo):
        """El lector de la extensión que aporta ese tipo, y anota que el juego la usa."""
        modulo = leer_extension(tipo) if isinstance(tipo, str) else None
        if modulo:
            self.extensiones.add(tipo)
        return modulo

    def leer_material(self, valor, donde):
        extension = self.extension(valor.get("tipo")) if isinstance(valor, dict) else None
        if extension:
            return dict(extension.leer_material(self, valor, donde), tipo=valor["tipo"])
        m = self.mapa(valor, donde, {"tipo", "soporte", "titulo", "texto", "filas", "imagen", "tamano_texto"}, ("tipo",))
        material = {k: m[k] for k in ("tipo", "titulo", "texto", "tamano_texto") if m.get(k)}
        tipo = m.get("tipo")
        necesaria = dict(texto="texto", codigo="texto", tabla="filas", imagen="imagen").get(tipo)
        if necesaria is None:
            self.error("formato", donde, "«tipo» tiene que ser texto, codigo, tabla o imagen")
        elif not m.get(necesaria):
            self.error("falta", donde, "falta «%s»" % necesaria)
        if tipo == "tabla":
            filas = [[str(c) for c in como_lista(f)] for f in self.lista(m.get("filas"), donde)]
            if len({len(f) for f in filas}) > 1:
                self.error("formato", donde, "todas las filas tienen que tener las mismas columnas")
            material["filas"] = filas
        if tipo == "imagen" and m.get("imagen"):
            material["imagen"], material["tamano"] = self.imagen_medida(m["imagen"], donde)
        if m.get("soporte"):
            if m["soporte"] not in MARGENES:
                self.error("imagen_inexistente", donde, "«soporte» tiene que ser uno de: " + ", ".join(MARGENES))
            else:
                ficha = self.asset(m["soporte"], "detalle", donde)
                if ficha:
                    material["soporte"] = dict(archivo=ficha["archivo"], tamano=ficha["tamano"], margen=MARGENES[m["soporte"]])
        if tipo == "codigo" and str(material.get("texto") or "").strip():
            material["texto"] = str(material["texto"]).expandtabs(4)
            material["lineas"] = material["texto"].splitlines()
        elif tipo == "texto":
            # Lo que se pulsa en un texto son sus líneas escritas; las vacías solo separan.
            material["lineas"] = [x.strip() for x in str(material.get("texto") or "").splitlines() if x.strip()]
        return material

    def medir_codigo(self, material, donde, se_senala):
        """Avisa si el código no cabe. Al señalar, va a tamaño 16 y puede dejar el soporte."""
        if material.get("tipo") != "codigo" or not material.get("lineas"):
            return
        largo = max(len(x) for x in material["lineas"])
        if not se_senala:
            if not medidas_material.codigo(material)[1]:
                self.aviso("codigo_ancho", donde, "la línea más larga tiene %d caracteres y caben %d: habrá que desplazarse en horizontal"
                           % (largo, medidas_material.caracteres_por_linea(material)))
            return
        final = medidas_material.para_senalar(material)
        if material.get("soporte") and not final.get("soporte"):
            self.aviso("sin_soporte", donde, "el código que se pulsa no cabe en el soporte: se muestra en el panel ancho, sin él")
        if not medidas_material.cabe_a_lo_ancho(final):
            self.aviso("codigo_ancho", donde, "la línea más larga tiene %d caracteres y para señalar caben 50: habrá que desplazarse en horizontal" % largo)
        if not medidas_material.cabe_a_lo_alto(final):
            self.aviso("codigo_alto", donde, "el código no cabe entero para señalar en él: habrá que desplazarse en vertical")

    def leer_reto(self, i, d):
        donde = "retos." + i
        d = self.mapa(d, donde, {"concepto", "titulo", "sala", "material", "pasos", "pistas", "pistas_desde", "recompensa", "solucion"},
                      ("concepto", "titulo", "sala", "material", "pasos"))
        self.existe(d.get("concepto"), self.ids["conceptos"], "concepto", donde)
        self.existe(d.get("sala"), self.ids["salas"], "sala", donde)
        pasos = self.lista(d.get("pasos"), donde + ".pasos")
        if len(pasos) > 2:
            self.error("formato", donde, "un reto tiene uno o dos pasos")
        pistas = self.lista(d.get("pistas"), donde + ".pistas")
        if len(pistas) != 3 or not all(isinstance(p, (str, int, float)) and str(p).strip() for p in pistas):
            self.error("pistas", donde, "hacen falta tres pistas")
        if not d.get("solucion"):
            (self.error if self.repaso else self.aviso)("sin_solucion", donde, "falta la solución razonada, que se muestra en el uso de repaso")
        material = self.leer_material(d.get("material"), donde + ".material")
        reto = dict(concepto=d.get("concepto"), titulo=str(d.get("titulo", i)), sala=d.get("sala"), material=material,
                    pasos=[self.leer_paso(p, "%s.pasos[%d]" % (donde, n), material) for n, p in enumerate(pasos, 1)],
                    pistas=[str(p) for p in pistas], solucion=d.get("solucion") or "")
        if d.get("pistas_desde"):
            reto["pistas_desde"] = self.condicion(d["pistas_desde"], donde + ".pistas_desde")
        if reto["pasos"] and reto["pasos"][0].get("zona"):
            self.error("formato", donde + ".pasos[1]", "«zona» es para el segundo paso: el primero se hace donde se estudia el reto")
        if d.get("recompensa"):
            reto["recompensa"] = self.leer_recompensa(d["recompensa"], donde + ".recompensa")
        if any(p["tipo"] != "senalar" and not p.get("material") for p in reto["pasos"]):
            self.medir_codigo(material, donde + ".material", False)
        for n, p in enumerate(reto["pasos"], 1):
            if p["tipo"] == "senalar" or p.get("material"):
                self.medir_codigo(p.get("material") or material, "%s.pasos[%d]" % (donde, n), p["tipo"] == "senalar")
        return reto

    def leer_paso(self, valor, donde, material):
        """`material` es el del reto; el paso puede traer uno propio."""
        comunes = {"tipo", "pregunta", "conclusion", "siguiente", "material", "zona", "texto_otra_zona"}
        tipo = valor.get("tipo") if isinstance(valor, dict) else None
        lectores = dict(escribir=(self.leer_escribir, {"campos"}), tabla=(self.leer_tabla, {"filas", "opciones", "codigo"}),
                        completar=(self.leer_completar, {"plantilla", "codigo", "imagen", "huecos", "piezas", "repetir"}),
                        ordenar=(self.leer_ordenar, {"elementos", "codigo"}),
                        senalar=(self.leer_senalar, {"pulsables", "zonas"}))
        extension = self.extension(tipo)
        if tipo not in lectores and not extension:
            self.error("tipo_inexistente", donde, "«tipo: %s» no existe. Valen: %s" % (tipo, ", ".join(lectores)))
            return dict(tipo=str(tipo), pregunta="", correctas=[], errores=[], explicaciones={})
        if extension:
            propias = extension.CLAVES_PASO
        else:
            lector, propias = lectores[tipo]
            propias = propias | {"correctas", "errores", "explicaciones"}
        p = self.mapa(valor, donde, comunes | propias, ("pregunta",))
        paso = dict(tipo=tipo, pregunta=str(p.get("pregunta", "")))
        for clave in ("conclusion", "siguiente", "texto_otra_zona"):
            if p.get(clave):
                paso[clave] = p[clave] if clave == "texto_otra_zona" else str(p[clave])
        self.textos(p.get("texto_otra_zona"), donde)
        if p.get("zona"):
            paso["zona"] = str(p["zona"])
            if self.existe(p["zona"], self.claves_zona, "zona", donde):
                sala, zona = p["zona"].split(".")
                if "pasos" not in (self.yaml["salas"][sala]["zonas"][zona] or {}):
                    self.error("falta", p["zona"], "ahí se hace un paso de un reto: añade «pasos» a la zona (puede ir vacío)")
        if p.get("material"):
            paso["material"] = material = self.leer_material(p["material"], donde + ".material")
        # Si el paso o su material son de una extensión, ella pone la pantalla.
        if extension or leer_extension(material["tipo"]):
            paso["pantalla"] = "reto_" + (tipo if extension else material["tipo"]).replace("-", "_")
        if extension:
            paso.update(extension.leer_paso(self, p, donde, material))
            return paso
        errores = len(self.errores)
        paso.update(lector(p, donde, material))
        self.leer_respuestas(p, paso, donde)
        if len(self.errores) == errores:
            self.medir_paso(paso, donde)
        return paso

    def medir_paso(self, paso, donde):
        """Avisa si hay que desplazarse para contestar, sobre todo al corregir tras un error."""
        # Con el material de una extensión la pantalla es otra: esa no se mide.
        if paso["tipo"] not in ("tabla", "completar", "ordenar") or paso.get("pantalla"):
            return
        limpio, con_aviso = (medidas_material.alto_paso(paso, self.repaso, a) - medidas_material.ALTO_PASO for a in (False, True))
        if max(limpio, con_aviso) <= 0:
            return
        if paso["tipo"] == "ordenar":
            que, codigo = "los %d elementos no caben a la vez que sus puestos" % len(paso["elementos"]), "orden_alto"
        else:
            que, codigo = "el paso no cabe entero", "paso_alto"
        if limpio > 0:
            self.aviso(codigo, donde, "%s: habrá que desplazarse %d px, y %d tras un error" % (que, limpio, con_aviso))
        else:
            self.aviso(codigo, donde, "%s cuando se ve el aviso de error más largo: habrá que desplazarse %d px" % (que, con_aviso))

    def leer_escribir(self, p, donde, _material):
        campos = []
        for n, c in enumerate(self.lista(p.get("campos"), donde + ".campos") or [{}], 1):
            lugar = "%s.campos[%d]" % (donde, n)
            c = self.mapa(c, lugar, {"id", "etiqueta", "unidad", "formato", "longitud", "estricto"})
            campo = dict(id=str(c.get("id") or "c%d" % n), formato=c.get("formato", "texto"))
            if campo["formato"] not in ("texto", "numero", "hora"):
                self.error("formato", lugar, "«formato» tiene que ser texto, numero u hora")
                campo["formato"] = "texto"
            campo.update({k: c[k] for k in ("etiqueta", "unidad", "longitud", "estricto") if c.get(k)})
            campo.setdefault("longitud", 20 if campo["formato"] == "texto" else 8)
            campos.append(campo)
        if len({c["id"] for c in campos}) != len(campos):
            self.error("identificador", donde, "hay dos campos con el mismo «id»")
        return dict(campos=campos)

    def leer_tabla(self, p, donde, _material):
        filas = []
        for n, f in enumerate(self.lista(p.get("filas"), donde + ".filas"), 1):
            if isinstance(f, dict):
                f = self.mapa(f, "%s.filas[%d]" % (donde, n), {"id", "texto"}, ("texto",))
                filas.append(dict(id=str(f.get("id") or "f%d" % n), texto=str(f.get("texto", ""))))
            else:
                filas.append(dict(id="f%d" % n, texto=str(f)))
        opciones = [str(o) for o in self.lista(p.get("opciones"), donde + ".opciones")]
        if not filas or len(opciones) < 2:
            self.error("falta", donde, "la tabla necesita filas y al menos dos opciones")
        if len({f["id"] for f in filas}) != len(filas) or len(set(opciones)) != len(opciones):
            self.error("identificador", donde, "hay filas u opciones repetidas")
        return dict(filas=filas, opciones=opciones, codigo=p.get("codigo") is True)

    def suelto(self, valor, donde):
        """Un texto con «: » y sin comillas se lee en YAML como un bloque."""
        if isinstance(valor, (dict, list)):
            self.error("formato", donde, "«%s» no es un texto: ponlo entre comillas" % (valor,))
        return str(valor)

    HUECO = re.compile(r"\{([a-z0-9][a-z0-9_-]*)\}")

    @staticmethod
    def es_codigo(p, material):
        """Si no se dice, un paso sobre un código también es de código."""
        return p["codigo"] is True if "codigo" in p else material.get("tipo") == "codigo"

    def leer_completar(self, p, donde, material):
        codigo = self.es_codigo(p, material)
        piezas = p.get("piezas")
        comunes = isinstance(piezas, list)
        datos = dict(codigo=codigo, comunes=comunes, repetir=p.get("repetir") is True)
        if comunes:
            propias = {}
        else:
            propias = {str(k): v for k, v in self.mapa(piezas, donde + ".piezas").items()}
        if not piezas:
            self.error("falta", donde, "falta «piezas»")
        puntos = {}
        if p.get("imagen"):
            if p.get("plantilla"):
                self.error("formato", donde, "«plantilla» e «imagen» no van juntas")
            datos["codigo"] = False
            datos["imagen"], datos["tamano"] = self.imagen_medida(p["imagen"], donde)
            for h, punto in self.mapa(p.get("huecos"), donde + ".huecos", None).items():
                if not (isinstance(punto, list) and len(punto) == 2 and all(type(n) is int for n in punto)):
                    self.error("formato", donde + ".huecos", "«%s» tiene que ser [x, y], en píxeles de la imagen" % h)
                    punto = [0, 0]
                elif datos["tamano"] and not (0 <= punto[0] < datos["tamano"][0] and 0 <= punto[1] < datos["tamano"][1]):
                    self.error("zona_fuera", donde + ".huecos", "«%s» se sale de la imagen, que mide %d × %d" % (h, *datos["tamano"]))
                puntos[str(h)] = punto
            ids = list(puntos)
            if datos["tamano"]:
                self.separar_huecos(puntos, datos["tamano"], donde)
        else:
            if p.get("huecos"):
                self.error("formato", donde, "«huecos» es para las imágenes; en un texto se escriben entre llaves: {hueco}")
            texto = str(p.get("plantilla") or "").expandtabs(4).rstrip("\n")
            if not texto:
                self.error("falta", donde, "falta «plantilla» o «imagen»")
            escritos = list(dict.fromkeys(self.HUECO.findall(texto)))
            # Con piezas propias, unas llaves que no son un hueco forman parte del texto.
            ids = escritos if comunes else [h for h in escritos if h in propias]
            for h in escritos if not comunes else ():
                if h not in propias:
                    self.aviso("hueco_sin_piezas", donde, "«{%s}» no tiene piezas y se verá tal cual" % h)
            datos["plantilla"] = [self.partir_plantilla(linea, set(ids), codigo) for linea in texto.split("\n")]
        for h in propias:
            if h not in ids:
                self.error("hueco_inexistente", donde, "hay piezas para «%s», que no está en la plantilla o la imagen" % h)
        if not ids:
            self.error("falta", donde, "no hay ningún hueco")
        datos["huecos"] = []
        for h in ids:
            suyas = ["" if x is None else self.suelto(x, donde + ".piezas") for x in (piezas if comunes else como_lista(propias.get(h)))]
            if len(suyas) < 2 or len(set(suyas)) != len(suyas):
                self.error("piezas", donde, "«%s» necesita al menos dos piezas distintas" % h)
            hueco = dict(id=h, piezas=suyas or [""])
            if h in puntos:
                hueco["x"], hueco["y"] = puntos[h]
            datos["huecos"].append(hueco)
        if codigo and datos.get("plantilla") and datos["huecos"] and not medidas_material.plantilla_codigo(datos)[1]:
            self.error("plantilla_ancha", donde, "una línea no cabe con su pieza más larga: pártela en dos o acorta las piezas")
        return datos

    def partir_plantilla(self, linea, ids, codigo):
        """Una línea son palabras, y una palabra, trozos de ["texto", …] y ["hueco", id].
        El código no se parte: toda la línea es una palabra."""
        palabras = [linea] if codigo else re.findall(r"(?:`[^`]+`|\S)+\s*", linea)
        resultado = []
        for palabra in palabras:
            trozos = []
            for n, trozo in enumerate(self.HUECO.split(palabra)):
                if n % 2 and trozo in ids:
                    trozos.append(["hueco", trozo])
                elif trozo or n % 2:
                    texto = "{%s}" % trozo if n % 2 else trozo
                    if trozos and trozos[-1][0] == "texto":
                        trozos[-1][1] += texto
                    else:
                        trozos.append(["texto", texto])
            if trozos:
                resultado.append(trozos)
        return resultado

    def separar_huecos(self, puntos, tamano, donde):
        """Los huecos vacíos miden 44 × 34 px en pantalla: no se pueden tapar."""
        escala = medidas_material.ajustar(tamano, medidas_material.ANCHO_PLANTILLA, medidas_material.ALTO_IMAGEN_PLANTILLA)[2]
        lista = list(puntos.items())
        for n, (a, (xa, ya)) in enumerate(lista):
            for b, (xb, yb) in lista[n + 1:]:
                if abs(xa - xb) * escala < 44 and abs(ya - yb) * escala < medidas_material.ALTO_HUECO:
                    self.error("zona_solapada", donde + ".huecos", "«%s» y «%s» están demasiado cerca" % (a, b))

    def leer_ordenar(self, p, donde, material):
        elementos = [dict(id=str(i), texto=self.suelto(t, donde + ".elementos")) for i, t in self.mapa(p.get("elementos"), donde + ".elementos").items()]
        if not 3 <= len(elementos) <= 7:
            self.error("formato", donde, "«elementos» tiene que tener de 3 a 7, cada uno como «id: texto»")
        for e in elementos:
            if not ID.match(e["id"]):
                self.error("identificador", donde, "«%s»: usa minúsculas sin tildes, números, guiones y guiones bajos" % e["id"])
        if len({e["texto"] for e in elementos}) != len(elementos):
            self.error("identificador", donde, "hay dos elementos con el mismo texto: no se distinguen")
        return dict(elementos=elementos, codigo=self.es_codigo(p, material))

    def leer_senalar(self, p, donde, material):
        tipo = material.get("tipo")
        datos = dict(marca=dict(tabla="celda", imagen="zona").get(tipo, "linea"), codigo=tipo == "codigo", pulsables=[])
        todas = {}
        if tipo == "tabla":
            filas = material.get("filas") or [[]]
            for f, fila in enumerate(filas[1:], 1):
                for c, celda in enumerate(fila, 1):
                    if celda.strip():
                        todas["f%dc%d" % (f, c)] = celda if c == 1 else "%s · %s: %s" % (fila[0], filas[0][c - 1], celda)
        elif tipo == "imagen":
            datos["zonas"] = self.leer_zonas_imagen(p.get("zonas"), material, donde + ".zonas")
            todas = {z["id"]: z["etiqueta"] for z in datos["zonas"]}
        else:
            for n, linea in enumerate(material.get("lineas") or (), 1):
                if linea.strip():
                    todas[str(n)] = "%d  %s" % (n, linea.strip()) if tipo == "codigo" else linea
        if p.get("zonas") and tipo != "imagen":
            self.error("formato", donde, "«zonas» es para señalar en una imagen")
        elegidas = [str(x) for x in self.lista(p.get("pulsables"), donde + ".pulsables")] or list(todas)
        for x in elegidas:
            if x not in todas:
                self.error("respuesta", donde + ".pulsables", "no existe «%s». Hay: %s" % (x, ", ".join(todas)))
        datos["pulsables"] = [dict(id=x, texto=t) for x, t in todas.items() if x in elegidas]
        if len(datos["pulsables"]) < 2:
            self.error("falta", donde, "tiene que haber al menos dos partes que se puedan pulsar")
        return datos

    def leer_zonas_imagen(self, valor, material, donde):
        zonas = []
        tamano = material.get("tamano")
        escala = medidas_material.imagen(material)[2] if tamano else 1
        for i, z in self.mapa(valor, donde).items():
            lugar = "%s.%s" % (donde, i)
            z = self.mapa(z, lugar, {"etiqueta", "area"}, ("etiqueta", "area"))
            area = z.get("area")
            if not (isinstance(area, list) and len(area) == 4 and all(type(n) is int for n in area)):
                self.error("formato", lugar, "«area» tiene que ser [x, y, ancho, alto], en píxeles de la imagen")
                continue
            x, y, ancho, alto = area
            if tamano and (x < 0 or y < 0 or x + ancho > tamano[0] or y + alto > tamano[1]):
                self.error("zona_fuera", lugar, "se sale de la imagen, que mide %d × %d" % tuple(tamano))
            if min(ancho, alto) * escala < medidas_material.ALTO_PULSABLE:
                self.error("zona_pequena", lugar, "en pantalla mide %d × %d px y hacen falta al menos 32 × 32" % (ancho * escala, alto * escala))
            for otra in zonas:
                xo, yo, an, al = otra["area"]
                if x < xo + an and xo < x + ancho and y < yo + al and yo < y + alto:
                    self.error("zona_solapada", lugar, "se solapa con «%s»" % otra["id"])
            zonas.append(dict(id=str(i), etiqueta=str(z.get("etiqueta") or i), area=area))
        return zonas

    @staticmethod
    def partes_de(paso):
        if paso["tipo"] == "senalar":
            return {paso["marca"]: paso}
        return {c["id"]: c for c in next((paso[k] for k in ("campos", "filas", "huecos", "elementos") if paso.get(k)), ())}

    def leer_orden(self, valor, paso, donde):
        """Orden completo, como lista de identificadores -> {elemento: puesto}."""
        ids = {e["id"] for e in paso["elementos"]}
        orden = [str(x) for x in valor] if isinstance(valor, list) else []
        if set(orden) != ids or len(orden) != len(ids):
            self.error("respuesta", donde, "«%s» tiene que ser una lista con todos los elementos: %s" % (valor, ", ".join(sorted(ids))))
            return None
        return {e: n for n, e in enumerate(orden, 1)}

    def leer_relaciones(self, valor, paso, donde):
        """"a<b" (a va antes que b), "a=1" y "a!=4" (puesto), o varias con «, »; o un orden completo."""
        if isinstance(valor, list):
            orden = self.leer_orden(valor, paso, donde)
            return orden and [[e, "=", n] for e, n in orden.items()]
        ids = [e["id"] for e in paso["elementos"]]
        relaciones = []
        for trozo in str(valor).split(","):
            partes = re.fullmatch(r"\s*([^\s<=!]+)\s*(<|!=|=)\s*([^\s<=!]+)\s*", trozo)
            if not partes or partes[1] not in ids:
                break
            elemento, operacion, otro = partes.groups()
            if operacion == "<" and otro in ids and otro != elemento:
                relaciones.append([elemento, operacion, otro])
            elif operacion != "<" and otro in [str(n) for n in range(1, len(ids) + 1)]:
                relaciones.append([elemento, operacion, int(otro)])
            else:
                break
        else:
            return relaciones
        self.error("respuesta", donde, "«%s» no se entiende. Usa «a<b» (a antes que b), «a=1» o «a!=1» con: %s" % (valor, ", ".join(ids)))
        return None

    def pares_respuesta(self, valor, paso):
        """[(campo, valor escrito)], o None si no se entiende."""
        partes = self.partes_de(paso)
        if isinstance(valor, dict):
            return [(str(k), v) for k, v in valor.items()]
        # Una pieza puede llevar comas: solo separa la que va antes de otro hueco.
        separador = r", (?=(?:%s)=)" % "|".join(map(re.escape, partes)) if paso["tipo"] == "completar" and partes else ", "
        trozos = [t.split("=", 1) for t in re.split(separador, str(valor))]
        if all(len(t) == 2 and t[0].strip() in partes for t in trozos):
            return [(t[0].strip(), t[1]) for t in trozos]
        return [(next(iter(partes)), valor)] if len(partes) == 1 else None

    def leer_condicion_respuesta(self, valor, paso, donde, es_error=False):
        """Acepta un valor suelto si hay un solo campo, "campo=valor, campo=valor" o {campo: valor}."""
        if paso["tipo"] == "ordenar":
            return (self.leer_relaciones if es_error else self.leer_orden)(valor, paso, donde)
        partes = self.partes_de(paso)
        pares = self.pares_respuesta(valor, paso)
        if pares is None:
            self.error("respuesta", donde, "«%s» no se entiende. Usa %s" % (valor, ", ".join(k + "=…" for k in partes)))
            return None
        resultado = {}
        for clave, v in pares:
            if clave not in partes:
                self.error("respuesta", donde, "no existe «%s». Hay: %s" % (clave, ", ".join(partes)))
                return None
            if paso["tipo"] == "tabla":
                if str(v) not in paso["opciones"]:
                    self.error("respuesta", donde, "«%s» no es una de las opciones" % v)
                    return None
                resultado[clave] = str(v)
            elif paso["tipo"] == "completar":
                resultado[clave] = "" if v is None else str(v)
                if resultado[clave] not in partes[clave]["piezas"]:
                    self.error("respuesta", donde, "«%s» no es una de las piezas de «%s»" % (resultado[clave], clave))
                    return None
            elif paso["tipo"] == "senalar":
                resultado[clave] = str(v)
                if resultado[clave] not in [x["id"] for x in paso["pulsables"]]:
                    self.error("respuesta", donde, "«%s» no se puede pulsar" % v)
                    return None
            else:
                campo = partes[clave]
                try:
                    resultado[clave] = correccion.normalizar_campo(campo, "" if v is None else v)
                except correccion.RespuestaNoValida as motivo:
                    self.error("respuesta", donde, "«%s» no vale en «%s»: %s" % (v, clave, motivo))
                    return None
                if len(str(v)) > campo["longitud"]:
                    self.error("respuesta", donde, "«%s» no cabe en el campo: sube «longitud»" % v)
        return resultado

    def leer_respuestas(self, p, paso, donde):
        partes = set(self.partes_de(paso))
        correctas = [self.leer_condicion_respuesta(c, paso, donde + ".correctas") for c in self.lista(p.get("correctas"), donde + ".correctas")]
        correctas = [c for c in correctas if c is not None]
        if not p.get("correctas"):
            self.error("sin_solucion_correcta", donde, "falta «correctas»")
        for c in correctas:
            if set(c) != partes:
                self.error("respuesta", donde + ".correctas", "falta el valor de " + ", ".join(sorted(partes - set(c))))
            if paso.get("comunes") and not paso["repetir"] and len(set(c.values())) != len(c):
                self.error("respuesta", donde + ".correctas", "repite una pieza de la lista común. Si se puede, añade «repetir: true»")
        if paso["tipo"] == "ordenar" and [e["id"] for e in paso["elementos"]] in [list(c) for c in correctas]:
            self.error("orden_resuelto", donde, "«elementos» se muestra en el orden en que está escrito, y ya es correcto: desordénalo")
        original = p.get("errores") or {}
        if isinstance(original, dict):
            pares = list(original.items())
        else:
            pares = []
            for e in self.lista(original, donde + ".errores"):
                e = self.mapa(e, donde + ".errores", {"cuando", "error"}, ("cuando", "error"))
                pares.append((e.get("cuando"), e.get("error")))
        errores = []
        for cuando, nombre in pares:
            condicion = self.leer_condicion_respuesta(cuando, paso, donde + ".errores", True)
            if condicion is None:
                continue
            if any(correccion.coincide(condicion, c) for c in correctas):
                self.error("respuesta", donde + ".errores", "«%s» coincide con una respuesta correcta" % nombre)
            if paso["tipo"] != "ordenar" and any(correccion.coincide(e["cuando"], condicion) for e in errores):
                self.aviso("error_inalcanzable", donde + ".errores", "«%s» no se registrará nunca: otro error anterior ya cubre ese caso" % nombre)
            errores.append(dict(cuando=condicion, error=str(nombre)))
        if paso["tipo"] == "ordenar" and 3 <= len(partes) <= 7:
            self.probar_ordenes(correctas, errores, sorted(partes), donde + ".errores")
        explicaciones = {str(k): str(v) for k, v in self.mapa(p.get("explicaciones"), donde + ".explicaciones").items() if v}
        nombres = {e["error"] for e in errores}
        for nombre in sorted(nombres):
            self.nombre_de_error(nombre, donde + ".errores")
            if not explicaciones.get(nombre, "").strip():
                self.error("error_sin_explicacion", donde, "el error «%s» no tiene texto en «explicaciones»" % nombre)
        for nombre in sorted(set(explicaciones) - nombres - {"otro"}):
            self.aviso("explicacion_sin_error", donde, "ningún error se llama «%s»" % nombre)
        paso.update(correctas=correctas, errores=errores, explicaciones=explicaciones)
        if correctas and all(set(c) == partes for c in correctas):
            paso["texto_correcto"] = correccion.legible(paso, self.respuesta_correcta(p["correctas"][0], correctas[0], paso))

    def respuesta_correcta(self, escrita, leida, paso):
        """La primera de `correctas`, como la daría el jugador. Lo escrito va tal como está en
        juego.yaml, porque al leerlo pierde las mayúsculas y las tildes."""
        if paso["tipo"] == "ordenar":
            return {puesto: elemento for elemento, puesto in leida.items()}
        if paso["tipo"] != "escribir":
            return leida
        return {k: str(v).replace(".", ",") if isinstance(v, float) else str(v) for k, v in self.pares_respuesta(escrita, paso)}

    def nombre_de_error(self, nombre, donde):
        if not ID.match(str(nombre)) or nombre == "otro":
            self.error("identificador", donde, "«%s» no vale como nombre de error" % nombre)

    def probar_ordenes(self, correctas, errores, ids, donde):
        """Con las relaciones no basta comparar condiciones: se prueban todos los órdenes."""
        paso = dict(correctas=correctas, errores=[dict(cuando=e["cuando"], error=n) for n, e in enumerate(errores)])
        vistos = {correccion.clasificar(paso, {e: n for n, e in enumerate(orden, 1)})[1] for orden in permutations(ids)}
        for n, e in enumerate(errores):
            if n not in vistos:
                self.aviso("error_inalcanzable", donde, "«%s» no se registrará nunca: es imposible o ya lo cubre otro error anterior" % e["error"])

    # Cerraduras

    def leer_cerradura(self, i, d, datos):
        donde = "cerraduras." + i
        d = self.mapa(d, donde, {"tipo", "nombre", "texto", "codigo_de", "objeto", "da", "lleva_a", "exige", "guion",
                                 "texto_cerrada", "texto_pendiente", "texto_abre", "texto_abierta"}, ("tipo", "nombre"))
        c = {k: d[k] for k in ("nombre", "texto", "lleva_a", "guion", "texto_cerrada", "texto_pendiente", "texto_abre", "texto_abierta") if d.get(k)}
        c["tipo"] = d.get("tipo")
        for k in ("texto_cerrada", "texto_pendiente", "texto_abre", "texto_abierta"):
            self.textos(d.get(k), donde)
        self.etiqueta(d.get("guion"), donde)
        c["da"] = [o for o in como_lista(d.get("da")) if self.existe(o, self.ids["objetos"], "objeto", donde)]
        if d.get("lleva_a"):
            self.existe(d["lleva_a"], self.ids["salas"], "sala", donde)
        exige = [r for r in como_lista(d.get("exige")) if self.existe(r, self.ids["retos"], "reto", donde)]
        if c["tipo"] == "codigo":
            c["codigo_de"], c["codigo"] = [], ""
            if not d.get("codigo_de"):
                self.error("falta", donde, "falta «codigo_de»: los retos que dan los dígitos, en orden")
            for origen in como_lista(d.get("codigo_de")):
                sala = str(origen)[5:] if str(origen).startswith("sala:") else None
                fuente = datos["salas"].get(sala) if sala else datos["retos"].get(origen)
                if fuente is None:
                    self.error("reto_inexistente", donde, "no existe «%s»" % origen)
                elif not fuente.get("recompensa", {}).get("digitos"):
                    self.error("codigo_sin_digitos", donde, "«%s» no da ningún dígito" % origen)
                else:
                    c["codigo_de"].append(origen)
                    c["codigo"] += "".join(str(n) for n in fuente["recompensa"]["digitos"])
            if len(c["codigo"]) > 7:
                self.error("formato", donde, "el código tiene más de siete dígitos y no cabe en pantalla")
        elif c["tipo"] in ("llave", "colocar"):
            if self.existe(d.get("objeto"), self.ids["objetos"], "objeto", donde):
                c["objeto"] = d["objeto"]
            elif not d.get("objeto"):
                self.error("falta", donde, "falta «objeto»")
        else:
            self.error("tipo_inexistente", donde, "«tipo» tiene que ser codigo, llave o colocar")

        # Dónde está: la sala en la que alguna zona la usa.
        lugares = {s for s, sala in datos["salas"].items() for z in sala["zonas"].values()
                   if i in [z.get("cerradura")] + [v.get("cerradura") for v in z.get("variantes", ())]}
        if not lugares:
            self.error("cerradura_sin_zona", donde, "ninguna zona la usa")

        def kit(s):
            return datos["salas"].get(s, {}).get("vista_de") or s
        destino = d.get("lleva_a")
        if destino in datos["salas"]:
            for origen in lugares:
                if kit(origen) != kit(destino):
                    c.setdefault("sale_de", []).append(kit(origen))
        c["exige"] = exige
        return c

    def leer_encuestas(self, valor, datos, tema):
        e = self.mapa(valor, "encuestas", {"preseleccion", "experiencia", "tareas_generales"})
        # Tareas de confianza que no son de un solo concepto: van delante de las demás.
        generales = {str(i): str(t or "") for i, t in self.mapa(e.get("tareas_generales"), "encuestas.tareas_generales").items()}
        for i, t in generales.items():
            if not ID.match(i) or i in datos["conceptos"] or not t.strip():
                self.error("identificador", "encuestas.tareas_generales", "«%s» necesita un texto y un nombre que no sea el de un concepto" % i)
        previa = e.get("preseleccion")
        if previa is not None and previa not in (1, 2, 3, 4, 5):
            self.error("formato", "encuestas.preseleccion", "tiene que ser un número del 1 al 5")
        propios = self.mapa(e.get("experiencia"), "encuestas.experiencia", {i for i, _ in EXPERIENCIA})
        # En repaso las explicaciones se ven después de la encuesta: no se puede preguntar por ellas.
        experiencia = [x for x in EXPERIENCIA if x[0] != "explicaciones" or not self.repaso]
        escape = [x for x in ESCAPE if x[0] != "escape_presion" or datos["ajustes"]["limite_s"] is not None]
        return dict(
            preseleccion=previa,
            confianza=[dict(id=i, texto=t) for i, t in generales.items()]
            + [dict(id=i, texto=str(c.get("tarea") or "")) for i, c in datos["conceptos"].items()],
            experiencia=[dict(id=i, texto=texto_experiencia(i, t, tema, propios)) for i, t in experiencia],
            escape=[dict(id=i, texto=t) for i, t in escape])

    # Comprobaciones de conjunto

    def comprobar_guion(self, datos):
        if not self.guion:
            self.error("falta", "guion.rpy", "no existe o está vacío")
            return
        for nombre in ["presentacion", "final_a_tiempo", "final_abandono"] + (["final_prorroga"] if datos["ajustes"]["limite_s"] is not None else []):
            self.etiqueta(nombre, "guion.rpy")
        self.comprobar_decisiones()
        carpetas = [PLANTILLA / "game"] + [EXTENSIONES / e / "game" for e in sorted(self.extensiones)]
        comunes = {e for c in carpetas for r in c.glob("*.rpy") for e in etiquetas_de(r.read_text(encoding="utf-8"))}
        for repetida in sorted(self.etiquetas & comunes):
            self.error("identificador", "guion.rpy", "«label %s» ya existe en la plantilla: usa otro nombre" % repetida)

    def comprobar_decisiones(self):
        llamadas = llamadas_a_decidir(self.guion)
        if not llamadas:
            self.aviso("sin_decision", "guion.rpy", "no hay ninguna decisión sobre un ODS: se hace con «call decidir(…)»")
        for linea, llamada in llamadas:
            donde = "guion.rpy, línea %d" % linea
            argumentos = {}
            if llamada:
                argumentos = dict(zip(("decision", "titulo", "situacion", "opciones", "ods", "datos"), llamada.args))
                argumentos.update((k.arg, k.value) for k in llamada.keywords)
            if "ods" not in argumentos:
                self.error("ods", donde, "a «decidir» le falta «ods», el número del ODS con el que se relaciona")
            else:
                ods = argumentos["ods"].value if isinstance(argumentos["ods"], ast.Constant) else None
                if type(ods) is not int or not 1 <= ods <= 17:
                    self.error("ods", donde, "«ods» tiene que ser un número del 1 al 17")
            try:
                datos = ast.literal_eval(argumentos["datos"]) if "datos" in argumentos else None
            except (ValueError, TypeError):
                continue  # se calcula en el guion: no se puede comprobar aquí
            if datos is None:
                continue
            if not (isinstance(datos, (list, tuple)) and len(datos) >= 2 and all(isinstance(f, (list, tuple)) for f in datos)
                    and len(datos[0]) >= 2 and len({len(f) for f in datos}) == 1):
                self.error("formato", donde, "«datos» es una lista de filas con las mismas columnas; la primera es la cabecera")

    def comprobar_marcas(self, valor, donde="", en_codigo=False):
        """Avisa de una comilla invertida suelta en una frase: se vería tal cual."""
        if isinstance(valor, dict):
            codigo = valor.get("tipo") == "codigo" or valor.get("codigo") is True
            for clave, v in valor.items():
                self.comprobar_marcas(v, "%s.%s" % (donde, clave) if donde else str(clave),
                                      codigo and clave not in ("titulo", "pregunta", "conclusion", "siguiente", "explicaciones"))
        elif isinstance(valor, (list, tuple)):
            for v in valor:
                self.comprobar_marcas(v, donde, en_codigo)
        elif isinstance(valor, str) and not en_codigo and marcas.sin_pareja(valor):
            self.aviso("marca_suelta", donde, "hay una comilla invertida sin pareja: el código dentro de una frase va `así`")

    def comprobar_contenido(self, datos):
        usados = {r["concepto"] for r in datos["retos"].values()}
        for i, c in datos["conceptos"].items():
            if i not in usados:
                self.error("concepto_sin_reto", "conceptos." + i, "ningún reto mide este concepto")
            if not c.get("tarea"):
                self.error("concepto_sin_tarea", "conceptos." + i, "falta la tarea de confianza («tarea»)")
        # Objetos que se gastan
        usos = {}
        for i, c in datos["cerraduras"].items():
            if c.get("objeto"):
                usos.setdefault(c["objeto"], []).append((i, c["tipo"]))
        for o, lista in usos.items():
            if any(t == "colocar" for _i, t in lista):
                if len(lista) > 1:
                    self.error("objeto_gastado", "objetos." + o, "se coloca en un sitio y hace falta en otro: " + ", ".join(i for i, _t in lista))
                if datos["objetos"][o]["reto"]:
                    self.error("objeto_gastado", "objetos." + o, "tiene un reto y se puede colocar antes de hacerlo")
        for i, c in datos["cerraduras"].items():
            if c["tipo"] == "colocar" and not any(i in capa.get("desde", {}).get("cerraduras", ())
                                                  for s in datos["salas"].values() for capa in s["capas"]):
                self.aviso("colocar_sin_capa", "cerraduras." + i, "al colocar el objeto no aparece nada en la sala")
        con_codigo = {o for c in datos["cerraduras"].values() for o in c.get("codigo_de", ())}
        for origen, fuente in [(i, r) for i, r in datos["retos"].items()] + [("sala:" + i, s) for i, s in datos["salas"].items()]:
            if fuente.get("recompensa", {}).get("digitos") and origen not in con_codigo:
                self.aviso("digitos_sin_uso", origen, "da dígitos que no abren ninguna cerradura")
        if len(datos["objetos"]) > 7:
            self.aviso("inventario", "objetos", "hay más de siete: comprueba que el inventario cabe en la barra")
        # Recomendaciones de diseño
        if not 4 <= len(datos["conceptos"]) <= 6:
            self.aviso("diseno", "conceptos", "hay %d; se recomiendan de 4 a 6" % len(datos["conceptos"]))
        tipos = {p["tipo"] for r in datos["retos"].values() for p in r["pasos"]}
        if len(tipos) < 3:
            self.aviso("diseno", "retos", "se usan %d tipos distintos; se recomiendan al menos tres" % len(tipos))
        con_tres = []
        for i, s in datos["salas"].items():
            if s.get("vista_de"):
                continue
            del_kit = [i] + [v for v, d in datos["salas"].items() if d.get("vista_de") == i]
            retos = [r for r in datos["retos"].values() if r["sala"] in del_kit]
            if len(retos) > 3:
                self.aviso("diseno", "salas." + i, "tiene %d retos; se recomiendan dos como mucho, más el final" % len(retos))
            elif len(retos) == 3:
                con_tres.append(i)
            zonas = [z for v in del_kit for z in datos["salas"][v]["zonas"].values()]
            if not any(all(k not in z for k in (*ACCIONES, "pasos")) and not z.get("variantes") for z in zonas):
                self.aviso("diseno", "salas." + i, "conviene que alguna zona sea solo ambiente")
        if len(con_tres) > 1:
            self.aviso("diseno", "salas", "hay más de una sala con tres retos (%s); solo la del final debería tenerlos" % ", ".join(con_tres))

    # Recorrido

    @staticmethod
    def simular(datos, forzadas=(), vetadas=()):
        """Hace todo lo que se puede hacer hasta que nada cambia, con unas cerraduras ya
        abiertas (`forzadas`) o sin poder abrir otras (`vetadas`). Las variantes no quitan
        acciones pendientes, así que el orden no influye en lo que se acaba consiguiendo."""
        p = Partida(datos)
        for o in datos["objetos_iniciales"]:
            p.obtener(o)
        accesibles = {datos["inicio"]}
        atajos = []

        def resolver(reto, zona=None):
            while reto not in p.retos and not p.sigue_en_otra_zona(reto, zona):
                p.superar_paso(reto)

        def pasar(origen, destino):
            if p.kit(destino) not in p.kits_visitados:
                atajos.append((origen, destino))
            accesibles.add(destino)
            p.ir_a(destino)

        anterior = None
        while anterior != (anterior := (len(p.obtenidos), len(p.retos), len(p.cerraduras), len(accesibles), len(p.visitadas), sum(p.pasos.values()))):
            for sala in sorted(accesibles):
                p.ir_a(sala)
                if datos["salas"][sala].get("salida"):
                    pasar(sala, datos["salas"][sala]["salida"]["a"])
                for nombre in datos["salas"][sala]["zonas"]:
                    z = p.zona(sala, nombre)
                    p.visitar(z)
                    if z.get("da"):
                        p.obtener(z["da"])
                    c = z.get("cerradura")
                    if c and c not in vetadas:
                        ficha = datos["cerraduras"][c]
                        if c in forzadas and c not in p.cerraduras:
                            p.cerraduras.add(c)
                            for o in ficha["da"]:
                                p.obtener(o)
                        elif p.se_puede_abrir(c):
                            p.probar(c, ficha.get("codigo"))
                        if c in p.cerraduras and ficha.get("lleva_a"):
                            accesibles.add(ficha["lleva_a"])
                            p.ir_a(ficha["lleva_a"])
                    if z.get("pasos"):
                        for r in p.retos_en(z["clave"]):
                            resolver(r, z["clave"])
                    if z.get("reto"):
                        resolver(z["reto"])
                    if z.get("va_a"):
                        pasar(sala, z["va_a"])
                for o in list(p.inventario):
                    if datos["objetos"][o]["reto"]:
                        resolver(datos["objetos"][o]["reto"])
        return p, accesibles, atajos

    def exigir_retos(self, datos):
        """Una cerradura que lleva a otra sala exige los retos de la suya que se pueden
        superar antes de abrirla: se simula la partida sin poder abrirla.

        En la segunda vuelta las demás puertas ya exigen los suyos. Así dos puertas de la
        misma sala no se bloquean entre sí, cada una con un reto que está tras la otra."""
        propios = {i: list(c["exige"]) for i, c in datos["cerraduras"].items()}
        puertas = {i: c.pop("sale_de") for i, c in datos["cerraduras"].items() if "sale_de" in c}
        for _vuelta in range(2):
            calculados = {}
            for i, salas in puertas.items():
                p = self.simular(datos, vetadas={i})[0]
                calculados[i] = propios[i] + [r for r, reto in datos["retos"].items()
                                              if r in p.retos and r not in propios[i] and p.kit(reto["sala"]) in salas]
            for i, exige in calculados.items():
                datos["cerraduras"][i]["exige"] = exige

    def comprobar_recorrido(self, datos):
        p, accesibles, atajos = self.simular(datos)
        for origen, destino in sorted(set(atajos)):
            self.error("sala_sin_cerradura", "salas." + destino, "se entra desde «%s» sin abrir ninguna cerradura, y se pueden saltar retos" % origen)
        for c, ficha in datos["cerraduras"].items():
            if c in p.cerraduras:
                continue
            q = self.simular(datos, {c})[0]
            if ficha.get("objeto") and ficha["objeto"] not in p.obtenidos and ficha["objeto"] in q.obtenidos:
                self.error("objeto_encerrado", "cerraduras." + c, "«%s» la abre, pero solo se consigue después de abrirla" % ficha["objeto"])
            encerrados = [r for r in list(ficha["exige"]) + ficha.get("codigo_de", []) if r not in p.retos and r in q.retos]
            if encerrados:
                self.error("reto_encerrado", "cerraduras." + c, "para abrirla hay que superar %s, que está detrás" % ", ".join(sorted(set(encerrados))))
            if ficha.get("objeto") and ficha["objeto"] not in q.obtenidos:
                self.error("objeto_inalcanzable", "cerraduras." + c, "la abre «%s», que no se consigue en ningún sitio" % ficha["objeto"])
        for r in datos["retos"]:
            if r not in p.retos:
                self.error("reto_inalcanzable", "retos." + r, "no se puede llegar a este reto: la partida no se puede terminar")
        for s in datos["salas"]:
            if s not in accesibles:
                self.aviso("sala_inalcanzable", "salas." + s, "no se puede entrar")
        for o in datos["objetos"]:
            if o not in p.obtenidos:
                self.aviso("objeto_sin_uso", "objetos." + o, "no se puede conseguir")

        # El reto y la zona desde la que se estudia tienen que ser de la misma sala.
        for s, sala in datos["salas"].items():
            for z, zona in sala["zonas"].items():
                for v in [zona] + zona.get("variantes", []):
                    r = v.get("reto")
                    if r and p.kit(datos["retos"][r]["sala"]) != p.kit(s):
                        self.error("reto_en_otra_sala", "%s.%s" % (s, z), "el reto «%s» dice estar en «%s»" % (r, datos["retos"][r]["sala"]))

        # Desde cualquier sala se tiene que poder volver a la primera.
        pasos = {}
        for s in accesibles:
            sala = datos["salas"][s]
            destinos = {sala["salida"]["a"]} if sala.get("salida") else set()
            for z in p.zonas(s):
                destinos.add(z.get("va_a"))
                destinos.add(datos["cerraduras"].get(z.get("cerradura"), {}).get("lleva_a"))
            pasos[s] = destinos - {None}
        for s in sorted(accesibles):
            vistas, cola = {s}, [s]
            while cola:
                for d in pasos.get(cola.pop(), ()):
                    if d not in vistas:
                        vistas.add(d)
                        cola.append(d)
            if datos["inicio"] not in vistas:
                self.error("sin_vuelta", "salas." + s, "no se puede volver: añade «salida» o una zona con «va_a»")
