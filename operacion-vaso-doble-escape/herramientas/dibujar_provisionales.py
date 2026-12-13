"""Imágenes provisionales del modo escape, dibujadas con cairo.

Sustituyen a los marcadores hasta tener las definitivas (assets.yaml).
Uso: python3 dibujar.py <carpeta de salida>
"""
import math
import os
import sys

import cairocffi as cairo

SALIDA = sys.argv[1] if len(sys.argv) > 1 else "."
MENTA = (0.651, 0.918, 0.835)
CREMA = (1.0, 0.965, 0.898)
AMBAR = (1.0, 0.804, 0.604)
ROJO = (1.0, 0.56, 0.50)
VERDE = (0.49, 0.88, 0.63)


def hexa(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lienzo(ancho, alto):
    superficie = cairo.ImageSurface(cairo.FORMAT_ARGB32, ancho, alto)
    return superficie, cairo.Context(superficie)


def redondeado(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def degradado(ctx, x0, y0, x1, y1, paradas):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for pos, color in paradas:
        g.add_color_stop_rgba(pos, *(color if len(color) == 4 else (*color, 1)))
    ctx.set_source(g)


def texto(ctx, cadena, x, y, tam, color, negrita=True, centrado=True, fuente="DejaVu Sans", alfa=1):
    ctx.select_font_face(fuente, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if negrita else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(tam)
    ext = ctx.text_extents(cadena)
    ctx.move_to(x - (ext[2] / 2 + ext[0] if centrado else 0), y)
    ctx.set_source_rgba(*color, alfa)
    ctx.show_text(cadena)


def tornillo(ctx, x, y, r=9):
    degradado(ctx, x - r, y - r, x + r, y + r, [(0, (0.75, 0.78, 0.78)), (1, (0.35, 0.40, 0.41))])
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgba(0.15, 0.18, 0.18, 0.9)
    ctx.set_line_width(2)
    ctx.move_to(x - r * 0.6, y - r * 0.6)
    ctx.line_to(x + r * 0.6, y + r * 0.6)
    ctx.stroke()


def sombra(ctx, x, y, w, h, r, desplaz=8, alfa=0.35):
    for i in range(6):
        redondeado(ctx, x + desplaz - i, y + desplaz - i, w + 2 * i, h + 2 * i, r + i)
        ctx.set_source_rgba(0, 0, 0, alfa / 6)
        ctx.fill()


def guardar(superficie, nombre):
    ruta = os.path.join(SALIDA, nombre)
    superficie.write_to_png(ruta)
    print(ruta)


# --- Marca que late sobre las zonas sin explorar ---------------------------------------
def marca_zona():
    s, ctx = lienzo(112, 112)
    centro = 56
    for i in range(14, 0, -1):
        ctx.arc(centro, centro, 30 + i * 1.6, 0, 2 * math.pi)
        ctx.set_source_rgba(*AMBAR, 0.035)
        ctx.fill()
    ctx.set_line_width(5)
    ctx.arc(centro, centro, 30, 0, 2 * math.pi)
    ctx.set_source_rgba(*AMBAR, 0.95)
    ctx.stroke()
    ctx.arc(centro, centro, 9, 0, 2 * math.pi)
    ctx.set_source_rgba(*CREMA, 0.95)
    ctx.fill()
    guardar(s, "marca-zona.png")


# --- Panel técnico (1672 × 941; las zonas de ZONAS["panel"] escaladas por 1,30625) -------
def panel_tecnico():
    W, H = 1672, 941
    k = 1672 / 1280
    s, ctx = lienzo(W, H)
    # Fondo: chapa interior de la máquina.
    degradado(ctx, 0, 0, 0, H, [(0, hexa("#163b3d")), (1, hexa("#0b2224"))])
    ctx.paint()
    ctx.set_line_width(1)
    for y in range(0, H, 6):
        ctx.move_to(0, y)
        ctx.line_to(W, y)
        ctx.set_source_rgba(1, 1, 1, 0.012 if (y // 6) % 2 else 0.0)
        ctx.stroke()
    # Mazo de cables entre módulos.
    for i, color in enumerate([hexa("#c0563f"), hexa("#e0b44c"), hexa("#4c8bc0"), hexa("#2e2e2e")]):
        ctx.set_line_width(9)
        ctx.set_source_rgb(*color)
        ctx.move_to(int(760 * k), int(260 * k) + i * 22)
        ctx.curve_to(int(780 * k) + 40, int(250 * k) + i * 22, int(790 * k), int(520 * k) + i * 18, int(800 * k), int(560 * k) + i * 18)
        ctx.stroke()

    def modulo(x, y, w, h, rotulo):
        x, y, w, h = int(x * k), int(y * k), int(w * k), int(h * k)
        sombra(ctx, x, y, w, h, 18)
        degradado(ctx, x, y, x, y + h, [(0, hexa("#5c6b6c")), (0.05, hexa("#3d4b4c")), (1, hexa("#263233"))])
        redondeado(ctx, x, y, w, h, 18)
        ctx.fill()
        ctx.set_line_width(2)
        ctx.set_source_rgba(*MENTA, 0.35)
        redondeado(ctx, x + 1, y + 1, w - 2, h - 2, 17)
        ctx.stroke()
        for tx, ty in ((x + 20, y + 20), (x + w - 20, y + 20), (x + 20, y + h - 20), (x + w - 20, y + h - 20)):
            tornillo(ctx, tx, ty)
        # Placa con el rótulo.
        degradado(ctx, 0, y + 14, 0, y + 48, [(0, hexa("#d9c38f")), (1, hexa("#a88d55"))])
        ancho_placa = len(rotulo) * 13 + 40
        redondeado(ctx, x + w / 2 - ancho_placa / 2, y + 12, ancho_placa, 34, 6)
        ctx.fill()
        texto(ctx, rotulo, x + w / 2, y + 36, 19, hexa("#2b2216"))
        return x, y, w, h

    # Editor de transiciones: pantalla con un diagrama de estados.
    x, y, w, h = modulo(60, 110, 700, 520, "EDITOR DE TRANSICIONES")
    px, py, pw, ph = x + 44, y + 70, w - 88, h - 118
    degradado(ctx, px, py, px, py + ph, [(0, hexa("#0c2f36")), (1, hexa("#071c21"))])
    redondeado(ctx, px, py, pw, ph, 10)
    ctx.fill()
    ctx.set_line_width(1)
    for gx in range(px + 20, px + pw, 28):
        ctx.move_to(gx, py + 8)
        ctx.line_to(gx, py + ph - 8)
    for gy in range(py + 20, py + ph, 28):
        ctx.move_to(px + 8, gy)
        ctx.line_to(px + pw - 8, gy)
    ctx.set_source_rgba(*MENTA, 0.06)
    ctx.stroke()
    cajas = [(px + 60, py + 150), (px + pw / 2 - 80, py + 150), (px + pw - 220, py + 150)]
    ctx.set_line_width(4)
    for (ax, ay), (bx, by) in zip(cajas, cajas[1:]):
        ctx.move_to(ax + 160, ay + 34)
        ctx.line_to(bx - 10, by + 34)
        ctx.set_source_rgba(*MENTA, 0.9)
        ctx.stroke()
        ctx.move_to(bx - 4, by + 34)
        ctx.line_to(bx - 22, by + 24)
        ctx.line_to(bx - 22, by + 44)
        ctx.close_path()
        ctx.fill()
    ctx.move_to(cajas[2][0] + 80, cajas[2][1] + 68)
    ctx.line_to(cajas[2][0] + 80, py + 330)
    ctx.line_to(cajas[0][0] + 80, py + 330)
    ctx.line_to(cajas[0][0] + 80, cajas[0][1] + 80)
    ctx.set_source_rgba(*AMBAR, 0.9)
    ctx.stroke()
    for cx, cy in cajas:
        redondeado(ctx, cx, cy, 160, 68, 14)
        ctx.set_source_rgb(*hexa("#173b41"))
        ctx.fill_preserve()
        ctx.set_source_rgba(*MENTA, 1)
        ctx.set_line_width(3)
        ctx.stroke()
    for i, ancho in enumerate((100, 70, 120)):
        cx, cy = cajas[i]
        ctx.set_source_rgba(*CREMA, 0.75)
        redondeado(ctx, cx + 80 - ancho / 2, cy + 28, ancho, 12, 6)
        ctx.fill()
    for i, ancho in enumerate((160, 120)):
        ax = (cajas[i][0] + cajas[i + 1][0]) / 2 + 80 - ancho / 2
        ctx.set_source_rgba(*MENTA, 0.55)
        redondeado(ctx, ax, cajas[0][1] - 40, ancho, 10, 5)
        ctx.fill()
    ctx.set_source_rgba(*AMBAR, 0.6)
    redondeado(ctx, px + pw / 2 - 110, py + 300, 220, 10, 5)
    ctx.fill()
    texto(ctx, "_ listo para editar", px + 26, py + ph - 26, 20, MENTA, negrita=False, centrado=False, fuente="DejaVu Sans Mono", alfa=0.7)

    # Banco de pruebas: pilotos y una pequeña pantalla.
    x, y, w, h = modulo(800, 110, 420, 250, "BANCO DE PRUEBAS")
    dx, dy = x + 40, y + 70
    degradado(ctx, dx, dy, dx, dy + 80, [(0, hexa("#13301f")), (1, hexa("#0a1d12"))])
    redondeado(ctx, dx, dy, w - 80, 90, 8)
    ctx.fill()
    texto(ctx, "CASOS  ✓ ✓ ✗", dx + 24, dy + 56, 30, VERDE, centrado=False, fuente="DejaVu Sans Mono", alfa=0.85)
    for i, color in enumerate([VERDE, VERDE, ROJO, VERDE, (0.4, 0.45, 0.45)]):
        lx, ly = x + 70 + i * ((w - 140) / 4), y + h - 70
        for r in range(16, 8, -2):
            ctx.arc(lx, ly, r, 0, 2 * math.pi)
            ctx.set_source_rgba(*color, 0.08)
            ctx.fill()
        ctx.arc(lx, ly, 10, 0, 2 * math.pi)
        ctx.set_source_rgb(*color)
        ctx.fill()

    # Candado de puesta en servicio: interruptor con franja de seguridad y candado de 4 cifras.
    x, y, w, h = modulo(800, 400, 420, 230, "PUESTA EN SERVICIO")
    fx, fy, fw, fh = x + 30, y + 62, w - 60, h - 92
    ctx.save()
    redondeado(ctx, fx, fy, fw, fh, 10)
    ctx.clip()
    ctx.set_source_rgb(*hexa("#e3b23c"))
    ctx.paint()
    ctx.set_source_rgb(*hexa("#1d1d1d"))
    for i in range(-10, 30):
        ctx.move_to(fx + i * 40, fy)
        ctx.line_to(fx + i * 40 + 20, fy)
        ctx.line_to(fx + i * 40 + 20 - fh, fy + fh)
        ctx.line_to(fx + i * 40 - fh, fy + fh)
        ctx.close_path()
        ctx.fill()
    ctx.restore()
    ix, iy, iw, ih = fx + 26, fy + 18, fw * 0.42, fh - 36
    degradado(ctx, ix, iy, ix + iw, iy, [(0, hexa("#4b4f50")), (1, hexa("#2a2d2e"))])
    redondeado(ctx, ix, iy, iw, ih, 10)
    ctx.fill()
    degradado(ctx, ix + iw / 2 - 22, iy + ih - 40, ix + iw / 2 + 22, iy + ih - 40, [(0, hexa("#d23b2f")), (1, hexa("#8e1f17"))])
    redondeado(ctx, ix + iw / 2 - 22, iy + 22, 44, ih - 44, 12)
    ctx.fill()
    texto(ctx, "OFF", ix + iw / 2, iy + ih - 6, 16, CREMA)
    # Candado.
    cx, cy = fx + fw * 0.72, fy + fh * 0.56
    ctx.new_path()
    ctx.set_line_width(14)
    ctx.set_source_rgb(*hexa("#b7bcbc"))
    ctx.arc(cx, cy - 36, 34, math.pi, 2 * math.pi)
    ctx.stroke()
    degradado(ctx, cx - 64, cy - 36, cx + 64, cy + 60, [(0, hexa("#e2c062")), (1, hexa("#a07b25"))])
    redondeado(ctx, cx - 64, cy - 36, 128, 96, 14)
    ctx.fill()
    for i in range(4):
        rx = cx - 52 + i * 27
        ctx.set_source_rgb(*hexa("#202424"))
        redondeado(ctx, rx, cy - 8, 23, 40, 4)
        ctx.fill()
        texto(ctx, "?", rx + 11.5, cy + 21, 22, CREMA)
    guardar(s, "panel-tecnico.png")


# --- Papelera (capa de la cafetería; se muestra a 95 × 135) ----------------------------
def papelera():
    W, H = 190, 270
    s, ctx = lienzo(W, H)
    ctx.save()
    ctx.scale(1, 0.25)
    ctx.arc(W / 2, (H - 8) * 4, 80, 0, 2 * math.pi)
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()
    ctx.restore()
    ctx.move_to(22, 52)
    ctx.line_to(W - 22, 52)
    ctx.line_to(W - 34, H - 10)
    ctx.line_to(34, H - 10)
    ctx.close_path()
    degradado(ctx, 22, 0, W - 22, 0, [(0, hexa("#1f5a55")), (0.45, hexa("#2f8076")), (1, hexa("#174641"))])
    ctx.fill()
    for i in range(5):
        xx = 52 + i * 21.5
        ctx.move_to(xx, 74)
        ctx.line_to(xx + (i - 2) * 2, H - 28)
        ctx.set_source_rgba(0, 0, 0, 0.18)
        ctx.set_line_width(5)
        ctx.stroke()
    degradado(ctx, 0, 36, 0, 62, [(0, hexa("#3b9b8f")), (1, hexa("#236a62"))])
    redondeado(ctx, 12, 36, W - 24, 26, 10)
    ctx.fill()
    # Papeles asomando, uno de ellos el ticket.
    ctx.set_source_rgb(*hexa("#f4eee2"))
    ctx.move_to(70, 40)
    ctx.line_to(84, 6)
    ctx.line_to(104, 12)
    ctx.line_to(92, 42)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgb(*hexa("#e9e2d2"))
    ctx.move_to(108, 40)
    ctx.curve_to(112, 20, 130, 10, 140, 18)
    ctx.line_to(128, 42)
    ctx.close_path()
    ctx.fill()
    # Símbolo de reciclaje sencillo.
    ctx.set_line_width(7)
    ctx.set_source_rgba(*MENTA, 0.85)
    for i in range(3):
        ang = i * 2 * math.pi / 3 - math.pi / 2
        ctx.arc(W / 2, 160, 26, ang + 0.35, ang + 1.65)
        ctx.stroke()
    guardar(s, "capa-papelera.png")


# --- Objetos de inventario (512 × 512, fondo transparente) -----------------------------
def llave():
    s, ctx = lienzo(512, 512)
    ctx.translate(256, 256)
    ctx.rotate(-0.6)
    sombra(ctx, -200, -40, 400, 80, 30, 10, 0.25)
    oro = [(0, hexa("#f1d27a")), (0.5, hexa("#c99a35")), (1, hexa("#8f6a1f"))]
    degradado(ctx, -80, -90, -80, 90, oro)
    ctx.arc(-120, 0, 86, 0, 2 * math.pi)
    ctx.arc_negative(-120, 0, 38, 2 * math.pi, 0)
    ctx.fill()
    degradado(ctx, 0, -18, 0, 18, oro)
    redondeado(ctx, -40, -18, 250, 36, 10)
    ctx.fill()
    for dx, alto in ((120, 54), (160, 40), (196, 62)):
        redondeado(ctx, dx, 10, 22, alto, 4)
        ctx.fill()
    ctx.rotate(0.6)
    # Etiqueta «PANEL».
    ctx.translate(-150, -150)
    ctx.rotate(-0.25)
    ctx.set_line_width(5)
    ctx.set_source_rgb(*hexa("#6d5a3a"))
    ctx.move_to(60, 70)
    ctx.line_to(90, 120)
    ctx.stroke()
    degradado(ctx, 0, 0, 0, 80, [(0, hexa("#2f8076")), (1, hexa("#1f5a55"))])
    redondeado(ctx, -20, 0, 150, 76, 14)
    ctx.fill()
    texto(ctx, "PANEL", 55, 50, 30, CREMA)
    guardar(s, "objeto-llave.png")


def ticket():
    s, ctx = lienzo(512, 512)
    ctx.translate(256, 256)
    ctx.rotate(-0.12)
    x, y, w, h = -120, -220, 240, 440
    sombra(ctx, x, y, w, h, 6, 10, 0.3)
    ctx.move_to(x, y)
    ctx.line_to(x + w, y)
    ctx.line_to(x + w, y + h)
    for i in range(12, -1, -1):
        ctx.line_to(x + i * w / 12, y + h - (10 if i % 2 else 0))
    ctx.close_path()
    degradado(ctx, x, 0, x + w, 0, [(0, hexa("#f6f1e6")), (0.5, hexa("#fffdf7")), (1, hexa("#ece5d5"))])
    ctx.fill()
    texto(ctx, "DEV-02", 0, y + 50, 30, hexa("#2b2520"))
    ctx.set_source_rgba(0.2, 0.18, 0.15, 0.6)
    ctx.set_line_width(2)
    ctx.move_to(x + 20, y + 70)
    ctx.line_to(x + w - 20, y + 70)
    ctx.stroke()
    for i in range(8):
        yy = y + 100 + i * 38
        ctx.set_source_rgba(0.2, 0.18, 0.15, 0.55)
        redondeado(ctx, x + 22, yy, 54, 12, 4)
        ctx.fill()
        ctx.set_source_rgba(0.2, 0.18, 0.15, 0.8 if i in (1, 3, 5) else 0.45)
        redondeado(ctx, x + 88, yy, (130, 110, 100, 110, 96, 110, 150, 80)[i], 12, 4)
        ctx.fill()
    guardar(s, "objeto-ticket.png")


def vasos():
    s, ctx = lienzo(512, 512)
    cintas = [hexa("#d9483b"), hexa("#e8c13c"), hexa("#4caf63")]
    for i, (cx, alto) in enumerate(((120, 300), (256, 306), (392, 312))):
        base = 470
        arriba = base - alto
        ctx.save()
        ctx.scale(1, 0.22)
        ctx.arc(cx, (base + 6) / 0.22, 64, 0, 2 * math.pi)
        ctx.set_source_rgba(0, 0, 0, 0.25)
        ctx.fill()
        ctx.restore()
        ctx.move_to(cx - 62, arriba + 30)
        ctx.line_to(cx + 62, arriba + 30)
        ctx.line_to(cx + 50, base)
        ctx.line_to(cx - 50, base)
        ctx.close_path()
        degradado(ctx, cx - 62, 0, cx + 62, 0, [(0, hexa("#e9e4da")), (0.4, hexa("#fffdf8")), (1, hexa("#d6d0c4"))])
        ctx.fill()
        # Funda verde azulada como en la cafetería.
        ctx.move_to(cx - 58, arriba + 120)
        ctx.line_to(cx + 58, arriba + 120)
        ctx.line_to(cx + 54, arriba + 200)
        ctx.line_to(cx - 54, arriba + 200)
        ctx.close_path()
        degradado(ctx, cx - 58, 0, cx + 58, 0, [(0, hexa("#3f7e75")), (0.45, hexa("#5aa196")), (1, hexa("#2f655e"))])
        ctx.fill()
        # Tapa.
        degradado(ctx, 0, arriba, 0, arriba + 34, [(0, hexa("#5aa196")), (1, hexa("#2f655e"))])
        redondeado(ctx, cx - 70, arriba + 4, 140, 30, 10)
        ctx.fill()
        # Cinta de color con la medida.
        ctx.set_source_rgb(*cintas[i])
        redondeado(ctx, cx - 56, arriba + 222, 112, 34, 4)
        ctx.fill()
        texto(ctx, ("7,9", "8,0", "8,1")[i], cx, arriba + 248, 24, CREMA if i != 1 else hexa("#2b2216"))
    guardar(s, "objeto-vasos.png")


def nota():
    s, ctx = lienzo(512, 512)
    ctx.translate(256, 256)
    ctx.rotate(0.08)
    sombra(ctx, -190, -190, 380, 380, 6, 12, 0.3)
    degradado(ctx, 0, -190, 0, 190, [(0, hexa("#fbe37a")), (1, hexa("#f2cf4e"))])
    ctx.move_to(-190, -190)
    ctx.line_to(190, -190)
    ctx.line_to(190, 140)
    ctx.line_to(140, 190)
    ctx.line_to(-190, 190)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgb(*hexa("#d9b23a"))
    ctx.move_to(190, 140)
    ctx.line_to(140, 140)
    ctx.line_to(140, 190)
    ctx.close_path()
    ctx.fill()
    tinta = hexa("#2a3f7a")
    texto(ctx, "Revisión", 0, -100, 44, tinta, fuente="DejaVu Serif")
    texto(ctx, "mañana", 0, -36, 40, tinta, negrita=False, fuente="DejaVu Serif")
    texto(ctx, "08:00", 0, 60, 92, tinta, fuente="DejaVu Serif")
    ctx.set_line_width(5)
    ctx.set_source_rgb(*tinta)
    ctx.move_to(-120, 92)
    ctx.curve_to(-40, 104, 40, 84, 120, 96)
    ctx.stroke()
    guardar(s, "objeto-nota.png")


if __name__ == "__main__":
    os.makedirs(SALIDA, exist_ok=True)
    for funcion in (marca_zona, panel_tecnico, papelera, llave, ticket, vasos, nota):
        funcion()
