"""Estado de una partida y reglas del escape. Independiente de Ren'Py.

Lo usan el juego y `comprobar_juego.py`, que simula con él el recorrido.
`juego` es el contenido de `datos_juego.json`.
"""


INTENTOS_REPASO = 2
PISTA_REPASO = 2  # en repaso solo se ofrece la segunda, con la regla que se aplica


def frases(textos):
    """[(personaje o None, frase)] a partir de un texto, un {personaje: frase} o una lista de ellos.

    Está aquí porque en un .rpy `list` y `dict` son clases de Ren'Py, que no
    reconocen como propias las que salen de leer un JSON."""
    resultado = []
    for texto in textos if isinstance(textos, list) else [textos]:
        if isinstance(texto, dict):
            resultado += list(texto.items())
        elif texto:
            resultado.append((None, str(texto)))
    return resultado


class Partida:
    def __init__(self, juego):
        self.juego = juego
        self.sala = juego["inicio"]
        self.inventario = []
        self.obtenidos = set()      # también los que ya no se llevan encima
        self.repaso = juego.get("uso") == "repaso"
        self.pasos = {}             # reto -> pasos terminados
        self.fallos = {}            # (reto, paso) -> respuestas falladas: dict(opcion, error, respuesta)
        self.borradores = {}        # (reto, paso) -> respuesta sin terminar, si el paso la conserva
        self.retos = set()          # terminados, superados o no
        self.no_superados = set()   # en repaso, los que han agotado los intentos de algún paso
        self.salas_completas = set()
        self.cerraduras = set()
        self.visitadas = set()      # sala.zona
        self.vistas = set()         # (sala.zona, variante), para la marca de novedad
        self.kits_visitados = {self.kit(self.sala)}
        self.pistas = {}
        self.digitos = []           # dict(titulo, digitos, descripcion)
        self.notas = []             # dict(titulo, texto)
        self.intentos_cerradura = {}

    # Condiciones y variantes

    def cumple(self, condicion):
        c = condicion or {}
        return (all(o in self.obtenidos for o in c.get("objetos", ()))
                and all(r in self.retos for r in c.get("retos", ()))
                and all(x in self.cerraduras for x in c.get("cerraduras", ()))
                and all(z in self.visitadas for z in c.get("zonas", ())))

    def resolver(self, base):
        """Aplica sobre la base, en orden, las variantes cuya condición se cumple."""
        resultado = {k: v for k, v in base.items() if k != "variantes"}
        resultado["variante"] = 0
        for numero, variante in enumerate(base.get("variantes", ()), 1):
            if self.cumple(variante["si"]):
                resultado.update((k, v) for k, v in variante.items() if k != "si")
                resultado["variante"] = numero
        return resultado

    # Salas

    def kit(self, sala):
        """La sala principal: una vista cercana pertenece a la sala de la que es vista."""
        return self.juego["salas"][sala].get("vista_de") or sala

    def datos_sala(self, sala=None):
        return self.resolver(self.juego["salas"][sala or self.sala])

    def zonas(self, sala=None):
        sala = sala or self.sala
        return [self.zona(sala, z) for z in self.juego["salas"][sala]["zonas"]]

    def zona(self, sala, zona):
        datos = self.resolver(self.juego["salas"][sala]["zonas"][zona])
        datos["id"], datos["clave"] = zona, sala + "." + zona
        return datos

    def capas(self, sala=None):
        """Capas visibles: `desde` las hace aparecer y `hasta` las quita."""
        return [c for c in self.juego["salas"][sala or self.sala].get("capas", ())
                if self.cumple(c.get("desde")) and not (c.get("hasta") and self.cumple(c["hasta"]))]

    def ir_a(self, sala):
        self.sala = sala
        self.kits_visitados.add(self.kit(sala))

    def visitar(self, zona):
        self.visitadas.add(zona["clave"])
        self.vistas.add((zona["clave"], zona["variante"]))

    def novedad(self, zona):
        """Lo no explorado y lo que tiene algo que se puede hacer ya."""
        if (zona["clave"], zona["variante"]) not in self.vistas:
            return True
        if zona.get("reto") and zona["reto"] not in self.retos and not self.sigue_en_otra_zona(zona["reto"]):
            return True
        if any(r not in self.retos for r in self.retos_en(zona["clave"])):
            return True
        cerradura = zona.get("cerradura")
        return bool(cerradura) and cerradura not in self.cerraduras and self.se_puede_abrir(cerradura)

    def destino(self, zona):
        """La sala a la que lleva una zona, o None. Una cerradura solo lleva a otra cuando está abierta."""
        cerradura = zona.get("cerradura")
        if cerradura in self.cerraduras and self.juego["cerraduras"][cerradura].get("lleva_a"):
            return self.juego["cerraduras"][cerradura]["lleva_a"]
        return zona.get("va_a")

    # Objetos

    def obtener(self, objeto):
        if objeto in self.obtenidos:
            return False
        self.obtenidos.add(objeto)
        self.inventario.append(objeto)
        return True

    # Retos

    def retos_de(self, sala):
        kit = self.kit(sala)
        return [r for r, d in self.juego["retos"].items() if self.kit(d["sala"]) == kit]

    def paso_actual(self, reto):
        return self.pasos.get(reto, 0)

    def zona_del_paso(self, reto):
        """La zona en la que se hace el paso pendiente, si no es donde se estudia el reto."""
        pasos = self.juego["retos"][reto]["pasos"]
        n = self.paso_actual(reto)
        return pasos[n].get("zona") if n < len(pasos) else None

    def sigue_en_otra_zona(self, reto, clave=None):
        return self.zona_del_paso(reto) not in (None, clave)

    def retos_en(self, clave):
        """Los que tienen en esa zona su segundo paso y ya han superado el primero. Los
        terminados siguen en la lista si se puede volver a ver su resultado."""
        return [r for r, d in self.juego["retos"].items()
                if self.paso_actual(r) and any(p.get("zona") == clave and (r not in self.retos or p.get("ver_acierto"))
                                               for p in d["pasos"])]

    def superado(self, reto):
        return reto in self.retos and reto not in self.no_superados

    def anotar_fallo(self, reto, paso, respuesta, opcion, error):
        self.fallos.setdefault((reto, paso), []).append(dict(respuesta=dict(respuesta), opcion=opcion, error=error))

    def repetida(self, reto, paso, opcion):
        """En repaso, la misma respuesta que acaba de fallar no gasta otro intento."""
        fallos = self.fallos.get((reto, paso))
        return self.repaso and bool(fallos) and fallos[-1]["opcion"] == opcion

    def intentos_restantes(self, reto, paso):
        """Los que quedan en ese paso, o None si no hay límite. No cambian al salir del reto."""
        return INTENTOS_REPASO - len(self.fallos.get((reto, paso), ())) if self.repaso else None

    def agotado(self, reto, paso):
        return self.repaso and self.intentos_restantes(reto, paso) <= 0

    def dejar_paso(self, reto):
        """Se han agotado los intentos: el reto no queda superado, pero sigue y da su recompensa."""
        self.no_superados.add(reto)
        return self.superar_paso(reto)

    def superar_paso(self, reto):
        """Avanza un paso. Devuelve las recompensas: [(origen, título, recompensa)]."""
        if reto in self.retos:
            return []
        datos = self.juego["retos"][reto]
        self.pasos[reto] = self.paso_actual(reto) + 1
        if self.pasos[reto] < len(datos["pasos"]):
            return []
        self.retos.add(reto)
        ganadas = []
        if datos.get("recompensa"):
            ganadas.append((reto, datos["titulo"], datos["recompensa"]))
        kit = self.kit(datos["sala"])
        if kit not in self.salas_completas and all(r in self.retos for r in self.retos_de(kit)):
            self.salas_completas.add(kit)
            sala = self.juego["salas"][kit]
            if sala.get("recompensa"):
                ganadas.append(("sala:" + kit, sala["nombre"], sala["recompensa"]))
        for _origen, titulo, recompensa in ganadas:
            self.recibir(titulo, recompensa)
        return ganadas

    def recibir(self, titulo, recompensa):
        for objeto in recompensa.get("objetos", ()):
            self.obtener(objeto)
        if recompensa.get("digitos"):
            self.digitos.append(dict(titulo=titulo, digitos="".join(str(d) for d in recompensa["digitos"]),
                                     descripcion=recompensa.get("descripcion", "")))
        if recompensa.get("informacion"):
            self.notas.append(dict(titulo=titulo, texto=recompensa["informacion"]))

    def terminada(self):
        return all(r in self.retos for r in self.juego["retos"])

    # Cerraduras

    def retos_pendientes(self, cerradura):
        """Retos que faltan: los de la sala si lleva a otra, y los que pida el juego."""
        return [r for r in self.juego["cerraduras"][cerradura]["exige"] if r not in self.retos]

    def tiene_codigo(self, cerradura):
        return all(o in self.retos or (o.startswith("sala:") and o[5:] in self.salas_completas)
                   for o in self.juego["cerraduras"][cerradura]["codigo_de"])

    def se_puede_abrir(self, cerradura):
        datos = self.juego["cerraduras"][cerradura]
        if self.retos_pendientes(cerradura):
            return False
        if datos["tipo"] == "codigo":
            return self.tiene_codigo(cerradura)
        return datos["objeto"] in self.inventario

    def probar(self, cerradura, codigo=None):
        """Intenta abrir. Devuelve "abierta", "pendiente", "codigo_erroneo" o "sin_objeto".
        Con retos pendientes no se abre aunque el código o el objeto sean los buenos."""
        datos = self.juego["cerraduras"][cerradura]
        if cerradura in self.cerraduras:
            return "abierta"
        self.intentos_cerradura[cerradura] = self.intentos_cerradura.get(cerradura, 0) + 1
        if datos["tipo"] == "codigo":
            if codigo != datos["codigo"]:
                return "codigo_erroneo"
        elif datos["objeto"] not in self.inventario:
            return "sin_objeto"
        if self.retos_pendientes(cerradura):
            return "pendiente"
        self.cerraduras.add(cerradura)
        if datos["tipo"] == "colocar":
            self.inventario.remove(datos["objeto"])
        for objeto in datos.get("da", ()):
            self.obtener(objeto)
        return "abierta"

    # Pistas

    def retos_con_pista(self):
        return [r for r, d in self.juego["retos"].items()
                if r not in self.retos and self.kit(d["sala"]) in self.kits_visitados and self.cumple(d.get("pistas_desde"))]

    def niveles_de_pista(self, reto):
        """Los que se ofrecen en este uso, en orden."""
        return [PISTA_REPASO] if self.repaso else list(range(1, len(self.juego["retos"][reto]["pistas"]) + 1))

    def pistas_vistas(self, reto):
        return [n for n in self.niveles_de_pista(reto) if n <= self.pistas.get(reto, 0)]

    def pista_siguiente(self, reto):
        """El nivel de la próxima pista, o 0 si no quedan."""
        return next((n for n in self.niveles_de_pista(reto) if n > self.pistas.get(reto, 0)), 0)

    def pedir_pista(self, reto):
        nivel = self.pista_siguiente(reto)
        if nivel:
            self.pistas[reto] = nivel
        return nivel
