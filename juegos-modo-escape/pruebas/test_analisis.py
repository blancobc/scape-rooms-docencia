"""analizar_resultados.py: los 37 CSV del original, los formatos anteriores y partidas simuladas de la versión 3."""
import csv
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
from rutas import EJEMPLO, PILOTO, PLANTILLA, REPO, SCRIPTS, TRABAJO  # REPO solo se lee: lo que hace falta se copia
SCRIPT = SCRIPTS / "analizar_resultados.py"
sys.path[:0] = [str(SCRIPTS), str(PLANTILLA)]

import analizar_resultados as a
from registro_partida import Registro


class Base(unittest.TestCase):
    def setUp(self):
        TRABAJO.mkdir(exist_ok=True)
        self.carpeta = Path(tempfile.mkdtemp(dir=TRABAJO))
        self.addCleanup(shutil.rmtree, self.carpeta)
        self.csv = self.carpeta / "csv"
        self.csv.mkdir()

    def copiar(self, origen):
        rutas = sorted((REPO / origen).glob("*.csv"))
        for ruta in rutas:
            shutil.copyfile(ruta, self.csv / ruta.name)
        return len(rutas)

    def analizar(self, *extra):
        self.salida = self.carpeta / "informe"
        r = subprocess.run([sys.executable, str(SCRIPT), str(self.csv), "--salida", str(self.salida), *extra], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def leer(self, nombre, clave):
        with open(self.salida / nombre, encoding="utf-8-sig", newline="") as f:
            return {fila[clave]: fila for fila in csv.DictReader(f, delimiter=";")}

    def informe(self):
        return (self.salida / "informe.md").read_text(encoding="utf-8")


class Original(Base):
    """Las cifras de operacion-vaso-doble/resultados/analisis.md."""

    def test_37_partidas(self):
        self.assertEqual(self.copiar("operacion-vaso-doble/resultados/csv"), 37)
        self.assertIn("vaso_doble (versión 1): 37 completadas y 0 sin completar", self.analizar())
        self.assertEqual({r: (f["a_la_primera"], f["partidas"]) for r, f in self.leer("retos.csv", "reto").items()},
                         {"1": ("25", "37"), "2": ("34", "37"), "3": ("34", "37"), "4": ("35", "37"), "5": ("36", "37")})
        encuesta = self.leer("encuesta.csv", "item")
        self.assertEqual({i: (encuesta[i]["media_antes"], encuesta[i]["media_despues"], encuesta[i]["cambio"]) for i in
                          ("interpretacion", "acciones", "guardas", "after", "at", "when")},
                         dict(interpretacion=("3,59", "4,24", "0,65"), acciones=("3,14", "4,00", "0,86"), guardas=("2,95", "4,03", "1,08"),
                              after=("3,24", "4,19", "0,95"), at=("3,14", "4,08", "0,95"), when=("3,16", "4,11", "0,95")))
        self.assertEqual({i: encuesta[i]["media_despues"] for i in ("comprension", "explicaciones", "historia", "motivacion", "adecuacion", "dificultad")},
                         dict(comprension="4,38", explicaciones="4,22", historia="4,14", motivacion="3,92", adecuacion="4,49", dificultad="2,57"))
        for texto in ("| 7:16 | 17:10 | 20:08 | 67:16 |", "| 5:34 | 13:58 | 17:12 | 63:54 |", "8 de 37 partidas."):
            self.assertIn(texto, self.informe())


class FormatosAnteriores(Base):
    def test_novela(self):
        """La otra «versión 2», con partidas reales de una novela."""
        self.assertEqual(self.copiar("datalupa-1.0-pc/Resultados/csv"), 4)
        self.assertIn("datalupa (versión 2 de las novelas): 4 completadas", self.analizar())
        self.assertEqual(set(self.leer("conceptos.csv", "concepto")), {"c%02d" % n for n in range(1, 9)})
        # Contado aquí por separado, sin el script.
        primeras = {}
        for ruta in self.csv.glob("*.csv"):
            with open(ruta, encoding="utf-8-sig", newline="") as f:
                for fila in csv.DictReader(f, delimiter=";"):
                    if fila["evento"] == "respuesta" and fila["correcta"] and fila["intento"] == "1":
                        n = primeras.setdefault(fila["decision"], [0, 0])
                        n[0] += fila["correcta"] == "1"
                        n[1] += 1
        self.assertEqual({p: [int(f["a_la_primera"]), int(f["partidas"])] for p, f in self.leer("pasos.csv", "paso").items()}, primeras)

    def test_escape_version_2(self):
        """No hay partidas reales: se simula una con el registro del piloto."""
        copia = self.carpeta / "registro_piloto.py"
        shutil.copyfile(PILOTO / "renpy" / "game" / "registro_partida.py", copia)
        especificacion = importlib.util.spec_from_file_location("registro_piloto", copia)
        piloto = importlib.util.module_from_spec(especificacion)
        especificacion.loader.exec_module(piloto)
        r = piloto.Registro(str(self.csv))
        r.empezar_reto_libre(1)
        r.anotar("pista", reto=1, pista_nivel=1)
        r.respuesta("diagnostico", 2, False, reto=1, paso="diagnostico", tipo_respuesta="construida", respuesta_texto="2", error_tipo="una_pasada")
        r.respuesta("diagnostico", 4, True, reto=1, paso="diagnostico", tipo_respuesta="construida", respuesta_texto="4", error_tipo="")
        r.respuesta("reparacion", "0010", True, reto=1, paso="reparacion", tipo_respuesta="construida", respuesta_texto="x", error_tipo="")
        r.terminar_reto_libre(1)
        r.respuesta("aviso_preventivo", 80, reto=5, paso="ods", tipo_respuesta="eleccion")
        r.terminar("completada")
        self.assertIn("(versión 2 del modo escape): 1 completadas", self.analizar())
        pasos = self.leer("pasos.csv", "paso")
        self.assertEqual({p: (f["a_la_primera"], f["errores"]) for p, f in pasos.items()}, {"1.diagnostico": ("0", "una_pasada (1)"), "1.reparacion": ("1", "")})
        self.assertEqual((self.leer("retos.csv", "reto")["1"]["a_la_primera"], self.leer("retos.csv", "reto")["1"]["pistas"]), ("0", "1"))


class Version3(Base):
    CONCEPTOS = dict(barras="c01", lista="c02", final="c03")

    def partida(self, respuestas, estado="completada", modo="repaso", antes=2, despues=4, ods=("a", "b"), juego="un-juego", pistas=()):
        """`respuestas`: [(reto, resultado o None si se queda a medias, [(paso, correcta, error)])]."""
        r = Registro(str(self.csv), juego, modo, self.CONCEPTOS)
        for c in self.CONCEPTOS.values():
            r.anotar("encuesta", decision="pre." + c, opcion=str(antes))
        r.anotar("inicio_juego")
        for reto, resultado, intentos in respuestas:
            r.empezar_reto(reto)
            for nivel in [n for quien, n in pistas if quien == reto]:
                r.anotar("pista", reto=reto, pista_nivel=nivel)
            for paso, correcta, error in intentos:
                r.respuesta(reto, paso, "x", correcta, error_tipo=error, tipo_respuesta="tabla")
            if resultado:
                r.terminar_reto(reto, resultado == "superado")
        if estado == "completada":
            for opcion in ods:
                r.respuesta("ods", "lista", opcion, None, tipo_respuesta="eleccion", respuesta_texto="Opción " + opcion)
        if estado != "interrumpida":
            r.anotar("final", opcion="a_tiempo" if estado == "completada" else "abandono")
            r.anotar("fin_juego")
            for c in self.CONCEPTOS.values():
                r.anotar("encuesta", decision="post." + c, opcion=str(despues))
            r.anotar("encuesta", decision="post.mejoras", opcion="Más | retos\ny menos prisa")
        r.terminar(estado)
        return r

    BIEN = [("barras", "superado", [(1, True, ""), (2, True, "")]), ("lista", "superado", [(1, True, "")]), ("final", "superado", [(1, True, "")])]
    MAL = [("barras", "no_superado", [(1, False, "al_reves"), (1, False, "otro"), (2, True, "")]),
           ("lista", "superado", [(1, False, "por_fecha"), (1, True, "")]), ("final", "superado", [(1, True, "")])]
    SOLO_PASO_2 = [("barras", "superado", [(1, True, ""), (2, False, "al_reves"), (2, True, "")]), ("lista", "superado", [(1, True, "")]), ("final", "superado", [(1, True, "")])]

    def test_retos_y_pasos_por_separado(self):
        self.partida(self.BIEN)
        self.partida(self.MAL, pistas=[("lista", 2)])
        self.partida(self.SOLO_PASO_2, despues=1)
        self.analizar()
        pasos = self.leer("pasos.csv", "paso")
        self.assertEqual({p: (f["partidas"], f["a_la_primera"], f["acertado_al_final"], f["errores"]) for p, f in pasos.items()}, {
            "barras.1": ("3", "2", "2", "al_reves (1), otro (1)"), "barras.2": ("3", "2", "3", "al_reves (1)"),
            "lista.1": ("3", "2", "3", "por_fecha (1)"), "final.1": ("3", "3", "3", "")})
        retos = self.leer("retos.csv", "reto")
        self.assertEqual({r: (f["a_la_primera"], f["superado"], f["error_mas_frecuente"]) for r, f in retos.items()},
                         {"barras": ("1", "2", "al_reves"), "lista": ("2", "3", "por_fecha"), "final": ("3", "3", "")})
        conceptos = self.leer("conceptos.csv", "concepto")
        self.assertEqual((conceptos["c01"]["a_la_primera"], conceptos["c02"]["pistas"], conceptos["c02"]["partidas_con_pistas"]), ("1", "1", "1"))
        self.assertEqual((conceptos["c01"]["confianza_antes"], conceptos["c01"]["confianza_despues"], conceptos["c01"]["cambio"]), ("2,00", "3,00", "1,00"))
        self.assertNotIn("sin completar", self.informe())

    def test_abandonadas_aparte(self):
        self.partida(self.BIEN)
        # Con «final» abierto antes, se quedó en el último que tocó: «lista».
        self.partida([("barras", "superado", [(1, False, "al_reves"), (1, True, ""), (2, True, "")]), ("final", None, []), ("lista", None, [(1, False, "por_fecha")])], "abandonada", antes=5)
        self.partida([("barras", "superado", [(1, True, ""), (2, True, "")])], "interrumpida", antes=5)
        self.assertIn("1 completadas y 2 sin completar", self.analizar())
        self.assertEqual({f["a_la_primera"] + "/" + f["partidas"] for f in self.leer("pasos.csv", "paso").values()}, {"1/1"})
        self.assertEqual(self.leer("conceptos.csv", "concepto")["c01"]["confianza_antes"], "2,00")
        self.assertEqual(sorted((f["estado"], f["se_quedo_en"]) for f in self.leer("partidas.csv", "partida_id").values()),
                         [("abandonada", "lista"), ("completada", ""), ("interrumpida", "")])
        self.assertIn("Dónde se quedaron: Ninguno a medias (1), lista (1).", self.informe())

    def test_solo_abandonadas(self):
        self.partida([("barras", None, [(1, False, "otro")])], "abandonada")
        self.analizar()
        self.assertIn("| barras | 0 |", self.informe())

    def test_decision_vale_la_ultima(self):
        self.partida(self.BIEN, ods=("a", "b", "c"))
        self.partida(self.BIEN, ods=("c",))
        self.analizar()
        self.assertIn("| ods.lista | Opción c | 2 |", self.informe())
        self.assertNotIn("Opción a", self.informe())

    def test_comentarios(self):
        self.partida(self.BIEN)
        self.analizar()
        self.assertIn("> Más | retos\n> y menos prisa", self.informe())

    def test_partida_repetida(self):
        r = self.partida(self.BIEN)
        lineas = Path(r.ruta).read_text(encoding="utf-8-sig").splitlines(True)
        (self.csv / "copia.csv").write_text("".join(lineas[:12]), encoding="utf-8-sig")
        self.assertIn("son la misma partida", self.analizar())
        self.assertEqual(len(self.leer("partidas.csv", "partida_id")), 1)
        self.assertEqual(self.leer("pasos.csv", "paso")["final.1"]["partidas"], "1")

    def test_no_mezcla_juegos_ni_usos(self):
        self.partida(self.BIEN)
        self.partida(self.MAL, modo="adquisicion")
        self.partida(self.MAL, juego="otro")
        self.copiar("datalupa-1.0-pc/Resultados/csv")
        self.analizar()
        self.assertEqual({c.name for c in self.salida.iterdir()}, {"un-juego-v3-repaso", "un-juego-v3-adquisicion", "otro-v3-repaso", "datalupa-v2-novela-repaso"})

    def test_archivos_que_no_son_partidas(self):
        r = self.partida(self.BIEN)
        (self.csv / "notas.csv").write_text("nombre;nota\nx;5\n", encoding="utf-8")
        (self.csv / "vacio.csv").write_text("", encoding="utf-8")
        # Vuelto a guardar con una hoja de cálculo: sin UTF-8 y con coma decimal.
        crudo = Path(r.ruta).read_text(encoding="utf-8-sig")
        Path(r.ruta).write_bytes(crudo.encode("cp1252"))
        salida = self.analizar()
        self.assertEqual(salida.count("AVISO: se ignora"), 2)
        self.assertIn("Opción b", self.informe())

    def test_nombres_del_juego(self):
        self.partida(self.BIEN)
        self.assertIn("no se usan sus nombres", self.analizar("--juego", str(EJEMPLO)))
        yaml = self.carpeta / "juego.yaml"
        yaml.write_text("juego: {id: un-juego}\nconceptos:\n  c02: {nombre: Listas, tarea: Ordenar.}\n  c01: {nombre: Barras}\nretos:\n  lista: {titulo: En orden}\n", encoding="utf-8")
        self.analizar("--juego", str(self.carpeta))
        self.assertIn("c02 · Listas", self.informe())
        self.assertIn("lista · En orden", self.informe())
        self.assertEqual(list(self.leer("conceptos.csv", "concepto"))[:2], ["c02", "c01"])

    def test_textos_de_la_experiencia(self):
        """El informe lleva lo que leyó el alumnado, no solo el código."""
        r = self.partida(self.BIEN)
        for item in ("comprension", "motivacion", "historia", "escape_interes", "escape_presion", "dificultad"):
            r.anotar("encuesta", decision="post." + item, opcion="4")
        # Sin el juego no se sabe el tema.
        self.analizar()
        self.assertIn("| comprension · El juego me ha ayudado a comprender mejor los contenidos de la actividad. | 4,00 | 1 |", self.informe())
        self.assertIn("| dificultad · ¿Cómo valorarías la dificultad del juego? | 4,00 | 1 |", self.informe())
        (self.carpeta / "juego.yaml").write_text("juego: {id: un-juego, tema: las listas}\nencuestas:\n  experiencia: {motivacion: Un texto propio.}\n", encoding="utf-8")
        self.analizar("--juego", str(self.carpeta))
        for texto in ("| comprension · El juego me ha ayudado a comprender mejor las listas. |", "| motivacion · Un texto propio. |",
                      "| historia · La historia ha mantenido mi interés durante la actividad. |", "| escape_presion · La cuenta atrás me ha hecho sentir una presión excesiva. |"):
            self.assertIn(texto, self.informe())
        self.assertEqual(self.leer("encuesta.csv", "item")["comprension"]["texto"], "El juego me ha ayudado a comprender mejor las listas.")
        self.assertNotRegex(self.informe(), r"\| \w+ \| 4,00 \| 1 \|")

    def test_formatos_por_columnas(self):
        base = sorted(a.BASICAS)
        for extra, formato in (([], "v1"), (["texto_opcion"], "v2-novela"), (["reloj_restante_s"], "v2-escape"), (["juego", "concepto", "reloj_restante_s"], "v3")):
            self.assertEqual(a.detectar(base + extra), formato)
        self.assertIsNone(a.detectar(["evento"]))


if __name__ == "__main__":
    unittest.main()
