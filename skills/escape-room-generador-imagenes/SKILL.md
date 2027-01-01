---
name: escape-room-generador-imagenes
description: Producir y ampliar la biblioteca de imágenes de los escape rooms docentes (salas con zonas clicables, capas, objetos de inventario, primeros planos y personajes) con ComfyUI y FLUX.2 klein en un PC con GPU. Usar para generar, retocar, elegir, preparar o validar estas imágenes, o para añadir salas y personajes nuevos. No crea juegos ni hace falta para usar la biblioteca, que está en escape-room-evaluable.
---

# Generador de imágenes para escape rooms

Produce las imágenes que usan los juegos docentes de tipo escape room. Se reparte el trabajo con otra skill:

- **`escape-room-generador-imagenes` (esta):** estilo, peticiones, ComfyUI y scripts. Solo la necesita quien amplía la biblioteca.
- **`escape-room-evaluable`:** **contiene las imágenes finales**, en `assets/biblioteca/`, y crea los juegos. No depende de esta.

Las dos carpetas deben estar juntas en `skills/`, porque los scripts escriben en la otra. Si la biblioteca está en otro sitio, indícalo con la variable `BIBLIOTECA_ESCAPE`.

## Qué leer

| Archivo | Cuándo |
|---|---|
| [references/produccion.md](references/produccion.md) | Para generar imágenes: pasos, órdenes y reparto de tareas |
| [references/assets.md](references/assets.md) | Antes de escribir una petición o dar una imagen por buena: estilo, medidas y controles |
| [references/catalogo.md](references/catalogo.md) | Para saber qué salas, personajes y objetos faltan, y en qué fase van |
| [references/comfyui.md](references/comfyui.md) | Para instalar o arrancar ComfyUI, o si falla |

## Reglas

1. **El usuario elige.** Enseña las hojas de revisión y recomienda, pero no des una imagen por buena sin su visto bueno.
2. **Los originales van fuera del repositorio.** Dentro, solo los WebP finales y `catalogo.yaml`.
3. **Ningún texto dentro de las imágenes.** Todo lo legible lo escribe Ren'Py.
4. **Toda imagen se puede repetir.** Pasa siempre por los scripts, que anotan modelo, semilla, lote, posición, texto y ediciones.
5. **Sin personas reales, marcas ni personajes existentes.** Los personajes son adultos.
6. **Al publicar, declara el uso de IA** (`LICENCIA.md`, junto a las imágenes).

## Proceso

```
listas/<fase>.yaml → generar.py → revisar.py candidatos → elegir.py → preparar.py → validar.py
```

- `generar.py`: lanza los flujos de `workflows/` por la API de ComfyUI. Con `--retocar`, edita una imagen ya elegida.
- `revisar.py`: hojas de candidatos, zonas, montaje y biblioteca. Con `laminas`, crea las que usa la otra skill para elegir salas y personajes.
- `elegir.py`: marca el candidato bueno. En las ediciones, pega solo la zona que ha cambiado. También trae imágenes de otra fase (`--traer`) y une ropa y expresión (`--combinar`).
- `preparar.py`: recorta, separa capas, ajusta tamaños, exporta a WebP y registra.
- `validar.py`: comprueba la biblioteca. Debe terminar sin errores antes de proponer un commit.

Cada script explica sus opciones con `--help`.

## Punto de unión

`catalogo.yaml` es el contrato entre las dos skills. Su formato está en `../escape-room-evaluable/references/biblioteca.md`. Si cambia, sube su número de versión y actualiza a la vez ese documento, los scripts de aquí y lo que lo lea en la otra skill.
