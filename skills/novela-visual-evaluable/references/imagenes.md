# Imágenes estilo cómic/manga

## Biblioteca por defecto (sin generar nada)

`assets/biblioteca_imagenes/` incluye **8 personajes con 5 expresiones cada uno** (retratos transparentes en plano medio) y **51 fondos** en WebP (12,5 MB), organizados por **categorías**:
- **universidad:** 6 estudiantes y 13 fondos (laboratorio, cafetería, salón de actos, biblioteca, aula magistral, pasillo, despacho, campus, residencia…);
- **prehistoria:** una directora de excavación, una estudiante en prácticas y 6 fondos (yacimiento, laboratorio de arqueología, museo, dolmen, castro, poblado neolítico);
- **ciudad:** 32 fondos para cualquier asignatura (comisaría, sala de juicio, hospital, consulta, cabina telefónica de noche, parque, plaza, estación, metro, oficina, plató de TV, cocina de restaurante, taller, obra, laboratorio de química, aula de colegio, casa…). Muchos encajan con las profesiones del vestuario.

Los fondos de prehistoria los tiene que revisar el profesor de la asignatura antes de usarlos (ver el aviso de rigor en `CATALOGO.md`). Para ampliar la biblioteca con otras asignaturas, usa `scripts/ampliar_biblioteca.py`.
- Catálogo para el profesor: `CATALOGO.md` y la hoja de contactos `catalogo.jpg`.
- Datos para los scripts: `catalogo.json`.
- Origen y licencia: `LICENCIA.md`. Las imágenes se generaron con IA y hay que declararlo al publicar.

Cuándo ofrecerla: si el profesor no tiene GPU ni clave de API, si quiere un prototipo rápido o si los personajes encajan con su historia. Los **nombres se cambian** al copiar, la personalidad la pone el guion y solo el aspecto es fijo.

```
python scripts/usar_biblioteca.py --listar
python scripts/usar_biblioteca.py <juego>/game/images --personajes sara=lucia iker miguel=dani --fondos laboratorio "sala estudio"
python scripts/usar_biblioteca.py <juego>/game/images --todo
```

- **Personajes:** se copian como `<nombre> <expresion>.webp`, y en Ren'Py se usan con `show lucia explicando`.
- **Fondos:** se copian como `bg <id>.webp`. Con `--fondos laboratorio=aula` se renombra a `bg aula`.
- **Configuración:** el script imprime las líneas listas para `personajes.rpy` (`Character` con su color) y para `imagenes.rpy`. Si la ficha del personaje tiene `alto_sprite` (retrato con encuadre más cercano, como `jon`), la línea `sprite(...)` lleva ese alto para igualar el tamaño de cabeza. `fondo()` y `sprite()` encuentran solos los ficheros `.png`, `.webp` o `.jpg`.
- **Guion:** usa solo las expresiones que existen (ver el catálogo). Si hace falta otra, genera solo esa con el generador local a partir del retrato `normal` de la biblioteca, o usa la más parecida.
- **Mezclar:** se pueden usar los personajes de la biblioteca con fondos generados, o al revés.
- **Ampliar la biblioteca:** sigue las instrucciones de `CATALOGO.md` y mantén el mismo estilo.

## Vestuario: profesiones y poses

`sara`, `iker`, `miguel`, `carmen` y `nerea` tienen además **vestuario** en `assets/biblioteca_imagenes/vestuario/` (hoja `catalogo_vestuario.jpg`, 15,4 MB). Cada **pose** es el personaje de cuerpo entero con la ropa de una profesión y su objeto (camarera con bandeja, detective con lupa, médica con carpeta, cocinero con cucharón…). Cada pose existe con las **5 caras** del personaje. Todos tienen además `casual`, `cruzados` y `saludo`.

| Personaje | Poses de profesión |
|---|---|
| sara | estudiante, camarera, detective, vigilante, limpiadora, investigadora |
| iker | ejecutivo, periodista, cocinero, ingeniero |
| miguel | repartidor, enfermero, entrenador, informatico |
| carmen | medica, abogada, profesora |
| nerea | cientifica, mecanica, jardinera |

```
python scripts/usar_biblioteca.py --listar-vestuario
python scripts/usar_biblioteca.py <juego>/game/images --vestuario sara=lucia iker --fondos cafeteria
```

- **Dónde se copia:** las imágenes van a `<juego>/game/vestuario/<nombre>/`, fuera de `images/`, para que Ren'Py no cree imágenes sueltas. El script escribe además `<juego>/game/vestuario_<nombre>.rpy` con un `layeredimage`, que elige la imagen según la pose y la cara.
- **En el guion:** `show lucia camarera explicando`. La pose y la cara se recuerdan: `show lucia seria` cambia solo la cara. También funcionan los atributos en el diálogo: `lucia detective seria "..."`. Sin pose se usa `casual`; sin cara, la primera de la lista.
- **Nombres de cara con guion bajo** (`sonrisa_ligera`), porque los atributos de Ren'Py no admiten espacios.
- **No mezclar** el mismo personaje con `--personajes` y `--vestuario`, porque los dos definen la imagen `<nombre>`. Con `--vestuario` ya tienes la pose `casual` con todas las caras.
- **Cuándo ofrecerlo:** cuando la temática pide oficios (restaurante, hospital, juicio, obra, laboratorio, redacción…) o cuando conviene que un personaje cambie de papel a lo largo de la historia.
- **Parecido:** cada imagen se dibujó entera, así que el personaje es reconocible pero no idéntico píxel a píxel a su retrato de `personajes/`. Dentro de una misma novela, usa para cada personaje solo uno de los dos.

## Biblia visual (en `04_personajes_estilo.md`)

1. **Cadena de estilo común** que se añade a *todos* los prompts. Ejemplo:
   `anime/manga visual novel style, clean lineart, cel shading, soft pastel colors, expressive faces, high quality, consistent character design`
2. **Descripción fija por personaje** (se copia literal en cada prompt de ese personaje): edad aparente, pelo (color, largo, peinado), ojos, ropa característica, accesorio distintivo, complexión. Cuanto más concreta y estable, más coherencia entre imágenes.
3. **Lista de expresiones** por personaje (solo las que use el guion): `normal`, `feliz`, `sorprendido`, `preocupado`, `pensativo`, `enfadado`, `risa`.
4. **Fondos**: lugares reconocibles para un universitario (aula, cafetería, biblioteca, piso compartido, parada de bus, laboratorio). Sin personajes.
5. Restricciones: personajes adultos (18-25 años) con proporciones realistas, ropa cotidiana, sin contenido sexualizado, sin texto/rótulos en la imagen (los generadores los escriben mal), sin logos ni marcas reales, sin parecido con personajes de anime existentes.

## Nombres de archivo (los que espera Ren'Py)

- Fondos: `bg <lugar>.png` → en Ren'Py `scene bg cafeteria`. Tamaño 1920×1080 (o 1536×1024 y Ren'Py escala).
- Sprites: `<personaje> <expresion>.png` → `show marta feliz`. Plano medio (cintura para arriba) o cuerpo entero, **fondo transparente**, misma escala y encuadre en todas las expresiones.
- Opcional: `cg <escena>.png` para ilustraciones especiales de momento clave.
- Todo en minúsculas, sin tildes, palabras separadas por un espacio.

## Formato de `imagenes/prompts.json`

```json
{
  "estilo": "anime/manga visual novel style, clean lineart, cel shading, soft pastel colors",
  "imagenes": [
    {
      "archivo": "bg cafeteria.png",
      "tipo": "fondo",
      "prompt": "university cafeteria interior, morning light, students' tables, coffee machine, plants, no people"
    },
    {
      "archivo": "marta normal.png",
      "tipo": "sprite",
      "personaje": "marta",
      "prompt": "21-year-old woman, short wavy auburn hair, green eyes, round glasses, mustard hoodie, jeans, tote bag with pins, neutral friendly expression, waist-up, facing viewer"
    }
  ]
}
```

**Fondo de portada (opcional, recomendado):** `"archivo": "bg portada.png", "tipo": "fondo"`, con el lugar más reconocible de la historia y un elemento que evoque el tema, **sin personas** y con la **mitad izquierda tranquila** (poco detalle), porque ahí van el título y los botones; los protagonistas se superponen a la derecha. Ej.: `"university cafeteria at golden hour, energy meter and LED lamps on the counter, calm empty left side, no people"`. Después, `PORTADA_FONDO = "bg portada"` y `fondo("bg portada")` en `imagenes.rpy`.

`tipo` decide el tamaño y el fondo: `fondo` → horizontal 16:9; `sprite` → vertical con fondo transparente (o liso blanco si el proveedor no soporta transparencia); `cg` → horizontal.

## Script `generar_imagenes.py`

```
python scripts/generar_imagenes.py <prompts.json> --salida <carpeta images> [--proveedor openai|gemini|stability] [--solo N] [--forzar] [--manual]
```

- Lee la clave de la variable de entorno (`OPENAI_API_KEY`, `GEMINI_API_KEY`, `STABILITY_API_KEY`). Nunca la escribas en ficheros del proyecto.
- Salta las imágenes que ya existen (usa `--forzar` para regenerar).
- `--solo 2` genera solo las 2 primeras: úsalo para validar el estilo con el profesor antes de gastar en todas.
- `--manual` no llama a ninguna API: crea `prompts_para_copiar.md` con cada prompt completo y su nombre de archivo, para usar en Copilot/Bing Image Creator, Gemini, ChatGPT, Midjourney, Leonardo, etc.
- Si un sprite sale con fondo blanco, se puede quitar con `pip install rembg` y `rembg i entrada.png salida.png` (opcional; avisa al profesor).

## Generación local con ComfyUI (gratis, privada, sin límite)

Requiere una GPU NVIDIA con 8 GB o más (con 12 GB o más va holgada). Probado con una RTX A5000 de 24 GB.

**Instalación**, solo una vez. Pide permiso al profesor indicando nombre, origen y tamaño de cada descarga:
1. **ComfyUI portable** para Windows, de https://github.com/Comfy-Org/ComfyUI/releases.
   - Si el controlador NVIDIA es anterior a la versión 570, usa `ComfyUI_windows_portable_nvidia_cu126.7z` (unos 1,9 GB).
   - Compruébalo con `nvidia-smi`.
   - Descomprímelo en `~/ComfyUI_windows_portable` con 7-Zip.
2. **Modelo de anime SDXL** `animagine-xl-4.0-opt.safetensors` (6,9 GB), de https://huggingface.co/cagliostrolab/animagine-xl-4.0.
   - Licencia CreativeML Open RAIL++-M: permite uso educativo y comercial, prohíbe contenido dañino o discriminatorio y obliga a conservar la licencia.
   - Verifica su SHA-256 con el que publica Hugging Face (`/api/models/<repo>/tree/main` → `lfs.oid`).
   - Cópialo en `ComfyUI_windows_portable/ComfyUI/models/checkpoints/`.
3. **rembg** en el Python de ComfyUI, para los fondos transparentes: `python_embeded\python.exe -m pip install "rembg[cpu]"`. El modelo `isnet-anime` (unos 170 MB) se descarga solo la primera vez.
4. **Arranque:** `run_nvidia_gpu.bat`. Deja la ventana abierta; la API queda en http://127.0.0.1:8188.

**Flujo de generación**, con el profesor:
1. **Referencias:** genera 3 candidatos del retrato «normal» de cada personaje:
   `python scripts/generar_imagenes.py <prompts.json> --proveedor comfyui --archivos "sara normal.png" --candidatos 3`.
   Los candidatos quedan en `imagenes/originales/candidatos/`. Ábrelos con la herramienta de tu entorno para ver imágenes y enséñaselos; si no puedes verlos, dale al profesor la ruta completa de la carpeta para que los revise él. Copia el elegido a `imagenes/originales/sara normal.png`.
2. **Resto de imágenes:** `python scripts/generar_imagenes.py <prompts.json> --proveedor comfyui --salida <juego>/game/images`.
   - Las expresiones se generan **a partir de la referencia** (img2img).
   - Con `--fuerza` se ajusta cuánto cambian: 0,45 para un cambio sutil y 0,65 para uno marcado; por defecto 0,55.
   - Los sprites pasan por rembg y quedan transparentes. Los originales con fondo blanco se guardan en `imagenes/originales/`.
3. **Revisión:** enseña las imágenes al profesor y regenera solo las que fallen con `--archivos "..." --forzar`.
   - Las semillas son fijas por nombre de archivo: el mismo comando da el mismo resultado.
   - Para cambiar una imagen, retoca su prompt o la fuerza.

**Prompts para Animagine:**
- El script añade las etiquetas de calidad recomendadas y un prompt negativo que excluye texto, marcas de agua, contenido explícito y aspecto infantil.
- Las descripciones en inglés funcionan. El modelo responde mejor a etiquetas cortas separadas por comas (`1girl, black hair, low ponytail, glasses, yellow cardigan`) que a frases largas.

**Uso de IA:** declara al publicar que las imágenes se han generado con IA, por ejemplo en el campo correspondiente de itch.io o en los créditos del juego.

## Consejos de coherencia

- Genera primero el sprite `normal` de cada personaje; si gusta, usa esa misma descripción para las expresiones cambiando solo la parte de la expresión.
- Si el proveedor admite imagen de referencia (edición), es la mejor forma de mantener la cara; si no, repite la descripción fija palabra por palabra.
- Revisa diversidad del reparto y que ningún personaje parezca menor de edad.
