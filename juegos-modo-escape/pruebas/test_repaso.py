"""Reglas del uso «repaso» y resumen final, sin Ren'Py."""
import os
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
from rutas import BIBLIOTECA, DE_PRUEBA, EJEMPLO, SCRIPTS, SIGNATURA_PERDIDA, QUE_NO_FALTE_NADIE, VASO_DOBLE
sys.path.insert(0, str(SCRIPTS))

from comprobar_juego import comprobar
import correccion
from estado_partida import Partida
from resumen_partida import resumen


def datos(juego, uso="repaso"):
    lector = comprobar(juego, BIBLIOTECA)
    assert not lector.errores, lector.errores
    return dict(lector.datos, uso=uso)


class Reglas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.muestra = datos(EJEMPLO)

    def test_intentos(self):
        p = Partida(self.muestra)
        self.assertEqual(p.intentos_restantes("frases-sin-cita", 0), 2)
        p.anotar_fallo("frases-sin-cita", 0, {}, "a", "otro")
        self.assertTrue(p.repetida("frases-sin-cita", 0, "a"))
        self.assertFalse(p.repetida("frases-sin-cita", 0, "b") or p.repetida("frases-sin-cita", 1, "a") or p.agotado("frases-sin-cita", 0))
        p.anotar_fallo("frases-sin-cita", 0, {}, "b", "otro")
        self.assertTrue(p.agotado("frases-sin-cita", 0))
        self.assertEqual(p.intentos_restantes("frases-sin-cita", 1), 2)

    def test_sin_limite_en_adquisicion(self):
        p = Partida(dict(self.muestra, uso="adquisicion"))
        for _ in range(5):
            p.anotar_fallo("frases-sin-cita", 0, {}, "a", "otro")
        self.assertIsNone(p.intentos_restantes("frases-sin-cita", 0))
        self.assertFalse(p.agotado("frases-sin-cita", 0) or p.repetida("frases-sin-cita", 0, "a"))
        self.assertEqual([p.pedir_pista("frases-sin-cita") for _ in range(4)], [1, 2, 3, 0])

    def test_no_superado_cuenta_como_terminado(self):
        p = Partida(self.muestra)
        p.dejar_paso("frases-sin-cita")
        self.assertNotIn("frases-sin-cita", p.retos)
        self.assertTrue(p.superar_paso("frases-sin-cita"))
        self.assertIn("frases-sin-cita", p.retos)
        self.assertFalse(p.superado("frases-sin-cita"))
        self.assertEqual(p.digitos[0]["digitos"], "2")
        for reto in self.muestra["retos"]:
            while reto not in p.retos:
                p.dejar_paso(reto)
        self.assertTrue(p.terminada())
        self.assertEqual(p.probar("cajon", "221"), "abierta")

    def test_una_pista(self):
        p = Partida(self.muestra)
        self.assertEqual([p.pedir_pista("frases-sin-cita") for _ in range(2)], [2, 0])
        self.assertEqual(p.pistas_vistas("frases-sin-cita"), [2])

    def test_resumen_de_adquisicion_sin_soluciones(self):
        p = Partida(dict(self.muestra, uso="adquisicion"))
        p.anotar_fallo("frases-sin-cita", 1, dict(c1="1"), "c1=1", "solo_literal")
        p.superar_paso("frases-sin-cita")
        p.superar_paso("frases-sin-cita")
        primero, segundo = resumen(p)[:2]
        self.assertEqual((primero["detalle"], segundo["detalle"]), ("Superado · 1 fallo", "Sin terminar"))
        self.assertEqual((primero["retos"][0]["pasos"], primero["retos"][0]["solucion"]), ([], ""))

    def test_resumen_de_repaso(self):
        p = Partida(self.muestra)
        for valor, error in (("1", "solo_literal"), ("7", "otro")):
            p.anotar_fallo("frases-sin-cita", 1, dict(c1=valor), "c1=" + valor, error)
        p.superar_paso("frases-sin-cita")
        p.dejar_paso("frases-sin-cita")
        reto = resumen(p)[0]["retos"][0]
        self.assertEqual((reto["estado"], reto["solucion"]), ("no_superado", self.muestra["retos"]["frases-sin-cita"]["solucion"]))
        paso, = reto["pasos"]
        self.assertEqual((paso["numero"], paso["agotado"]), (2, True))
        self.assertEqual([(e["titulo"], e["respuestas"][0]["texto"], e["explicacion"]) for e in paso["errores"]], [
            ("Respuesta 1", "Frases: 1", "Además de la frase copiada, hay otra que cuenta una idea ajena."),
            ("Respuesta 2", "Frases: 7", correccion.EXPLICACION_RESUMEN)])


class MarcasEnElResumen(unittest.TestCase):
    def test_solo_en_la_ultima(self):
        juego = datos(EJEMPLO)
        p = Partida(juego)
        mala = dict(f1="No", f2="No", f3="No", f4="No", f5="No")
        for respuesta in (mala, dict(mala, f1="Sí")):
            r = correccion.corregir(juego["retos"]["frases-sin-cita"]["pasos"][0], respuesta)
            p.anotar_fallo("frases-sin-cita", 0, respuesta, r["opcion"], r["error"])
        p.dejar_paso("frases-sin-cita")
        errores = resumen(p)[0]["retos"][0]["pasos"][0]["errores"]
        dadas = [d for e in errores for d in e["respuestas"]]
        self.assertEqual([(d["mal"], d["texto"].count(correccion.ABRE_MAL)) for d in dadas], [([], 0), (["f2"], 1)])
        self.assertIn("La idea sigue siendo ajena", errores[-1]["explicacion"])


class RespuestaCorrecta(unittest.TestCase):
    """El texto que se enseña al agotar los intentos: legible y, de verdad, correcto."""

    def pasos(self, juego):
        return {"%s.%d" % (r, n): p for r, d in datos(juego)["retos"].items() for n, p in enumerate(d["pasos"], 1)}

    def test_muestra(self):
        textos = {i: p["texto_correcto"] for i, p in self.pasos(EJEMPLO).items()}
        # Lo escrito conserva las mayúsculas y las tildes.
        self.assertEqual(textos["datos-del-libro.1"], "Apellido: Vega\nAño: 2021")
        self.assertEqual(textos["revision-final.2"], "Apellido: Ibáñez")
        self.assertEqual(textos["frases-sin-cita.2"], "Frases: 2")
        self.assertEqual(textos["revision-final.1"], "Una siesta corta mejora la atención (Ríos, 2020).")
        self.assertTrue(textos["frases-con-cita.1"].startswith("Vega (2021, p. 47) lo resume así: «El sueño"))
        self.assertTrue(textos["lista-ordenada.1"].startswith("1. Ibáñez, C. (2022)"))

    def test_todos_los_pasos_tienen_texto(self):
        for juego in (EJEMPLO, VASO_DOBLE, SIGNATURA_PERDIDA, QUE_NO_FALTE_NADIE, *(DE_PRUEBA / n for n in ("una-sala", "dos-salas", "cinco-tipos", "ida-y-vuelta"))):
            for i, paso in self.pasos(juego).items():
                with self.subTest(juego=juego.name, paso=i):
                    self.assertTrue(paso["texto_correcto"].strip())
                    self.assertNotIn("None", paso["texto_correcto"])

    def test_diagrama(self):
        paso = self.pasos(VASO_DOBLE)["r4.2"]
        self.assertEqual(paso["texto_correcto"], "Programado → En diagnóstico: at(mañana 08:00) / iniciarDiagnostico()")
        self.assertIn("✗ Guardar la programación a las 07:35", correccion.explicacion_resumen(paso, {"t2.evento": 1}, "after_como_hora"))


if __name__ == "__main__":
    unittest.main()
