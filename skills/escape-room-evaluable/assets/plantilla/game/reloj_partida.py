"""Cuenta atrás del modo escape, con penalizaciones y prórroga.

Se mantiene fuera del estado reversible de Ren'Py, igual que el registro.
El reloj no se detiene en el menú de pausa: la partida es continua.
Con `limite_s=None` el juego no tiene cuenta atrás: mide el tiempo, pero no resta ni se agota.
"""
import time


class Reloj:
    def __init__(self, limite_s=1800, ahora=time.monotonic):
        self.limite = limite_s
        self._ahora = ahora
        self.inicio = None
        self.fin = None
        self.penalizacion = 0
        self.ultima_penalizacion = None  # (segundos, instante)
        self.instante_agotado = None
        self.agotado_anotado = False

    @property
    def activo(self):
        return self.limite is not None

    @property
    def iniciado(self):
        return self.inicio is not None

    @property
    def en_marcha(self):
        return self.iniciado and self.fin is None

    def iniciar(self):
        if not self.iniciado:
            self.inicio = self._ahora()

    def detener(self):
        if self.en_marcha:
            self.fin = self._ahora()

    def transcurrido(self):
        if not self.iniciado:
            return 0.0
        return (self.fin if self.fin is not None else self._ahora()) - self.inicio

    def restante(self):
        """Segundos que quedan. Negativo durante la prórroga; None sin cuenta atrás."""
        if not self.activo:
            return None
        return self.limite - self.transcurrido() - self.penalizacion

    @property
    def en_prorroga(self):
        return self.activo and self.iniciado and self.restante() <= 0

    def penalizar(self, segundos):
        if not (self.activo and self.en_marcha):
            return
        self.penalizacion += segundos
        self.ultima_penalizacion = (segundos, self._ahora())

    def comprobar_agotado(self):
        """Devuelve True solo la primera vez que se detecta el reloj a cero."""
        if self.agotado_anotado or not self.en_prorroga:
            return False
        self.agotado_anotado = True
        self.instante_agotado = self._ahora()
        return True

    def segundos_desde(self, instante):
        return self._ahora() - instante

    def texto(self):
        restante = self.restante()
        segundos = int(abs(restante)) if restante <= 0 else int(restante + 0.999)
        texto = "{:02d}:{:02d}".format(segundos // 60, segundos % 60)
        return "+" + texto if restante <= 0 else texto

    @staticmethod
    def formato_penalizacion(segundos):
        return "−{}:{:02d}".format(int(segundos) // 60, int(segundos) % 60)
