"""Extensión diagrama-estados y Vaso Doble, comparado con el piloto."""
import copy
import os
import shutil
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path

sys.dont_write_bytecode = True
from rutas import BIBLIOTECA, EJEMPLO, SCRIPTS, TRABAJO, VASO_DOBLE as VASO
sys.path.insert(0, str(SCRIPTS))

import yaml
from comprobar_juego import comprobar
from crear_juego import crear
from estado_partida import Partida
from leer_juego import EXTENSIONES, leer_extension, leer_yaml

ext = leer_extension("diagrama-estados")
import correccion
import diagrama_estados
import maquina_estados


class Base(unittest.TestCase):
    def setUp(self):
        TRABAJO.mkdir(exist_ok=True)
        self.carpeta = Path(tempfile.mkdtemp(dir=TRABAJO))
        self.addCleanup(shutil.rmtree, self.carpeta)

    def revisar(self, cambio=None, origen=VASO):
        juego = copy.deepcopy(leer_yaml(origen / "juego.yaml"))
        if cambio:
            cambio(juego)
        (self.carpeta / "juego.yaml").write_text(yaml.safe_dump(juego, allow_unicode=True, sort_keys=False), encoding="utf-8")
        shutil.copyfile(origen / "guion.rpy", self.carpeta / "guion.rpy")
        return comprobar(self.carpeta, BIBLIOTECA)

    def rechaza(self, codigo, cambio):
        lector = self.revisar(cambio)
        self.assertIn(codigo, [e[0] for e in lector.errores], lector.errores)


# Clasificación de las reparaciones en el piloto (escape_reto1.rpy … escape_reto5.rpy), copiada tal cual.
def piloto_1(ts):
    con_abono = frozenset(t["id"] for t in ts if t.get("accion") and t["accion"][0] == "abonar")
    return {frozenset(["t3"]): None, frozenset(["t2", "t3"]): "sin_cambios", frozenset(["t2"]): "abono_al_validar",
            frozenset(["t1"]): "abono_al_iniciar", frozenset(["t4"]): "abono_al_retirar", frozenset(): "sin_abono"}.get(con_abono, "varios_abonos")


def piloto_2(ts):
    guardas = {t["id"]: tuple(t["guarda"]) for t in ts}
    acepta, rechaza = guardas["ta"], guardas["tr"]
    if acepta[1:] == (">=", 8.0) and rechaza[1:] == ("<=", 8.0):
        return "sin_cambios"
    if acepta[1:] == (">", 8.0) and rechaza[1:] == ("<=", 8.0):
        return "limite_en_rechazo"
    if acepta[1:] == (">", 8.0) and rechaza[1:] == ("<", 8.0):
        return "limite_sin_salida"
    if acepta[1:] == (">=", 8.0) and rechaza[1:] == ("<", 8.0):
        return None
    if acepta[2] != rechaza[2]:
        return "valores_distintos"
    return "operadores"


def piloto_3(ts):
    t = ts[2]
    if t["origen"] != "Esperando vaso":
        return "origen_desde_" + {"Disponible": "disponible", "Validando vaso": "validando"}[t["origen"]]
    return None if t["parametro"] == 5 else "plazo_%d_s" % t["parametro"]


def piloto_4(ts):
    t = ts[1]
    if t["evento"] == "at" and t["parametro"] == 86400 + 8 * 3600:
        return None
    return {"completion": "sin_evento", "after": "after_como_hora", "at": "at_hoy"}[t["evento"]]


def piloto_5(ts):
    t = ts[0]
    if t["evento"] == "when":
        return None if t["parametro"] == "depositoLleno" else "condicion_inversa"
    return {"llamada": "guarda_sin_evento", "after": "plazo"}[t["evento"]]


class ComoElPiloto(Base):
    def test_todas_las_reparaciones_se_clasifican_igual(self):
        datos = self.revisar().datos
        for reto, piloto, total in (("r1", piloto_1, 16), ("r2", piloto_2, 144), ("r3", piloto_3, 12), ("r4", piloto_4, 4), ("r5", piloto_5, 4)):
            paso = datos["retos"][reto]["pasos"][1]
            ranuras = {"%s.%s" % (i, r["id"]): len(r["opciones"]) for i, lista in paso["piezas"].items() for r in lista}
            combinaciones = list(product(*map(range, ranuras.values())))
            self.assertEqual(len(combinaciones), total)
            for indices in combinaciones:
                respuesta = dict(zip(ranuras, indices))
                r = correccion.corregir(paso, respuesta)
                self.assertEqual((r["correcta"], r["error"]), (piloto(diagrama_estados.transiciones(paso, respuesta)) is None,
                                                               piloto(diagrama_estados.transiciones(paso, respuesta)) or ""), (reto, respuesta))

    def test_tabla_del_reto_2(self):
        """clasificar_diagnostico_reto2 del piloto."""
        paso = self.revisar().datos["retos"]["r2"]["pasos"][0]
        for menor, limite, mayor in product(paso["opciones"], repeat=3):
            if (menor, limite, mayor) == ("Rechazado", "Las dos", "Aceptado"):
                esperado = ""
            elif (menor, mayor) != ("Rechazado", "Aceptado"):
                esperado = "lectura_guardas"
            else:
                esperado = {"Rechazado": "limite_rechazado", "Aceptado": "solo_primera_guarda", "Ninguna": "limite_ninguna"}[limite]
            self.assertEqual(correccion.corregir(paso, dict(f1=menor, f2=limite, f3=mayor))["error"], esperado)

    def test_encuestas_y_codigo(self):
        datos = self.revisar().datos
        self.assertEqual([c["id"] for c in datos["encuestas"]["confianza"]], ["interpretacion", "acciones", "guardas", "after", "at", "when"])
        self.assertEqual(datos["encuestas"]["preseleccion"], 3)
        self.assertEqual(datos["cerraduras"]["candado"]["codigo"], "1258")
        self.assertEqual((datos["ajustes"]["limite_s"], datos["ajustes"]["coste_pista_s"]), (1800, [60, 120, 180]))

    def test_etiquetas_del_diagrama(self):
        r5 = self.revisar().datos["retos"]["r5"]["pasos"][1]
        self.assertEqual([maquina_estados.etiqueta(diagrama_estados.transiciones(r5, {"t1.evento": n})[0], 1) for n in range(4)],
                         [e + " / bloquearDevoluciones()" for e in ("comprobarCapacidad() [depositoLleno]", "when(depositoLleno)", "after(5 s)", "when(not depositoLleno)")])


class PasoEnOtraZona(Base):
    def test_recorrido(self):
        p = Partida(self.revisar().datos)
        self.assertEqual(p.retos_en("panel.editor"), [])
        self.assertFalse(p.sigue_en_otra_zona("r1"))
        p.superar_paso("r1")
        self.assertTrue(p.sigue_en_otra_zona("r1"))
        self.assertFalse(p.sigue_en_otra_zona("r1", "panel.editor"))
        self.assertEqual(p.retos_en("panel.editor"), ["r1"])
        self.assertEqual(p.probar("candado", "1258"), "pendiente")
        self.assertNotIn("r5", p.retos_con_pista())

    def test_zona_a_la_que_no_se_llega(self):
        """Si el editor está tras el candado que piden las reparaciones, no se puede terminar."""
        self.rechaza("reto_encerrado", lambda j: j["cerraduras"].update(panel=dict(
            tipo="codigo", nombre="Panel", codigo_de=["r1"], lleva_a="panel")))

    def test_mal_escrito(self):
        self.rechaza("zona_inexistente", lambda j: j["retos"]["r1"]["pasos"][1].update(zona="panel.nada"))
        self.rechaza("falta", lambda j: j["salas"]["panel"]["zonas"]["editor"].pop("pasos"))
        self.rechaza("formato", lambda j: j["retos"]["r1"]["pasos"][0].update(zona="panel.editor"))


class DiagramasRotos(Base):
    def en_r1(self, **cambios):
        return lambda j: j["retos"]["r1"]["pasos"][1].update(cambios)

    def test_ya_es_correcto(self):
        self.rechaza("diagrama_correcto", lambda j: j["retos"]["r1"]["material"]["transiciones"]["t2"].pop("accion"))

    def test_sin_solucion(self):
        self.rechaza("sin_solucion_correcta", self.en_r1(errores=[], piezas=dict(t1=dict(accion=["", "abonar(1 €)"]))))

    def test_formato(self):
        self.rechaza("diagrama", self.en_r1(piezas=dict(t9=dict(accion=["", "abonar(1 €)"]))))
        self.rechaza("diagrama", self.en_r1(piezas=dict(t2=dict(accion=["", "otra()"]))))
        self.rechaza("diagrama", self.en_r1(piezas=dict(t2=dict(plazo=["1 s", "2 s"]))))
        self.rechaza("respuesta", self.en_r1(errores=[dict(cuando={"t2.accion": "nada()"}, error="x")]))
        self.rechaza("clave_desconocida", self.en_r1(correctas=[1]))
        self.rechaza("diagrama", lambda j: j["retos"]["r1"]["material"]["transiciones"]["t1"].update(a="Ninguno"))
        self.rechaza("diagrama", lambda j: j["retos"]["r3"]["material"]["transiciones"]["t3"].update(evento="after(5)"))
        self.rechaza("formato", lambda j: j["retos"]["r1"].update(material=dict(tipo="texto", texto="x")))

    def test_secciones_mal_formadas_no_rompen_el_comprobador(self):
        for clave in ("piezas", "casos", "errores", "otros", "frases_total"):
            for valor in (None, "texto", ["a"], {"x": None}, {"t2": {"accion": None}}):
                with self.subTest(clave=clave, valor=valor):
                    self.revisar(self.en_r1(**{clave: valor}))
        for clave in ("estados", "transiciones", "papel", "titulo"):
            for valor in (None, "texto", ["a"], {"x": None}):
                with self.subTest(clave=clave, valor=valor):
                    self.revisar(lambda j: j["retos"]["r1"]["material"].update({clave: valor}))


class SoloSiSeUsa(Base):
    def archivos(self, origen):
        return {p.name for p in (crear(self.revisar(origen=origen)) / "game").iterdir()}

    def test_se_copia_solo_a_quien_la_usa(self):
        propios = {p.name for p in (EXTENSIONES / "diagrama-estados" / "game").iterdir() if p.suffix in (".py", ".rpy")}
        self.assertEqual(len(propios), 3)
        self.assertLessEqual(propios, self.archivos(VASO))
        shutil.rmtree(self.carpeta / "renpy")
        muestra = self.archivos(EJEMPLO)
        self.assertFalse(propios & muestra)
        for ruta in (self.carpeta / "renpy" / "game").rglob("*"):
            if ruta.suffix in (".py", ".rpy", ".json"):
                self.assertNotRegex(ruta.read_text(encoding="utf-8"), "diagrama|maquina_estados")


if __name__ == "__main__":
    unittest.main()
