# Espera breve al cambiar de pantalla: la segunda pulsación de un doble clic no
# debe contestar a la pantalla siguiente.

init -10 python:
    import time
    import pygame

    ESPERA_CLIC_S = 0.35
    # Pantallas que aparecen solas y no cambian lo que se puede pulsar.
    PANTALLAS_PASIVAS = {"notify", "reloj_hud", "guarda_clics", "_performance", "_console_trace"}

    class GuardaClics(renpy.Displayable):
        """Va por encima de todo y descarta las pulsaciones durante la espera.

        La espera cuenta desde que la pantalla nueva se dibuja, no desde que se pide,
        para que una carga lenta no la consuma."""

        def __init__(self):
            super(GuardaClics, self).__init__()
            self.pedida = 0.0
            self.dibujada = 0.0
            self.pulsada = False   # el botón se pulsó durante la espera: falta soltarlo
            self.visibles = None
            self.descartadas = 0
            # Solo para acelerar las pruebas automáticas. No se guarda entre partidas.
            self.sin_espera = False

        def nueva_pantalla(self):
            self.pedida = time.monotonic()
            self.dibujada = None
            renpy.redraw(self, 0)

        def revisar_pantallas(self):
            """Show() y Hide() no empiezan otra interacción: se compara lo que hay en pantalla."""
            visibles = frozenset(s for s in renpy.get_showing_tags("screens") if s not in PANTALLAS_PASIVAS)
            if visibles != self.visibles:
                self.visibles = visibles
                self.nueva_pantalla()

        def esperando(self):
            if self.sin_espera:
                return False
            ahora = time.monotonic()
            if self.dibujada is None:
                return ahora - self.pedida < 2.0
            return ahora - self.dibujada < ESPERA_CLIC_S

        def render(self, ancho, alto, st, at):
            if self.dibujada is None:
                self.dibujada = time.monotonic()
            return renpy.Render(0, 0)

        def descartar(self):
            self.descartadas += 1
            raise renpy.IgnoreEvent()

        def event(self, ev, x, y, st):
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self.pulsada = self.esperando()
                if self.pulsada:
                    self.descartar()
            elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                if self.pulsada or self.esperando():
                    self.pulsada = False
                    self.descartar()
            elif ev.type == pygame.KEYDOWN and ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                if self.esperando():
                    self.descartar()

        def visit(self):
            return []

    guarda = GuardaClics()
    config.start_interact_callbacks.append(guarda.nueva_pantalla)
    config.interact_callbacks.append(guarda.revisar_pantallas)
    config.always_shown_screens.append("guarda_clics")

screen guarda_clics():
    zorder 1000
    add guarda
