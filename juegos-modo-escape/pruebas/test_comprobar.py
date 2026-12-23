"""Juegos rotos que comprobar_juego.py tiene que rechazar, y crear_juego.py."""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
from rutas import BIBLIOTECA, DE_PRUEBA, EJEMPLO as MUESTRA, SCRIPTS, SKILL, TRABAJO
sys.path.insert(0, str(SCRIPTS))

import yaml
from comprobar_juego import comprobar
from crear_juego import crear
from estado_partida import Partida
from leer_juego import ErrorDeLectura, leer_yaml, tamano_imagen

MEDIDAS = DE_PRUEBA / "medidas"
UNA_SALA = DE_PRUEBA / "una-sala"
CINCO_TIPOS = DE_PRUEBA / "cinco-tipos"
DOS_SALAS = DE_PRUEBA / "dos-salas"
IDA_Y_VUELTA = DE_PRUEBA / "ida-y-vuelta"


class Base(unittest.TestCase):
    def setUp(self):
        TRABAJO.mkdir(exist_ok=True)
        self.carpeta = Path(tempfile.mkdtemp(dir=TRABAJO))
        self.addCleanup(shutil.rmtree, self.carpeta)

    def revisar(self, cambio=None, origen=UNA_SALA, guion=None):
        juego = copy.deepcopy(leer_yaml(origen / "juego.yaml"))
        if cambio:
            cambio(juego)
        (self.carpeta / "juego.yaml").write_text(yaml.safe_dump(juego, allow_unicode=True, sort_keys=False), encoding="utf-8")
        (self.carpeta / "guion.rpy").write_text(guion or (origen / "guion.rpy").read_text(encoding="utf-8"), encoding="utf-8")
        if (origen / "material").is_dir():
            shutil.copytree(origen / "material", self.carpeta / "material", dirs_exist_ok=True)
        return comprobar(self.carpeta, BIBLIOTECA)

    def rechaza(self, codigo, cambio, **opciones):
        lector = self.revisar(cambio, **opciones)
        self.assertIn(codigo, [e[0] for e in lector.errores], lector.errores)
        return lector


class JuegosValidos(Base):
    def test_muestra(self):
        self.assertEqual(self.revisar().errores, [])

    def test_muestra_usa_los_cinco_tipos(self):
        lector = self.revisar(origen=MUESTRA)
        self.assertEqual(lector.errores, [])
        self.assertEqual({p["tipo"] for r in lector.datos["retos"].values() for p in r["pasos"]},
                         {"escribir", "tabla", "completar", "ordenar", "senalar"})
        self.assertEqual({c["tipo"] for c in lector.datos["cerraduras"].values()}, {"codigo", "llave", "colocar"})

    def test_cinco_tipos(self):
        lector = self.revisar(origen=CINCO_TIPOS)
        self.assertEqual(lector.errores, [])
        self.assertEqual([a[1] for a in lector.avisos if a[0] == "sin_soporte"], ["retos.ancho.pasos[1]"])

    def test_dos_salas(self):
        lector = self.revisar(origen=DOS_SALAS)
        self.assertEqual(lector.errores, [])
        self.assertEqual(lector.datos["cerraduras"]["puerta-archivo"]["exige"], ["barras"])
        self.assertEqual(lector.datos["cerraduras"]["hueco"]["exige"], [])

    def test_no_sigue_siendo_texto(self):
        self.assertEqual(self.revisar().datos["retos"]["frases-sin-cita"]["pasos"][0]["opciones"], ["Sí", "No"])


class RetoFinalEnLaPrimeraSala(Base):
    """Biblioteca -> archivo -> caja de la biblioteca."""

    def test_solo_exige_lo_que_se_puede_hacer_antes(self):
        lector = self.revisar(origen=IDA_Y_VUELTA)
        self.assertEqual(lector.errores, [])
        self.assertEqual(lector.datos["cerraduras"]["cajon"]["exige"], ["uno", "dos"])

    def test_adivinar_el_codigo_no_sirve(self):
        p = Partida(self.revisar(origen=IDA_Y_VUELTA).datos)
        p.superar_paso("uno")
        self.assertEqual(p.probar("cajon", "12"), "pendiente")
        p.superar_paso("dos")
        self.assertEqual(p.probar("cajon", "12"), "abierta")

    def test_codigo_con_un_reto_que_esta_detras(self):
        def cambio(j):
            j["retos"]["tres"]["recompensa"]["digito"] = 3
            j["cerraduras"]["cajon"]["codigo_de"] = ["uno", "dos", "tres"]
        lector = self.rechaza("reto_encerrado", cambio, origen=IDA_Y_VUELTA)
        self.assertIn("tres", [e[2] for e in lector.errores if e[0] == "reto_encerrado"][0])

    def test_codigo_con_el_reto_final(self):
        def cambio(j):
            j["retos"]["final"]["recompensa"] = dict(digito=4)
            j["cerraduras"]["cajon"]["codigo_de"] = ["uno", "final"]
        self.rechaza("reto_encerrado", cambio, origen=IDA_Y_VUELTA)

    def test_exige_escrito_a_mano_se_respeta(self):
        self.rechaza("reto_encerrado", lambda j: j["cerraduras"]["cajon"].update(exige=["final"]), origen=IDA_Y_VUELTA)

    def test_dos_puertas_no_se_bloquean_entre_si(self):
        """Dos salidas de la misma sala, cada una con la llave de un reto de la primera."""
        def cambio(j):
            j["salas"]["cuarto"] = dict(nombre="Cuarto", imagen="cuarto-tecnico", salida=dict(a="biblioteca", etiqueta="Volver"),
                                        zonas=dict(estante=dict(da="llave")))
            j["objetos"]["llave"] = dict(nombre="Llave", descripcion="x")
            j["cerraduras"]["otra"] = dict(tipo="codigo", nombre="Otra", codigo_de=["uno"], lleva_a="cuarto")
            j["cerraduras"]["armario"] = dict(tipo="llave", nombre="Armario", objeto="llave")
            j["retos"]["quinto"] = dict(j["retos"]["final"], titulo="Quinto")
            j["salas"]["biblioteca"]["zonas"]["mesa"] = dict(cerradura="otra")
            j["salas"]["estanteria"]["zonas"]["libros"] = dict(
                cerradura="armario", variantes=[dict(si=dict(cerraduras=["armario"]), cerradura=None, reto="quinto")])
        lector = self.revisar(cambio, origen=IDA_Y_VUELTA)
        self.assertEqual(lector.errores, [])
        self.assertEqual({i: c["exige"] for i, c in lector.datos["cerraduras"].items() if c.get("lleva_a")},
                         {"cajon": ["uno", "dos"], "otra": ["uno", "dos"]})


class AvisosDeMaterial(Base):
    def test_codigo_ancho(self):
        avisos = [a[1] for a in self.revisar(origen=IDA_Y_VUELTA).avisos if a[0] == "codigo_ancho"]
        self.assertEqual(avisos, ["retos.tres.material"])

    def test_miles_en_el_yaml(self):
        """`correctas: [1.500]` no puede pasar por 1,5 sin avisar."""
        (self.carpeta / "guion.rpy").write_text((IDA_Y_VUELTA / "guion.rpy").read_text(encoding="utf-8"), encoding="utf-8")
        texto = (IDA_Y_VUELTA / "juego.yaml").read_text(encoding="utf-8")
        (self.carpeta / "juego.yaml").write_text(texto.replace("correctas: [1500]", "correctas: [1.500]"), encoding="utf-8")
        self.assertIn("respuesta", [e[0] for e in comprobar(self.carpeta, BIBLIOTECA).errores])


class CuatroDelEncargo(Base):
    def test_objeto_encerrado(self):
        def cambio(j):
            j["cerraduras"]["cajon"]["da"] = []
            j["cerraduras"]["caja"]["da"] = ["llave-pequena"]
        lector = self.rechaza("objeto_encerrado", cambio)
        self.assertIn("cerraduras.caja", [e[1] for e in lector.errores if e[0] == "objeto_encerrado"])

    def test_concepto_sin_reto(self):
        self.rechaza("concepto_sin_reto", lambda j: j["conceptos"].update(c04=dict(nombre="x", tarea="y")))

    def test_zona_que_no_existe(self):
        self.rechaza("zona_inexistente", lambda j: j["salas"]["biblioteca"]["zonas"].update(ventana=dict(texto="x")))

    def test_error_sin_explicacion(self):
        self.rechaza("error_sin_explicacion", lambda j: j["retos"]["frases-sin-cita"]["pasos"][1]["explicaciones"].pop("solo_literal"))


class OtrosRotos(Base):
    def test_encierro_cruzado(self):
        """Dos cajas, cada una con la llave de la otra."""
        def cambio(j):
            j["objetos"]["llave"] = dict(nombre="Llave", descripcion="x")
            j["cerraduras"]["cajon"] = dict(tipo="llave", nombre="Cajón", objeto="llave", da=["llave-pequena"])
            j["cerraduras"]["caja"]["da"] = ["llave"]
        lector = self.rechaza("objeto_encerrado", cambio)
        self.assertEqual({e[1] for e in lector.errores if e[0] == "objeto_encerrado"}, {"cerraduras.cajon", "cerraduras.caja"})

    def test_reto_encerrado(self):
        self.rechaza("reto_encerrado", lambda j: j["cerraduras"]["caja"].update(exige=["lista-final"]))

    def test_objeto_que_nadie_da(self):
        self.rechaza("objeto_inalcanzable", lambda j: j["cerraduras"]["cajon"].update(da=[]))

    def test_reto_inalcanzable(self):
        self.rechaza("reto_inalcanzable", lambda j: j["salas"]["biblioteca"]["zonas"]["carrito"].pop("da"))

    def test_concepto_sin_tarea(self):
        self.rechaza("concepto_sin_tarea", lambda j: j["conceptos"]["c01"].pop("tarea"))

    def test_sin_solucion(self):
        self.rechaza("sin_solucion_correcta", lambda j: j["retos"]["lista-final"]["pasos"][0].pop("correctas"))

    def test_faltan_pistas(self):
        self.rechaza("pistas", lambda j: j["retos"]["lista-final"]["pistas"].pop())

    def test_error_que_es_correcto(self):
        self.rechaza("respuesta", lambda j: j["retos"]["frases-sin-cita"]["pasos"][1]["errores"].update({2: "solo_literal"}))

    def test_objeto_y_sala_inexistentes(self):
        self.rechaza("objeto_inexistente", lambda j: j["salas"]["biblioteca"]["zonas"]["mesa"].update(da="nada"))
        self.rechaza("sala_inexistente", lambda j: j["retos"]["lista-final"].update(sala="nada"))
        self.rechaza("imagen_inexistente", lambda j: j["salas"]["biblioteca"].update(imagen="nada"))

    def test_variante_que_quita_una_accion(self):
        self.rechaza("accion_perdida", lambda j: j["salas"]["estanteria"]["zonas"]["caja"]["variantes"][0].update(si=dict(objetos=["libro"])))

    def test_otra_sala_sin_cerradura(self):
        self.rechaza("sala_sin_cerradura", lambda j: j["salas"]["cuarto-tecnico"]["zonas"]["valvula"].update(va_a="archivo"), origen=DOS_SALAS)

    def test_sala_sin_vuelta(self):
        self.rechaza("sin_vuelta", lambda j: j["salas"]["archivo"]["zonas"].pop("puerta"), origen=DOS_SALAS)

    def test_objeto_gastado(self):
        self.rechaza("objeto_gastado", lambda j: j["cerraduras"]["puerta-archivo"].update(objeto="fusible"), origen=DOS_SALAS)

    def test_clave_mal_escrita(self):
        self.rechaza("clave_desconocida", lambda j: j["retos"]["lista-final"].update(pista="x"))

    def test_uso(self):
        self.rechaza("uso", lambda j: j["juego"].update(uso="diagnostico"))
        self.assertEqual(self.revisar(lambda j: j["juego"].update(uso="repaso")).errores, [])

    def test_en_repaso_no_se_pregunta_por_las_explicaciones(self):
        def items(uso):
            return [i["id"] for i in self.revisar(lambda j: j["juego"].update(uso=uso)).datos["encuestas"]["experiencia"]]
        self.assertEqual(items("adquisicion"), ["comprension", "explicaciones", "historia", "motivacion", "adecuacion"])
        self.assertEqual(items("repaso"), ["comprension", "historia", "motivacion", "adecuacion"])

    def test_repaso_necesita_la_solucion(self):
        def sin_solucion(uso):
            def cambio(j):
                j["juego"]["uso"] = uso
                del next(iter(j["retos"].values()))["solucion"]
            return cambio
        self.rechaza("sin_solucion", sin_solucion("repaso"))
        self.assertEqual(self.revisar(sin_solucion("adquisicion")).errores, [])

    def test_guion(self):
        self.rechaza("guion_inexistente", None, guion="label presentacion:\n    return\n")
        self.rechaza("identificador", None, guion=(UNA_SALA / "guion.rpy").read_text(encoding="utf-8") + "\nlabel cierre:\n    return\n")

    def test_clave_repetida_en_el_yaml(self):
        (self.carpeta / "juego.yaml").write_text("juego: {id: a}\njuego: {id: b}\n", encoding="utf-8")
        with self.assertRaises(ErrorDeLectura):
            comprobar(self.carpeta, BIBLIOTECA)

    def test_secciones_mal_formadas_no_rompen_el_comprobador(self):
        for seccion in ("conceptos", "salas", "objetos", "cerraduras", "retos", "personajes", "encuestas", "ajustes"):
            for valor in (None, "texto", ["a"], {"x": None}, {"x": "texto"}):
                with self.subTest(seccion=seccion, valor=valor):
                    lector = self.revisar(lambda j: j.update({seccion: valor}))
                    if seccion in ("conceptos", "salas", "retos"):
                        self.assertTrue(lector.errores)


class TiposNuevosRotos(Base):
    def paso(self, reto, n, **cambios):
        def cambio(j):
            for clave, valor in cambios.items():
                j["retos"][reto]["pasos"][n - 1][clave] = valor
        return cambio

    def rechaza_paso(self, codigo, reto, n, **cambios):
        return self.rechaza(codigo, self.paso(reto, n, **cambios), origen=CINCO_TIPOS)

    def test_completar(self):
        self.rechaza_paso("hueco_inexistente", "recuento", 2, plantilla="for ({otro})")
        self.rechaza_paso("respuesta", "recuento", 2, correctas=[dict(op="==")])
        self.rechaza_paso("piezas", "recuento", 2, piezas=dict(op=["<", "<"]))
        self.rechaza_paso("plantilla_ancha", "recuento", 2, plantilla="x" * 80 + "{op}")
        self.rechaza_paso("formato", "recuento", 2, piezas=dict(op=["<", {"una frase": "sin comillas"}]))
        self.rechaza_paso("respuesta", "esquema", 2, correctas=[dict(a="Mezcla", b="Mezcla", c="Filtrado")])
        self.rechaza_paso("zona_fuera", "esquema", 2, huecos=dict(a=[150, 250], b=[400, 250], c=[950, 250]))
        self.rechaza_paso("zona_solapada", "esquema", 2, huecos=dict(a=[150, 250], b=[160, 250], c=[650, 250]))

    def test_llaves_que_no_son_un_hueco(self):
        lector = self.revisar(self.paso("recuento", 2, plantilla="int v[] = {a}; { return {op}; }"), origen=CINCO_TIPOS)
        self.assertEqual(lector.errores, [])
        self.assertIn("hueco_sin_piezas", [a[0] for a in lector.avisos])
        self.assertEqual(lector.datos["retos"]["recuento"]["pasos"][1]["plantilla"],
                         [[[["texto", "int v[] = {a}; { return "], ["hueco", "op"], ["texto", "; }"]]]])

    def test_ordenar(self):
        self.rechaza_paso("orden_resuelto", "funcion", 2, correctas=[["resta", "nulo", "uno", "quedan"]])
        self.rechaza_paso("respuesta", "funcion", 2, correctas=[["nulo", "quedan"]])
        self.rechaza_paso("respuesta", "funcion", 2, errores={"nada<uno": "resta_antes"})
        self.rechaza_paso("respuesta", "funcion", 2, errores={"uno=9": "resta_antes"})
        # Coincide con el orden correcto
        self.rechaza_paso("respuesta", "funcion", 2, errores={"nulo<uno": "resta_antes"})

    def test_ordenar_error_inalcanzable(self):
        lector = self.revisar(self.paso("funcion", 2, errores={"uno!=4": "retorno_antes", "uno=1": "resta_antes"}), origen=CINCO_TIPOS)
        self.assertIn("error_inalcanzable", [a[0] for a in lector.avisos])

    def test_senalar(self):
        self.rechaza_paso("respuesta", "recuento", 1, correctas=[9])
        self.rechaza_paso("respuesta", "recuento", 1, pulsables=[1, 2, 4])
        self.rechaza_paso("respuesta", "ancho", 2, correctas=["f0c1"])
        zona = dict(etiqueta="x", area=[310, 120, 180, 260])
        self.rechaza_paso("zona_pequena", "esquema", 1, zonas=dict(primera=dict(etiqueta="y", area=[0, 0, 40, 40]), segunda=zona))
        self.rechaza_paso("zona_solapada", "esquema", 1, zonas=dict(primera=dict(etiqueta="y", area=[300, 120, 180, 260]), segunda=zona))
        self.rechaza_paso("zona_fuera", "esquema", 1, zonas=dict(primera=dict(etiqueta="y", area=[700, 0, 180, 260]), segunda=zona))

    def test_senalar_codigo_que_no_cabe(self):
        def cambio(j):
            j["retos"]["ancho"]["material"]["texto"] = "x" * 51 + "\n" + "a\n" * 20
        avisos = {a[0] for a in self.revisar(cambio, origen=CINCO_TIPOS).avisos}
        self.assertLessEqual({"codigo_ancho", "codigo_alto"}, avisos)

    def test_tamano_de_imagen(self):
        from PIL import Image
        for formato, opciones in (("PNG", {}), ("JPEG", {}), ("JPEG", dict(progressive=True)), ("WEBP", {}), ("WEBP", dict(lossless=True))):
            for modo in ("RGB", "RGBA"):
                if formato == "JPEG" and modo == "RGBA":
                    continue
                ruta = self.carpeta / "imagen"
                Image.new(modo, (321, 123)).save(ruta, formato, **opciones)
                self.assertEqual(tuple(tamano_imagen(ruta)), (321, 123), (formato, modo, opciones))
        ruta.write_bytes(b"nada")
        self.assertIsNone(tamano_imagen(ruta))


class Decision(Base):
    INICIO = "label presentacion:\n    return\nlabel final_a_tiempo:\n    return\nlabel final_prorroga:\n    return\nlabel final_abandono:\n    return\n"

    def con_guion(self, llamada):
        return self.revisar(guion=self.INICIO + "label decision_final:\n    %s\n    return\n" % llamada)

    def test_ods(self):
        bien = 'call decidir("a", "¿Qué (no) hacéis?", "Texto con ) y \\" dentro", [("x", "Una", "b)")], %s)'
        for ods in ("ods=1", "ods=17", "12", "ods=12, datos=None", 'ods=4, datos=[["", "A"], ["Coste", "1"]]', "ods=4, datos=TABLA"):
            with self.subTest(ods=ods):
                lector = self.con_guion(bien % ods)
                self.assertEqual(lector.errores, [])
                self.assertNotIn("sin_decision", [a[0] for a in lector.avisos])
        for ods in ("ods=0", "ods=18", 'ods="12"', "ods=True", "datos=None", "ods=-3"):
            with self.subTest(ods=ods):
                self.assertIn("ods", [e[0] for e in self.con_guion(bien % ods).errores])
        self.assertIn("ods", [e[0] for e in self.con_guion('call decidir("a", "b", "c", [])').errores])
        self.assertIn("ods", [e[0] for e in self.con_guion('call expression "decidir" pass ("a", "b", "c", [])').errores])

    def test_tabla(self):
        for datos in ('[["", "A"]]', '[["", "A"], ["Coste"]]', '"texto"', '[[""], ["a"]]'):
            with self.subTest(datos=datos):
                self.assertIn("formato", [e[0] for e in self.con_guion('call decidir("a", "b", "c", [], ods=3, datos=%s)' % datos).errores])

    def test_destino(self):
        """La flecha: `va_a` siempre y una cerradura solo cuando está abierta."""
        p = Partida(self.revisar(origen=MUESTRA).datos)
        destino = lambda zona: p.destino(p.zona("biblioteca", zona))
        self.assertEqual([destino(z) for z in ("estanteria", "fichero", "mesa")], ["estanteria", None, None])
        p.cerraduras.add("cajon")
        self.assertEqual(destino("fichero"), "ordenadores")
        # Una cerradura que no lleva a otra sala no tiene flecha.
        p.cerraduras.add("taquilla")
        self.assertIsNone(p.destino(p.zona("ordenadores", "taquilla")))

    def test_marca_suelta(self):
        def avisos(texto, donde="pregunta"):
            return [a for a in self.revisar(lambda j: j["retos"]["frases-sin-cita"]["pasos"][0].update({donde: texto})).avisos if a[0] == "marca_suelta"]
        self.assertEqual(avisos("Usa `esto` y `esto otro`."), [])
        self.assertEqual(avisos("Usa `esto."), [("marca_suelta", "retos.frases-sin-cita.pasos.pregunta", avisos("Usa `esto.")[0][2])])

    def test_sin_decision(self):
        lector = self.revisar(guion=self.INICIO + "# call decidir(sin hacer)\n")
        self.assertIn("sin_decision", [a[0] for a in lector.avisos])
        self.assertEqual(lector.errores, [])


class RetosPorSala(Base):
    def avisos(self, cambio, origen):
        return [a for a in self.revisar(cambio, origen=origen).avisos if a[0] == "diseno" and "retos" in a[2] and a[1].startswith("salas")]

    def test_tres_con_el_final(self):
        self.assertEqual(self.avisos(None, MUESTRA), [])

    def test_mas_de_tres(self):
        self.assertEqual([a[1] for a in self.avisos(None, CINCO_TIPOS)], ["salas.biblioteca"])

    def test_dos_salas_con_tres(self):
        def cambio(j):
            j["retos"]["sexto"] = dict(j["retos"]["datos-del-libro"], titulo="Sexto")
        self.assertEqual([a[1] for a in self.avisos(cambio, MUESTRA)], ["salas"])


class PasosAltos(Base):
    """Las cuentas se comparan con lo dibujado en medidas.rpy."""

    def altos(self, origen, cambio=None):
        return {(a[0], a[1]) for a in self.revisar(cambio, origen=origen).avisos if a[0] in ("paso_alto", "orden_alto")}

    def test_solo_avisa_si_no_cabe(self):
        self.assertEqual(self.altos(CINCO_TIPOS), {("orden_alto", "retos.siete.pasos[1]"), ("paso_alto", "retos.esquema.pasos[2]")})
        self.assertEqual(self.altos(UNA_SALA), set())
        self.assertEqual(self.altos(MEDIDAS), {("paso_alto", "retos.opciones.pasos[1]"), ("paso_alto", "retos.textos.pasos[1]"),
                                               ("orden_alto", "retos.ordenes.pasos[1]")})

    def test_cuenta_el_aviso_de_error(self):
        """Los cinco elementos caben hasta que aparece un aviso de dos líneas."""
        def corto(j):
            j["retos"]["ordenes"]["pasos"][0]["explicaciones"] = {"al_principio": "No.", "otro": "No."}
        self.assertNotIn(("orden_alto", "retos.ordenes.pasos[1]"), self.altos(MEDIDAS, corto))

    def test_en_repaso_el_aviso_es_corto(self):
        """La explicación se lee al final, así que no cuenta."""
        def repaso(j):
            j["juego"]["uso"] = "repaso"
        self.assertNotIn(("orden_alto", "retos.ordenes.pasos[1]"), self.altos(MEDIDAS, repaso))

    def test_tabla_solo_se_junta_si_hace_falta(self):
        import medidas_material as m
        pasos = self.revisar(origen=MEDIDAS).datos["retos"]["tablas"]["pasos"]
        self.assertEqual([m.medidas_tabla(p, False) for p in pasos], [m.JUNTA, m.NORMAL])
        self.assertTrue(all(m.alto_paso(p) <= m.ALTO_PASO for p in pasos))


class CarpetaDeLaSkill(Base):
    def test_los_scripts_no_escriben_en_ella(self):
        """Se ejecutan sobre una copia y sin la variable que desactiva __pycache__."""
        skill = self.carpeta / "skill"
        shutil.copytree(SKILL, skill)
        antes = {str(p) for p in skill.rglob("*")}
        juego = self.carpeta / "juego"
        shutil.copytree(MUESTRA, juego)
        entorno = {k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"}
        for orden in (["comprobar_juego.py", juego, "--biblioteca", BIBLIOTECA], ["crear_juego.py", juego, "--biblioteca", BIBLIOTECA],
                      ["analizar_resultados.py", "--help"]):
            r = subprocess.run([sys.executable, str(skill / "scripts" / orden[0]), *map(str, orden[1:])], env=entorno, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual({str(p) for p in skill.rglob("*")} - antes, set())

    def test_no_se_crea_un_juego_dentro(self):
        """También sobre una copia, para que un fallo no escriba en la skill de verdad."""
        skill = self.carpeta / "skill"
        shutil.copytree(SKILL, skill)
        juego = skill / "assets" / "ejemplo"
        r = subprocess.run([sys.executable, str(skill / "scripts" / "crear_juego.py"), str(juego)], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("dentro de la skill", r.stdout + r.stderr)
        self.assertFalse((juego / "renpy").exists())


class Crear(Base):
    def test_volver_a_crear_conserva_solo_saves(self):
        juego = crear(self.revisar()) / "game"
        (juego / "saves").mkdir()
        (juego / "saves" / "persistent").write_text("x", encoding="utf-8")
        (juego / "sobra.rpy").write_text("x", encoding="utf-8")
        crear(self.revisar())
        self.assertEqual((juego / "saves" / "persistent").read_text(encoding="utf-8"), "x")
        self.assertFalse((juego / "sobra.rpy").exists())
        self.assertTrue((juego / "retos.rpy").is_file())

    def test_solo_copia_lo_que_usa(self):
        destino = crear(self.revisar())
        imagenes = {p.name for p in (destino / "game" / "images").iterdir()}
        self.assertIn("sala-biblioteca.webp", imagenes)
        self.assertNotIn("sala-despacho.webp", imagenes)
        self.assertFalse((destino / "game" / "pruebas.rpy").exists())
        datos = json.loads((destino / "game" / "datos_juego.json").read_text(encoding="utf-8"))
        self.assertEqual(datos["cerraduras"]["cajon"]["codigo"], "221")

    def test_no_pisa_un_proyecto_ajeno(self):
        lector = self.revisar()
        (self.carpeta / "renpy" / "game").mkdir(parents=True)
        propio = self.carpeta / "renpy" / "game" / "script.rpy"
        propio.write_text("mío", encoding="utf-8")
        with self.assertRaises(ErrorDeLectura):
            crear(lector)
        self.assertEqual(propio.read_text(encoding="utf-8"), "mío")


if __name__ == "__main__":
    unittest.main()
