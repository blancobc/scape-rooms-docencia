"""Registro cronológico de una partida en CSV, versión 3.

Se conserva fuera del estado de Ren'Py. Separador «;», UTF-8 con BOM y guardado
atómico tras cada evento.
"""
import csv
import io
import os
import time
import uuid
from datetime import datetime

VERSION = 3

CAMPOS = [
    # Partida
    "version", "juego", "partida_id", "alias", "modo", "estado_partida", "inicio_partida", "fin_partida",
    # Evento
    "evento", "fecha_hora", "tiempo_total_s", "reloj_restante_s", "sala", "objeto", "pista_nivel",
    # Reto
    "concepto", "reto", "paso", "tiempo_reto_s", "decision",
    # Respuesta
    "tipo_respuesta", "opcion", "respuesta_texto", "correcta", "error_tipo", "intento",
    "errores_acumulados", "acierto_primera",
]


def _ahora():
    return datetime.now().astimezone().isoformat(timespec="seconds")


class Registro:
    def __init__(self, carpeta, juego, modo, conceptos=None):
        self.carpeta = carpeta
        self.juego = juego
        self.modo = modo
        self.conceptos = conceptos or {}  # reto -> concepto
        self.alias = ""
        self.sala = ""
        self.identificador = uuid.uuid4().hex
        self.inicio = _ahora()
        self.reloj = time.monotonic()
        self.fin = ""
        self.total = ""
        self.intentos = {}
        self.errores = {}
        self.inicio_retos = {}
        self.duracion_retos = {}
        self.filas = []
        self.estado = "en_curso"
        self.error = ""
        self.cuenta_atras = None  # reloj_partida.Reloj
        self.ruta = os.path.join(carpeta, "%s_%s.csv" % (juego.replace("-", "_"), self.identificador))
        self.anotar("inicio_partida")

    def anotar(self, evento, **datos):
        desconocidos = set(datos) - set(CAMPOS)
        if desconocidos:
            raise ValueError("Columnas que no existen: " + ", ".join(sorted(desconocidos)))
        fila = dict.fromkeys(CAMPOS, "")
        fila.update(
            version=VERSION, juego=self.juego, partida_id=self.identificador, alias=self.alias, modo=self.modo,
            estado_partida=self.estado, inicio_partida=self.inicio, fin_partida=self.fin,
            evento=evento, fecha_hora=_ahora(), sala=self.sala,
            tiempo_total_s=round(time.monotonic() - self.reloj, 3) if self.total == "" else self.total,
        )
        reloj = self.cuenta_atras
        if reloj is not None and reloj.activo and reloj.iniciado:
            fila["reloj_restante_s"] = round(reloj.restante(), 1)
        fila.update(datos)
        reto = fila["reto"]
        if reto:
            fila["concepto"] = self.conceptos.get(reto, "")
            if reto in self.duracion_retos:
                fila["tiempo_reto_s"] = self.duracion_retos[reto]
            elif reto in self.inicio_retos:
                fila["tiempo_reto_s"] = round(time.monotonic() - self.inicio_retos[reto], 3)
        self.filas.append(fila)
        self.guardar()

    def poner_alias(self, alias):
        self.alias = alias
        for fila in self.filas:
            fila["alias"] = alias
        self.guardar()

    def empezar_reto(self, reto):
        """Cuenta desde la primera vez que se estudia el reto."""
        if reto not in self.inicio_retos:
            self.inicio_retos[reto] = time.monotonic()
            self.anotar("inicio_reto", reto=reto)

    def terminar_reto(self, reto, superado=True):
        if reto in self.inicio_retos and reto not in self.duracion_retos:
            self.duracion_retos[reto] = round(time.monotonic() - self.inicio_retos[reto], 3)
            self.anotar("fin_reto", reto=reto, opcion="superado" if superado else "no_superado")

    def respuesta(self, reto, paso, opcion, correcta=None, **extra):
        """Intentos y errores se cuentan por reto y paso. `correcta` es None si no hay respuesta buena."""
        decision = "%s.%s" % (reto, paso)
        self.intentos[decision] = self.intentos.get(decision, 0) + 1
        self.errores[decision] = self.errores.get(decision, 0) + int(correcta is False)
        self.anotar(
            "respuesta", reto=reto, paso=paso, decision=decision, opcion=str(opcion),
            correcta="" if correcta is None else int(correcta),
            intento=self.intentos[decision], errores_acumulados=self.errores[decision],
            acierto_primera="" if correcta is None else int(correcta and self.intentos[decision] == 1),
            **extra,
        )

    def terminar(self, estado="completada"):
        if self.estado != "en_curso":
            return
        self.fin = _ahora()
        self.total = round(time.monotonic() - self.reloj, 3)
        self.estado = estado
        self.anotar("fin_partida")
        # Fechas finales y estado en todas las filas facilitan reunir varios CSV.
        for fila in self.filas:
            fila["fin_partida"] = self.fin
            fila["estado_partida"] = self.estado
        self.guardar()

    def contenido(self):
        salida = io.StringIO(newline="")
        escritor = csv.DictWriter(salida, fieldnames=CAMPOS, delimiter=";")
        escritor.writeheader()
        escritor.writerows(self.filas)
        return salida.getvalue()

    def guardar(self):
        try:
            os.makedirs(self.carpeta, exist_ok=True)
            temporal = self.ruta + ".tmp"
            with open(temporal, "w", encoding="utf-8-sig", newline="") as fichero:
                fichero.write(self.contenido())
                fichero.flush()
                os.fsync(fichero.fileno())
            os.replace(temporal, self.ruta)
            self.error = ""
        except OSError as exc:
            self.error = str(exc)
