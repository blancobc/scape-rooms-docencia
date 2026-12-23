"""Pruebas de los módulos de la plantilla que no dependen de Ren'Py."""
import csv
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
from rutas import PLANTILLA, SKILL, TRABAJO
sys.path.insert(0, str(PLANTILLA))

import correccion as c
import medidas_material as m
import marcas
from estado_partida import frases
from registro_partida import CAMPOS, Registro
from reloj_partida import Reloj


def paso(campos, correctas, errores=()):
    return dict(tipo="escribir", campos=campos, correctas=correctas, errores=[dict(cuando=q, error=e) for q, e in errores])


class Correccion(unittest.TestCase):
    def test_numeros(self):
        for texto, valor in (("2", "2"), ("2,50", "2.5"), (" 2.0 ", "2"), ("−3", "-3"), ("007", "7"), ("-0", "0"), ("100", "100"), (".5", "0.5")):
            self.assertEqual(c.leer_numero(texto), valor)
        for texto in ("", "a", "1.2.3", "-", "1e3", ","):
            self.assertRaises(c.RespuestaNoValida, c.leer_numero, texto)

    def test_miles(self):
        for texto in ("1.500", "12.000", "1.234.567", "-1.500", "1.500,25"):
            with self.assertRaisesRegex(c.RespuestaNoValida, "Usa la coma para los decimales y no separes los miles"):
                c.leer_numero(texto)
        for texto, valor in (("0.125", "0.125"), ("2.5", "2.5"), ("1,500", "1.5"), ("1500", "1500"), ("1500.250", "1500.25"), ("1 500", "1500")):
            self.assertEqual(c.leer_numero(texto), valor)

    def test_horas(self):
        self.assertEqual(c.leer_hora("9:05"), c.leer_hora("09.05.00"))
        for texto in ("24:00", "9:60", "9", "9:5"):
            self.assertRaises(c.RespuestaNoValida, c.leer_hora, texto)

    def test_texto(self):
        self.assertEqual(c.leer_texto("  IBÁÑEZ  lópez "), c.leer_texto("Ibañez Lopez"))
        self.assertNotEqual(c.leer_texto("A", True), c.leer_texto("a", True))

    def test_varios_campos_y_orden_de_errores(self):
        p = paso([dict(id="a", formato="numero"), dict(id="b", formato="numero")], [dict(a="8", b="3"), dict(a="3", b="8")],
                 [(dict(a="5"), "primero"), (dict(b="2"), "segundo")])
        self.assertTrue(c.corregir(p, dict(a="8,0", b="3"))["correcta"])
        self.assertTrue(c.corregir(p, dict(a="3", b="8"))["correcta"])
        self.assertEqual(c.corregir(p, dict(a="5", b="2"))["error"], "primero")
        self.assertEqual(c.corregir(p, dict(a="8", b="2"))["error"], "segundo")
        self.assertEqual(c.corregir(p, dict(a="1", b="1"))["error"], "otro")
        self.assertRaises(c.RespuestaNoValida, c.corregir, p, dict(a="8", b=""))

    def test_extension(self):
        c.registrar("propio", corregir=lambda paso, r: (r == 1, "mal", str(r), "texto"))
        self.addCleanup(c.TIPOS.pop, "propio")
        self.assertEqual(c.corregir(dict(tipo="propio"), 2), dict(correcta=False, error="mal", opcion="2", texto="texto"))


class Material(unittest.TestCase):
    FOLIO = dict(tamano=[659, 813], margen=(0.07, 0.06, 0.07, 0.05))

    def medir(self, largo, **extra):
        return m.codigo(dict(texto="x" * largo + "\ny", soporte=self.FOLIO, **extra))

    def test_codigo(self):
        self.assertEqual(self.medir(41), (16, True))
        self.assertEqual(self.medir(42), (15, True))
        self.assertEqual(self.medir(48), (14, True))
        self.assertEqual(self.medir(60), (14, False))
        self.assertEqual(self.medir(60, tamano_texto=10), (10, True))


    def senalar(self, largo, lineas=1, **extra):
        texto = "\n".join(["x" * largo] * lineas)
        return m.para_senalar(dict(tipo="codigo", texto=texto, soporte=self.FOLIO, **extra))

    def test_senalar(self):
        self.assertIn("soporte", self.senalar(41))
        self.assertNotIn("soporte", self.senalar(42))
        self.assertTrue(m.cabe_a_lo_ancho(self.senalar(50)))
        self.assertFalse(m.cabe_a_lo_ancho(self.senalar(51)))
        self.assertIn("soporte", self.senalar(10, 16))
        self.assertNotIn("soporte", self.senalar(10, 17))
        self.assertTrue(m.cabe_a_lo_alto(self.senalar(10, 17)))
        # Si no cabe de ninguna forma, se queda en el papel y se desplaza.
        self.assertIn("soporte", self.senalar(10, 30))


class TiposNuevos(unittest.TestCase):
    def test_completar(self):
        p = dict(tipo="completar", huecos=[dict(id="a", piezas=["", "*"]), dict(id="b", piezas=["x", "y"])],
                 correctas=[dict(a="", b="x")], errores=[dict(cuando=dict(a="*"), error="sobra")])
        self.assertRaises(c.RespuestaNoValida, c.corregir, p, dict(b="x"))
        self.assertRaises(c.RespuestaNoValida, c.corregir, p, dict(a=None, b="x"))
        self.assertEqual(c.corregir(p, dict(a="", b="x")), dict(correcta=True, error="", opcion="a=,b=x", texto="a: nada | b: x"))
        self.assertEqual(c.corregir(p, dict(a="*", b="x"))["error"], "sobra")
        self.assertEqual(c.corregir(p, dict(a="", b="y"))["error"], "otro")

    def test_ordenar(self):
        p = dict(tipo="ordenar", elementos=[dict(id=i, texto=i.upper()) for i in "abcd"], correctas=[dict(a=1, b=2, c=3, d=4)],
                 errores=[dict(cuando=[["d", "!=", 4]], error="ultima"), dict(cuando=[["c", "<", "b"], ["a", "=", 1]], error="cruzados")])
        orden = lambda texto: {n: e for n, e in enumerate(texto, 1)}
        self.assertRaises(c.RespuestaNoValida, c.corregir, p, orden("abc"))
        self.assertRaises(c.RespuestaNoValida, c.corregir, p, {1: "a", 2: None, 3: "c", 4: "d"})
        self.assertTrue(c.corregir(p, orden("abcd"))["correcta"])
        self.assertEqual(c.corregir(p, orden("abdc"))["error"], "ultima")
        self.assertEqual(c.corregir(p, orden("acbd"))["error"], "cruzados")
        self.assertEqual(c.corregir(p, orden("bacd"))["error"], "otro")
        self.assertEqual(c.corregir(p, orden("bacd"))["texto"], "1. B | 2. A | 3. C | 4. D")

    def test_senalar(self):
        p = dict(tipo="senalar", marca="linea", pulsables=[dict(id="1", texto="uno"), dict(id="2", texto="dos"), dict(id="3", texto="tres")],
                 correctas=[dict(linea="1")], errores=[dict(cuando=dict(linea="2"), error="cerca")])
        self.assertRaises(c.RespuestaNoValida, c.corregir, p, {})
        self.assertTrue(c.corregir(p, dict(linea="1"))["correcta"])
        self.assertEqual(c.corregir(p, dict(linea="2")), dict(correcta=False, error="cerca", opcion="linea=2", texto="dos"))
        self.assertEqual(c.corregir(p, dict(linea="3"))["error"], "otro")


class MarcasDeFallo(unittest.TestCase):
    """Qué se marca al fallar y de qué habla el mensaje."""
    TABLA = dict(tipo="tabla", filas=[dict(id=i, texto="Fila " + i) for i in "abc"], opciones=["1", "2", "3"],
                 correctas=[dict(a="1", b="1", c="1")], explicaciones=dict(dos="Dos.", una="Una.", otro="Otro."),
                 errores=[dict(cuando=dict(a="2", b="2"), error="dos"), dict(cuando=dict(a="2"), error="una"), dict(cuando=dict(a="1", b="3"), error="una")])
    HUECOS = dict(tipo="completar", huecos=[dict(id=i, piezas=["1", "2", "3"]) for i in "abc"], correctas=[dict(a="1", b="1", c="1")],
                  errores=[dict(cuando=dict(a="2"), error="una")], plantilla=[[[["hueco", "a"], ["hueco", "b"]]], [[["hueco", "a"], ["hueco", "c"]]]])
    ORDEN = dict(tipo="ordenar", elementos=[dict(id=i, texto=i.upper()) for i in "abcd"], correctas=[dict(a=1, b=2, c=3, d=4)],
                 errores=[dict(cuando=[["d", "<", "c"]], error="cruzados"), dict(cuando=[["b", "=", 1], ["d", "=", 4]], error="con_uno_bien")])

    def ver(self, p, repaso=False, **respuesta):
        r = c.marcas_de_fallo(p, respuesta, repaso)
        return "".join(r["mal"]), "".join(r["foco"]), r["borde"], r["comienzo"]

    def orden(self, texto, repaso=False):
        r = c.marcas_de_fallo(self.ORDEN, dict(enumerate(texto, 1)), repaso)
        return "".join(r["mal"]), r["borde"], r["comienzo"]

    def test_tabla(self):
        # Un error con dos claves, una clave, y una clave que está bien: de esa no se habla.
        self.assertEqual(self.ver(self.TABLA, a="2", b="2", c="2"), ("abc", "ab", True, "En lo que lleva borde: "))
        self.assertEqual(self.ver(self.TABLA, a="2", b="2", c="1"), ("ab", "ab", False, "En lo marcado: "))
        self.assertEqual(self.ver(self.TABLA, a="2", b="1", c="2"), ("ac", "a", True, "En «Fila a»: "))
        self.assertEqual(self.ver(self.TABLA, a="1", b="3", c="2"), ("bc", "b", True, "En «Fila b»: "))
        # `otro`: de todo lo que está mal.
        self.assertEqual(self.ver(self.TABLA, a="3", b="2", c="1"), ("ab", "ab", False, "En lo marcado: "))
        self.assertEqual(self.ver(self.TABLA, a="1", b="1", c="2"), ("c", "c", False, "En «Fila c»: "))

    def test_completar(self):
        # Un hueco repetido son dos en pantalla.
        self.assertEqual(self.ver(self.HUECOS, a="2", b="2", c="1"), ("ab", "a", True, "En los huecos con borde: "))
        self.assertEqual(self.ver(self.HUECOS, a="1", b="2", c="1"), ("b", "b", False, "En el hueco marcado: "))
        self.assertEqual(self.ver(self.HUECOS, a="1", b="2", c="2"), ("bc", "bc", False, "En los huecos marcados: "))
        self.assertEqual(self.ver(dict(self.HUECOS, errores=[dict(cuando=dict(b="2"), error="una")]), a="2", b="2", c="1")[1:], ("b", True, "En el hueco con borde: "))

    def test_escribir(self):
        p = dict(tipo="escribir", campos=[dict(id="a", etiqueta="Año:", formato="numero"), dict(id="b")], correctas=[dict(a="1", b="x")],
                 errores=[dict(cuando=dict(b="y"), error="una")])
        self.assertEqual(self.ver(p, a="2", b="X"), ("a", "a", False, "En «Año»: "))
        self.assertEqual(self.ver(p, a="1,0", b="y"), ("b", "b", False, "En lo marcado: "))
        self.assertEqual(self.ver(p, a="2", b="y"), ("ab", "b", True, "En lo que lleva borde: "))

    def test_ordenar(self):
        self.assertEqual(self.orden("bdca"), ("d", False, "En lo marcado: "))
        self.assertEqual(self.orden("abdc"), ("dc", False, "En lo marcado: "))
        self.assertEqual(self.orden("bacd"), ("b", False, "En lo marcado: "))   # nombra también a d, que está bien
        self.assertEqual(self.orden("acbd"), ("c", False, "En lo marcado: "))   # otro: el primero fuera de su puesto
        self.assertEqual(self.orden("abdc", True)[0], "dc")

    def test_varias_soluciones(self):
        p = dict(self.TABLA, correctas=[dict(a="1", b="1", c="1"), dict(a="3", b="3", c="3")])
        self.assertEqual(self.ver(p, a="3", b="3", c="1")[0], "c")
        self.assertEqual(self.ver(p, a="1", b="3", c="1")[0], "b")
        # Los mensajes previstos cubren las dos soluciones.
        self.assertIn("En «Fila c»: Otro.", c.avisos_de_error(p, False))

    def test_sin_marcas(self):
        uno = dict(tipo="tabla", filas=[dict(id="a", texto="A")], opciones=["1", "2"], correctas=[dict(a="1")], errores=[], explicaciones={})
        self.assertIsNone(c.marcas_de_fallo(uno, dict(a="2")))
        self.assertIsNone(c.marcas_de_fallo(dict(tipo="senalar", marca="linea", correctas=[dict(linea="1")]), dict(linea="2")))
        self.assertEqual(c.avisos_de_error(uno, False), [c.EXPLICACION_OTRO])
        self.assertEqual(c.avisos_de_error(uno, True), [c.AVISO_REPASO, c.AVISO_REPETIDA])

    def test_repaso(self):
        self.assertEqual(self.ver(self.TABLA, True, a="2", b="1", c="2")[:3], ("ac", "ac", False))
        marcas = c.marcas_de_fallo(self.TABLA, dict(a="2", b="1", c="2"), True)
        self.assertEqual(c.aviso_de_fallo(self.TABLA, "una", marcas, True), "Lo marcado no es correcto. Te queda un intento.")
        self.assertEqual(c.avisos_de_error(self.TABLA, True), [c.AVISO_REPASO_MARCADO, c.AVISO_REPETIDA])

    def test_cambiar_una_parte(self):
        dada = dict(a="2", b="2", c="2")
        marcas = c.marcas_de_fallo(self.TABLA, dada)
        siguen = lambda ahora: "".join(i for i in "abc" if c.sigue_marcada(self.TABLA, marcas, i, ahora, dada))
        self.assertEqual([siguen(dada), siguen(dict(dada, a="1")), siguen(dict(dada, a="3", c="1")), siguen(dada)], ["abc", "bc", "b", "abc"])
        self.assertFalse(c.sigue_marcada(self.TABLA, marcas, "a", dada, None))
        orden = dict(enumerate("abdc", 1))
        marcas = c.marcas_de_fallo(self.ORDEN, orden)
        self.assertEqual([c.sigue_marcada(self.ORDEN, marcas, i, {**orden, 3: None}, orden) for i in "dc"], [False, True])

    def test_aviso_sin_marca(self):
        """«Con borde» deja de decirse cuando ya no hay ningún borde; el nombre de una fila, no."""
        dada = dict(a="2", b="2", c="2")
        for p, sin_a in ((self.HUECOS, "Texto."), (self.TABLA, "En lo que lleva borde: Texto.")):
            marcas = c.marcas_de_fallo(p, dada)
            aviso = marcas["comienzo"] + "Texto."
            self.assertEqual(c.aviso_sin_marca(p, marcas, aviso, dict(dada, c="1"), dada), aviso)
            self.assertEqual(c.aviso_sin_marca(p, marcas, aviso, dict(dada, a="1"), dada), sin_a)
        una = dict(a="2", b="1", c="2")
        marcas = c.marcas_de_fallo(self.TABLA, una)
        self.assertEqual(c.aviso_sin_marca(self.TABLA, marcas, "En «Fila a»: Una.", dict(una, a="1"), una), "En «Fila a»: Una.")

    def test_todos_los_mensajes_estan_previstos(self):
        """El comprobador mide `avisos_de_error`: ningún mensaje de la partida puede faltar ahí."""
        from itertools import permutations, product
        for p in (self.TABLA, dict(self.TABLA, correctas=[dict(a="1", b="1", c="1"), dict(a="3", b="3", c="3")]), self.HUECOS, self.ORDEN):
            if p["tipo"] == "ordenar":
                respuestas = [dict(enumerate(o, 1)) for o in permutations("abcd")]
            else:
                respuestas = [dict(zip("abc", v)) for v in product("123", repeat=3)]
            previstos, vistos = set(c.avisos_de_error(p, False)), set()
            for r in respuestas:
                corregida = c.corregir(p, r)
                if not corregida["correcta"]:
                    vistos.add(c.aviso_de_fallo(p, corregida["error"], c.marcas_de_fallo(p, r), False))
            self.assertLessEqual(vistos, previstos)

    def test_legible(self):
        self.assertEqual(c.legible(self.TABLA, dict(a="2", b="1", c="1"), ["a"]), "Fila a → \ue0002\ue001\nFila b → 1\nFila c → 1")
        self.assertNotIn("\ue000", c.legible(self.TABLA, dict(a="2", b="1", c="1")))


class Marcas(unittest.TestCase):
    def test_con_letra(self):
        self.assertEqual(marcas.con_letra("usa `a->b` y `int *`", "F"), "usa {font=F}a\u2011>b{/font} y {font=F}int\u00a0*{/font}")
        largo = "if (elegido == NULL || total > 0)"
        self.assertEqual(marcas.con_letra("`%s`" % largo, "F"), "{font=F}%s{/font}" % largo)
        for igual in ("sin marcas -> nada", "una ` suelta", "``", "abre `aquí\ny` cierra"):
            self.assertEqual(marcas.con_letra(igual, "F"), igual)

    def test_sin_marcas(self):
        self.assertEqual(marcas.sin_marcas("usa `a` y `b`"), "usa a y b")
        self.assertEqual([marcas.sin_pareja(t) for t in ("`a`", "`a", "`a` y `", "a")], [False, True, True, False])

    def test_csv(self):
        """Sin marcas en las frases; el código se guarda tal cual, aunque lleve comillas invertidas."""
        p = dict(tipo="tabla", filas=[dict(id="f1", texto="`x`")], correctas=[dict(f1="`1`")])
        r = c.corregir(p, dict(f1="`1`"))
        self.assertEqual((r["correcta"], r["opcion"], r["texto"]), (True, "f1=1", "x: 1"))
        self.assertEqual(c.corregir(dict(p, codigo=True), dict(f1="`1`"))["texto"], "`x`: `1`")
        e = dict(tipo="escribir", campos=[dict(id="a", etiqueta="`a`"), dict(id="b")], correctas=[])
        self.assertEqual(c.corregir(e, dict(a="`1`", b="2"))["texto"], "a: `1` | b: 2")


class Frases(unittest.TestCase):
    def test_formas(self):
        self.assertEqual(frases(None), [])
        self.assertEqual(frases("a"), [(None, "a")])
        self.assertEqual(frases(["a", {"x": "b"}]), [(None, "a"), ("x", "b")])


class RelojYRegistro(unittest.TestCase):
    def test_reloj(self):
        ahora = [0.0]
        r = Reloj(60, lambda: ahora[0])
        r.iniciar()
        r.penalizar(30)
        ahora[0] = 31
        self.assertEqual(r.restante(), -1)
        self.assertTrue(r.comprobar_agotado())
        self.assertFalse(r.comprobar_agotado())

    def test_sin_reloj(self):
        r = Reloj(None)
        r.iniciar()
        r.penalizar(30)
        self.assertIsNone(r.restante())
        self.assertFalse(r.comprobar_agotado())
        self.assertEqual(r.penalizacion, 0)

    def test_columnas_de_la_guia(self):
        guia = (SKILL / "references" / "evaluacion.md").read_text(encoding="utf-8").split("## 3. El CSV")[1].split("- `decision`")[0]
        columnas = [n for linea in guia.splitlines() if linea.startswith("| ") for n in re.findall(r"`(\w+)`", linea)]
        self.assertEqual(CAMPOS, columnas)

    def test_csv(self):
        TRABAJO.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=TRABAJO) as carpeta:
            r = Registro(carpeta, "un-juego", "adquisicion", {"a": "c01"})
            r.empezar_reto("a")
            r.respuesta("a", 1, "x", False, error_tipo="otro")
            r.respuesta("a", 1, "y;\"z\"\n", True)
            r.respuesta("a", 2, "y", True)
            r.terminar_reto("a")
            r.terminar("abandonada")
            r.anotar("fin_partida")
            crudo = Path(r.ruta).read_bytes()
            self.assertTrue(crudo.startswith(b"\xef\xbb\xbf"))
            with open(r.ruta, encoding="utf-8-sig", newline="") as f:
                filas = list(csv.DictReader(f, delimiter=";"))
        respuestas = [f for f in filas if f["evento"] == "respuesta"]
        self.assertEqual([(f["decision"], f["intento"], f["errores_acumulados"], f["acierto_primera"], f["concepto"]) for f in respuestas],
                         [("a.1", "1", "1", "0", "c01"), ("a.1", "2", "1", "0", "c01"), ("a.2", "1", "0", "1", "c01")])
        self.assertEqual(respuestas[1]["opcion"], "y;\"z\"\n")
        self.assertEqual({f["version"] for f in filas}, {"3"})
        self.assertEqual({f["estado_partida"] for f in filas}, {"abandonada"})
        self.assertRaises(ValueError, r.anotar, "x", columna_mala=1)


class PlantillaNeutra(unittest.TestCase):
    def test_sin_nada_de_un_juego(self):
        juego = r"vaso|encargada|cafeter|puntero|bibliograf|\bcitar\b|ticket\b(?!-blanco)|abonar|compuerta"
        disciplina = r"|\buml\b|transici[oó]n|diagrama"  # solo en su extensión
        # Solo el código común: las guías y el juego de ejemplo necesitan casos concretos.
        rutas = [r for c in ("scripts", "assets/plantilla", "assets/extensiones") for r in (SKILL / c).rglob("*")]
        for ruta in rutas:
            if ruta.suffix in (".py", ".rpy", ".md", ".yaml"):
                prohibido = juego if "extensiones" in ruta.parts else juego + disciplina
                with self.subTest(ruta=ruta.name):
                    self.assertIsNone(re.search(prohibido, ruta.read_text(encoding="utf-8"), re.I))


if __name__ == "__main__":
    unittest.main()
