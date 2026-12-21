"""Operaciones de imagen: pegar solo lo que ha cambiado, recortar el fondo y sacar capas."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def abrir(ruta):
    return np.asarray(Image.open(ruta).convert("RGB")).astype(np.int16)


def diferencia(a, b):
    return np.abs(a - b).max(-1)


def diferencia_tolerante(a, b):
    """Diferencia que ignora contornos movidos hasta 1 px: compara cada píxel con sus vecinos."""
    vecinos = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
    de_a = np.minimum.reduce([diferencia(a, np.roll(b, v, (0, 1))) for v in vecinos])
    de_b = np.minimum.reduce([diferencia(b, np.roll(a, v, (0, 1))) for v in vecinos])
    return np.minimum(de_a, de_b)


def mascara_cambio(original, editada, zona=None, umbral=30, minimo=10, suave=8):
    """Máscara (0-1, borde suave) de lo que la edición ha cambiado de verdad.

    La edición redibuja toda la imagen, así que siempre varía un poco el tono y el borde
    de los contornos. Eso se descarta; se conserva lo que cambia de verdad, aunque sea un
    trazo fino como una ceja. zona = (x, y, ancho, alto) limita la búsqueda.
    minimo = píxeles que debe tener un cambio para no tratarlo como ruido.
    suave = diferencia mínima para seguir un cambio ya encontrado hasta su borde.
    """
    alto, ancho = original.shape[:2]
    dif = diferencia_tolerante(original, editada)
    # Dos umbrales: el alto dice dónde hay un cambio y el bajo, hasta dónde llega. Así no se
    # pierden las partes claras de un objeto sobre un fondo claro (papel blanco en la pared).
    manchas, _ = ndi.label(ndi.binary_dilation(ndi.gaussian_filter(dif.astype(np.float32), 1) > suave, np.ones((3, 3))))
    fuertes = np.unique(manchas[dif > umbral])
    cambio = np.isin(manchas, fuertes[fuertes > 0])
    if zona:
        x, y, w, h = zona
        dentro = np.zeros((alto, ancho), bool)
        dentro[max(y, 0):y + h, max(x, 0):x + w] = True
        cambio &= dentro
    cambio = ndi.binary_opening(cambio, np.ones((2, 2)))
    # Se unen los trozos cercanos del mismo cambio antes de medir su tamaño.
    unido = ndi.binary_closing(np.pad(cambio, 20), np.ones((3, 3)), iterations=9)[20:-20, 20:-20]
    etiquetas, n = ndi.label(unido)
    if n:
        reales = ndi.sum(cambio, etiquetas, range(1, n + 1))
        buenas = 1 + np.flatnonzero(reales >= minimo)
        unido = np.isin(etiquetas, buenas)
    unido = ndi.binary_fill_holes(unido)
    if not unido.any():
        return np.zeros((alto, ancho), np.float32)
    grande = ndi.binary_dilation(unido, np.ones((3, 3)), iterations=8)
    return np.clip(ndi.gaussian_filter(grande.astype(np.float32), 3), 0, 1)


def mezclar(original, editada, mascara):
    m = mascara[..., None]
    return np.rint(original * (1 - m) + editada * m).astype(np.int16)


def medir_edicion(original, editada, mascara):
    """Controles de la guía: desplazamiento y cambio fuera de la zona editada."""
    fuera = mascara < 0.01
    dif = diferencia(original, editada)
    a, b = (np.where(fuera, i.mean(-1), 0.0) for i in (original, editada))
    f = np.fft.rfft2(a) * np.conj(np.fft.rfft2(b))
    c = np.fft.irfft2(f / np.maximum(np.abs(f), 1e-9), s=a.shape)
    dy, dx = np.unravel_index(np.argmax(c), c.shape)
    dy, dx = (int(d - n) if d > n / 2 else int(d) for d, n in ((dy, a.shape[0]), (dx, a.shape[1])))
    return dict(desplazamiento_px=[dx, dy],
                cambio_fuera_pct=round(float((dif[fuera] > 25).mean() * 100), 2) if fuera.any() else 0.0,
                zona_editada_pct=round(float((mascara > 0.01).mean() * 100), 1))


def color_fondo(img):
    """Color del fondo: mediana de los bordes superior y laterales (abajo suele estar el cuerpo)."""
    lados = img[: img.shape[0] * 2 // 3]
    borde = np.concatenate([img[:4].reshape(-1, 3), lados[:, :4].reshape(-1, 3), lados[:, -4:].reshape(-1, 3)])
    return np.median(borde, axis=0)


def recortar_fondo(rgb, huecos_blancos=True):
    """Devuelve (RGBA uint8, avisos). Funciona con fondo de color plano (mejor) o blanco.

    Con fondo blanco no se distingue un hueco de unos dientes o de un papel: en los
    personajes se usa huecos_blancos=False y solo se recorta lo unido al borde.
    """
    avisos = []
    f = color_fondo(rgb)
    dist = np.abs(rgb - f).max(-1).astype(np.float32)
    vivo = f.max() - f.min() > 120
    alto, ancho = dist.shape
    fondo = dist < (70 if vivo else 16)
    etiquetas, n = ndi.label(fondo)
    if not n:
        raise ValueError("no se distingue el fondo")
    borde = np.unique(np.concatenate([etiquetas[0], etiquetas[:, 0], etiquetas[:, -1], etiquetas[-1]]))
    areas = ndi.sum(fondo, etiquetas, range(n + 1))
    if vivo:  # color plano: también son fondo los huecos interiores
        valen = [i for i in range(1, n + 1) if i in borde or areas[i] >= 12]
    else:     # blanco: solo huecos grandes y lisos
        medias = ndi.mean(dist, etiquetas, range(n + 1))
        valen = [i for i in range(1, n + 1) if i in borde or (huecos_blancos and areas[i] >= 0.0008 * alto * ancho and medias[i] < 5)]
        avisos.append("fondo blanco: revisa que no falten zonas blancas ni queden huecos sin recortar")
    fuera = np.isin(etiquetas, valen)
    if fuera.mean() < 0.03:
        raise ValueError("no se distingue el fondo: ocupa menos del 3 % de la imagen")
    # Transparencia parcial solo en una banda de 3 px junto al fondo; el resto es opaco.
    banda = ndi.binary_dilation(fuera, np.ones((3, 3)), iterations=3) & ~fuera
    alfa = np.where(fuera, 0.0, 1.0).astype(np.float32)
    tope = 200.0 if vivo else 90.0
    alfa[banda] = np.clip(dist[banda] / tope, 0, 1)
    # Motas sueltas fuera del objeto principal.
    piezas, k = ndi.label(alfa > 0.3)
    if k > 1:
        tam = ndi.sum(alfa > 0.3, piezas, range(1, k + 1))
        pequenas = 1 + np.flatnonzero(tam < 0.002 * tam.max())
        alfa[np.isin(piezas, pequenas)] = 0
    # El borde lleva mezclado el color del fondo: se sustituye por el del píxel opaco más cercano.
    indices = ndi.distance_transform_edt(alfa < 0.97, return_distances=False, return_indices=True)
    limpio = np.where((banda & (alfa < 0.97))[..., None], rgb[indices[0], indices[1]], rgb)
    rgba = np.dstack([np.clip(limpio, 0, 255), alfa * 255]).round().astype(np.uint8)
    rgba[alfa == 0] = 0
    if vivo:
        resto = (alfa > 0.5) & (np.abs(rgba[..., :3].astype(int) - f).max(-1) < 90)
        if resto.mean() > 0.001:
            avisos.append("quedan restos del color de fondo dentro de la imagen; prueba con otro fondo")
    return rgba, avisos


def caja(alfa, minimo=8):
    ys, xs = np.where(alfa > minimo)
    if not len(xs):
        raise ValueError("la imagen queda vacía al recortar")
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def encuadrar(rgba, lado, margen=0.03):
    """Centra el contenido en un cuadrado transparente y lo ajusta a lado × lado."""
    x0, y0, x1, y1 = caja(rgba[..., 3])
    pieza = Image.fromarray(rgba[y0:y1, x0:x1])
    n = round(max(pieza.size) * (1 + 2 * margen))
    lienzo = Image.new("RGBA", (n, n))
    lienzo.paste(pieza, ((n - pieza.width) // 2, (n - pieza.height) // 2))
    return reducir(lienzo, (lado, lado))


def reducir(img, tamano):
    """Reduce sin halos: multiplica por la transparencia antes de escalar."""
    return img.convert("RGBa").resize(tamano, Image.LANCZOS).convert("RGBA")


def caja_multiplo(mascara, paso=6):
    """Caja que contiene la máscara, con coordenadas múltiplos de «paso» (enteras al dividir entre 1,2)."""
    alto, ancho = mascara.shape
    ys, xs = np.where(mascara > 0.004)
    x0, y0 = int(xs.min()) // paso * paso, int(ys.min()) // paso * paso
    x1 = min(ancho, -(-(int(xs.max()) + 1) // paso) * paso)
    y1 = min(alto, -(-(int(ys.max()) + 1) // paso) * paso)
    return x0, y0, x1, y1
