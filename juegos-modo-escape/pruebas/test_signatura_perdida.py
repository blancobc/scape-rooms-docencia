"""Signatura perdida: las respuestas correctas y los errores previstos, con los valores escritos aquí."""
import sys
import unittest
from itertools import permutations, product

sys.dont_write_bytecode = True
from rutas import BIBLIOTECA, SCRIPTS, SIGNATURA_PERDIDA
sys.path.insert(0, str(SCRIPTS))

from comprobar_juego import comprobar
import correccion

# Los errores de cada paso, en el orden en que se miran: vale el primero que coincide.
ERRORES = {
    "ficha": [["valor_por_direccion", "indireccion_en_entero"],
              ["indireccion_sin_efecto", "puntero_no_cambia", "ultima_sin_efecto"]],
    "intercambiar": [["espera_referencia"],
                     ["sin_cambios", "llamada_sin_direccion", "cuerpo_sin_indireccion", "referencia_de_otro_lenguaje"]],
    "tomos": [["olvida_incremento", "suma_al_valor"],
              ["suma_es_valor", "ampersand_es_valor", "indireccion_es_direccion", "corchetes_es_direccion"]],
    "fichas-sin-libro": [["local_terminada", "null_utilizable", "array_no_valido", "direccion_no_valida"],
                         ["inicializacion", "recorrido", "comparacion_texto", "asignacion", "retorno"]],
    "prestamo": [["punto_en_puntero", "precedencia"],
                 ["retorno_antes", "acceso_sin_comprobar", "resta_antes"]],
}


class Base(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        cls.lector = comprobar(SIGNATURA_PERDIDA, BIBLIOTECA)
        assert not cls.lector.errores, cls.lector.errores
        cls.datos = cls.lector.datos


class Previsto(Base):
    def test_errores_en_su_orden_y_con_explicacion(self):
        self.assertEqual({r: [[e["error"] for e in p["errores"]] for p in d["pasos"]] for r, d in self.datos["retos"].items()}, ERRORES)
        for r, reto in self.datos["retos"].items():
            for n, paso in enumerate(reto["pasos"]):
                with self.subTest(reto=r, paso=n + 1):
                    self.assertEqual(set(paso["explicaciones"]), set(ERRORES[r][n]))

    def test_codigo_del_cajon(self):
        cajon = self.datos["cerraduras"]["cajon"]
        self.assertEqual((cajon["codigo"], cajon["exige"]), ("8321", ["ficha", "intercambiar"]))


class Correccion(Base):
    def corregir(self, reto, paso, respuesta):
        r = correccion.corregir(self.datos["retos"][reto]["pasos"][paso - 1], respuesta)
        return "correcta" if r["correcta"] else r["error"]

    def test_pieza_de_la_ficha(self):
        self.assertEqual([self.corregir("ficha", 1, {"pieza": p}) for p in ("&copias", "copias", "*copias")],
                         ["correcta", "valor_por_direccion", "indireccion_en_entero"])

    def test_cada_fila_de_las_tablas(self):
        """La respuesta correcta y, cambiando una sola fila, el error de esa fila."""
        for reto, paso, correcta, errores in (
                ("tomos", 2, dict(corchetes="Valor", suma="Dirección", indireccion="Valor", ampersand="Dirección"),
                 dict(corchetes="corchetes_es_direccion", suma="suma_es_valor", indireccion="indireccion_es_direccion", ampersand="ampersand_es_valor")),
                ("fichas-sin-libro", 1, dict(nulo="No", variable="Sí", local="No", array="Sí"),
                 dict(nulo="null_utilizable", variable="direccion_no_valida", local="local_terminada", array="array_no_valido"))):
            opciones = self.datos["retos"][reto]["pasos"][paso - 1]["opciones"]
            self.assertEqual(self.corregir(reto, paso, correcta), "correcta")
            for fila, error in errores.items():
                otra, = [o for o in opciones if o != correcta[fila]]
                with self.subTest(reto=reto, fila=fila):
                    self.assertEqual(self.corregir(reto, paso, dict(correcta, **{fila: otra})), error)

    def test_linea_que_falla(self):
        self.assertEqual({n: self.corregir("fichas-sin-libro", 2, {"linea": str(n)}) for n in (1, 2, 3, 4, 5, 9)},
                         {1: "inicializacion", 2: "recorrido", 3: "comparacion_texto", 4: "correcta", 5: "asignacion", 9: "retorno"})

    def test_acceso_al_campo(self):
        """El reto 5 acepta las dos formas."""
        self.assertEqual({p: self.corregir("prestamo", 1, {"acceso": p}) for p in ("libro->copias", "(*libro).copias", "*libro.copias", "libro.copias")},
                         {"libro->copias": "correcta", "(*libro).copias": "correcta", "*libro.copias": "precedencia", "libro.copias": "punto_en_puntero"})

    def test_ordenar(self):
        """De los 24 órdenes solo vale uno, y los demás tienen un error con nombre."""
        resultados = {o: self.corregir("prestamo", 2, dict(enumerate(o, 1))) for o in permutations(("nulo", "copias", "resta", "fin"))}
        self.assertEqual([o for o, r in resultados.items() if r == "correcta"], [("nulo", "copias", "resta", "fin")])
        self.assertNotIn("otro", resultados.values())
        self.assertEqual(resultados["nulo", "resta", "copias", "fin"], "resta_antes")
        self.assertEqual(resultados["copias", "nulo", "resta", "fin"], "acceso_sin_comprobar")
        # Con dos errores a la vez, vale el primero de la lista.
        self.assertEqual(resultados["fin", "nulo", "resta", "copias"], "retorno_antes")

    def test_escribir(self):
        for valores, error in (((8, 3), "correcta"), ((5, 3), "indireccion_sin_efecto"), ((9, 2), "puntero_no_cambia"), ((8, 2), "ultima_sin_efecto"), ((3, 8), "otro")):
            self.assertEqual(self.corregir("ficha", 2, dict(zip(("copias", "otras"), map(str, valores)))), error)
        self.assertEqual([self.corregir("tomos", 1, {"c1": v}) for v in ("40", "30", "22", "50")], ["correcta", "olvida_incremento", "suma_al_valor", "otro"])

    def test_intercambiar(self):
        self.assertEqual([self.corregir("intercambiar", 1, dict(x=x, y=y)) for x, y in (("1", "2"), ("2", "1"), ("0", "0"))], ["correcta", "espera_referencia", "otro"])
        piezas = [h["piezas"] for h in self.datos["retos"]["intercambiar"]["pasos"][1]["huecos"]]
        todas = {c: self.corregir("intercambiar", 2, dict(zip(("parametro", "cuerpo", "llamada"), c))) for c in product(*piezas)}
        self.assertEqual([c for c, r in todas.items() if r == "correcta"], [("int *", "*", "&")])
        self.assertEqual((todas["int ", "", ""], todas["int *", "*", ""], todas["int *", "", "&"]), ("sin_cambios", "llamada_sin_direccion", "cuerpo_sin_indireccion"))
        self.assertEqual({r for c, r in todas.items() if c[0] == "int &"}, {"referencia_de_otro_lenguaje"})

    def test_varias_filas_falladas(self):
        """Se registra el primer error de la lista, no el de la primera fila."""
        self.assertEqual(self.corregir("tomos", 2, dict(corchetes="Dirección", suma="Valor", indireccion="Dirección", ampersand="Valor")), "suma_es_valor")
        self.assertEqual(self.corregir("fichas-sin-libro", 1, dict(nulo="Sí", variable="No", local="Sí", array="No")), "local_terminada")


if __name__ == "__main__":
    unittest.main()
