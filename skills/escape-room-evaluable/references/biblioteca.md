# Biblioteca de imágenes

Cómo está organizada `assets/biblioteca/` y cómo se usa en un juego. Las imágenes las produce la skill `escape-room-generador-imagenes`, que no hace falta para usarlas.

**Estado (22/12/2026):** la biblioteca tiene 213 imágenes: 48 salas y vistas, 46 capas, 60 objetos, 7 primeros planos y 52 de personajes (6 personajes y 7 ropas de oficio, con 4 expresiones cada uno). Qué salas hay y para qué sirven, en [diseño](diseno.md) §4; cómo se ponen en un juego, en [Ren'Py](renpy.md) §1.

## Archivos

```
assets/biblioteca/
  catalogo.yaml     registro: qué hay y cómo se coloca
  LICENCIA.md       origen de las imágenes y texto para los créditos
  salas/            sala-<id>.webp y capa-<id>.webp
  objetos/          objeto-<id>.webp y detalle-<id>.webp
  personajes/       <personaje>-<expresion>.webp y <personaje>-<ropa>-<expresion>.webp
```

## `catalogo.yaml`

```yaml
version: 1
assets:
  cafeteria:
    archivo: salas/sala-cafeteria.webp
    tipo: sala
    uso: Cafetería de la facultad.
    tamano: [1536, 864]
    zonas:
      - {id: maquina, etiqueta: Máquina de devolución, x: 785, y: 160, ancho: 222, alto: 470}
    procedencia: {modelo: …, semilla: …, lote: …, posicion: …, prompt: …}
  papelera:
    archivo: salas/capa-papelera.webp
    tipo: capa
    uso: Papelera del centro.
    tamano: [258, 354]
    sala: cafeteria
    posicion: {x: 520, y: 425, ancho: 215, alto: 295}
    procedencia: {…}
```

- **Coordenadas:** `zonas` y `posicion` están en píxeles del juego, a 1280 × 720.
- **`tamano`:** píxeles reales del archivo. En salas y capas es 1,2 veces lo que se ve.
- **`procedencia`:** datos para repetir la imagen. El juego no los necesita.
- **`version`:** cambia solo si cambia el formato.

## Cómo se muestra cada tipo

| Tipo | En el juego |
|---|---|
| `sala` | A pantalla completa, 1280 × 720. Es la versión **sin** sus capas |
| `capa` | En su `posicion`, con ese ancho y alto. Se muestra mientras el objeto sigue en la sala |
| `objeto` | A 52 px en el inventario y a 300 px al examinarlo |
| `detalle` | Soporte en blanco, hasta 600 px de alto. El texto lo escribe Ren'Py encima |
| `personaje` | Dentro de una caja de 660 × 610, abajo a la izquierda. Todas las expresiones comparten tamaño y postura |

## Vistas cercanas

Son de tipo `sala`, como la sala a la que pertenecen, y se llaman `<kit>-<vista>`: `despacho-cajon` es una vista de `despacho`. El catálogo no guarda esa relación en ningún campo: se sabe por el nombre.

Excepción de la fase 1: `maquina-cerrada`, `maquina-abierta` y `panel-tecnico` son vistas de `cafeteria`.

## Capas

El archivo de una sala no incluye sus capas: el juego decide cuáles muestra. Hay tres usos:

- **Recoger o apartar:** la capa se ve hasta que el jugador se lleva el objeto o lo mueve.
- **Descubrir:** una capa puede esconder algo. Al quitar `cuadro`, en `despacho`, aparece una caja fuerte. Es la misma zona, y el juego le cambia la etiqueta.
- **Colocar:** al revés. `fusible-cuadro` puede empezar oculta y aparecer cuando el jugador coloca el fusible.

Cuando el jugador recoge una de estas capas, recibe este objeto:

| Vista | Capa que desaparece | Objeto del inventario |
|---|---|---|
| `laboratorio-informatica-puesto` | `usb-puesto` | `memoria-usb` |
| `biblioteca-estanteria` | `libro-estanteria` | `libro` |
| `aula-magistral-mesa` | `mando-mesa` | `mando-proyector` |
| `despacho-cajon` | `agenda-cajon` | `agenda` |
| `laboratorio-quimica-mesa` | `matraz-mesa` | `matraz` |
| `sala-servidores-armario` | `disco-armario` | `disco-duro` |
| `cuarto-tecnico-cuadro` | `fusible-cuadro` | `fusible` |
| `archivo-cajon` | `carpeta-cajon` | `carpeta` |
| `oficina-fotocopiadora` | `toner-fotocopiadora` | `toner` |
| `almacen-caja` | `lector-caja` | `lector-codigos` |
| `consulta-medica-botiquin` | `pastillas-botiquin` | `bote-pastillas` |
| `comisaria-taquilla` | `bolsa-taquilla` | `bolsa-pruebas` |
| `sala-juicio-estrado` | `mazo-estrado` | `mazo` |
| `salon-actos-atril` | `microfono-atril` | `microfono` |
| `residencia-mesa` | `auriculares-mesa` | `auriculares` |
| `taller-mecanico-carro` | `bujia-carro` | `bujia` |
| `cocina-restaurante-frigorifico` | `tarro-frigorifico` | `tarro-especias` |
| `invernadero-mesa` | `tijeras-mesa` | `tijeras-podar` |
| `plato-television-control` | `claqueta-control` | `claqueta` |
| `anden-estacion-consigna` | `maleta-consigna` | `maleta` |
| `laboratorio-arqueologia-mesa` | `hacha-mesa` | `hacha-pulimentada` |
| `museo-vitrina` | `vasija-vitrina` | `vasija` |

## Personajes con ropa de oficio

`tecnico-mono-neutro` es el personaje `tecnico` con la ropa `mono` y la cara `neutro`. En `juego.yaml` se usa como si fuera otro personaje, con `imagen`:

```yaml
personajes:
  mecanico: {nombre: Mecánico, imagen: tecnico-mono, expresiones: [neutro, contento]}
```

Las ropas que hay, en [diseño](diseno.md) §4. `conserje` y `alumno` solo tienen la suya.

## Reglas para quien diseña un juego

- Las zonas de una sala se pueden recortar o quitar, pero no inventar sobre algo que no se ve.
- Cada zona mide al menos 70 × 70 px y no se solapa con otra.
- La franja superior (y < 64) la ocupan el inventario y el reloj; en la inferior (y > 640) aparecen la ayuda y el botón de volver.
- Una pista nunca depende solo del color.
- Al publicar, declara el uso de IA con el texto de `LICENCIA.md`.
