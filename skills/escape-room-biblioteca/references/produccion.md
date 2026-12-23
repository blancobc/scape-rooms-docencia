# Producir imágenes

Guía para quien ejecuta la producción en el PC con ComfyUI: Claude Code, otro agente o una persona.

## Quién hace qué

- **El agente:** lanza los scripts, mira las hojas, descarta lo claramente malo, recomienda y propone los retoques.
- **El usuario:** elige y aprueba. Quiere entender ComfyUI, así que conviene explicarle en una o dos frases qué se cambia y por qué cuando haya algo que aprender.
- **Repositorio:** se habla antes de cualquier cambio. Los commits y el push los hace el usuario; el agente propone el texto.

## Preparación

1. ComfyUI abierto. El agente puede abrirlo y reiniciarlo sin preguntar, como explica [comfyui.md](comfyui.md), «Abrir y reiniciar».
2. Usa el Python de ComfyUI, que ya trae Pillow, numpy, scipy y PyYAML:

```bash
cd skills/escape-room-biblioteca/scripts
PY=~/IA/ComfyUI/.venv/bin/python
L=../listas/fase-1.yaml
$PY generar.py $L --simular        # muestra los textos sin generar nada
```

## Una vuelta completa

```bash
$PY generar.py $L --solo llave             # 1. candidatos
$PY revisar.py candidatos $L --solo llave  # 2. hoja numerada: imprime la ruta; hay que mirarla
$PY elegir.py $L llave 2                   # 3. el número que diga el usuario
$PY preparar.py $L --solo llave            # 4. archivo final y registro, en escape-room-evaluable
$PY validar.py                             # 5. sin errores
```

- **Usa siempre `--solo`.** Sin él se genera la lista entera, incluidas las imágenes intermedias de los recortes, que no deben generarse: se hacen con `elegir.py --recortar`.
- **¿Ninguno sirve?** Con el mismo texto y otra semilla: `generar.py $L --solo llave --otra`. Si falla siempre lo mismo, cambia el texto en la lista.
- **¿Casi sirve?** `generar.py $L --retocar llave "Remove the small mark on the ring"`, y se elige entre los candidatos nuevos. Los retoques se encadenan y quedan registrados.
- **Lo que depende de otra imagen** (capas, expresiones, vistas) espera a que se elija la de partida. Tras elegirla, ejecuta `generar.py $L --solo <ids>` con las que dependen de ella.

## Orden dentro de una fase

1. **Sala principal.** Elige la de objetos más claros y separados, no la más bonita. Límpiala con `--retocar` **antes** de sacar capas: si la sala cambia después, hay que rehacerlas, y los scripts lo exigen.
2. **Capas y vistas cercanas.**
3. **Zonas.** `preparar.py`, mirar `revisar.py zonas $L <sala>`, escribir las coordenadas en la lista y repetir hasta que encajen. La hoja lleva una cuadrícula de 100 px. Al acabar, `preparar.py` otra vez para que pasen al registro.
4. **Personaje.** Valida primero la cara neutra: relajada, sin sudor ni manchas. Después, las expresiones, siempre a partir de ella.
5. **Objetos y primeros planos.**
6. **Montaje.** `revisar.py montaje $L cafeteria --personaje encargada-neutra --objetos llave ticket vasos nota`.
7. **Láminas.** `revisar.py laminas` las vuelve a crear desde la biblioteca. Hazlo al cerrar la fase o si cambia una sala, sus zonas o un personaje. Después, actualiza en `diseno.md` §4 qué salas hay en cada una: la orden las escribe al terminar.

## Si algo sale mal

| Problema | Qué hacer |
|---|---|
| `elegir.py` no encuentra ningún cambio | El modelo no ha hecho caso. Otro candidato, o un texto más concreto |
| Pega de más o de menos | `--zona X Y ANCHO ALTO`, en píxeles de la imagen generada; `--entera` como último recurso |
| Un retoque pequeño o una capa encuentra cambios en otros sitios | El modelo retoca un poco todo y a veces quita otro objeto (al quitar los vasos se llevó la papelera). Usa siempre `--zona` alrededor del objeto |
| En un personaje, la zona editada es casi toda la imagen | La edición cambia el tono del fondo y el contorno del cuerpo. En las expresiones, pega **solo la cara**, dentro de su contorno: con la cabeza entera quedan halos en el pelo o en el pañuelo. Las zonas están abajo, en «Zonas de cada personaje». El aviso de cambio fuera de la zona sale por el fondo, que luego se recorta |
| Un objeto oscuro sobre fondo oscuro se quita a medias (un cable sobre el rodapié) | `--entera`, si aún no hay capas ni vistas sacadas de esa imagen y el aviso de cambio fuera es pequeño |
| Un candidato borra de más, pero deja bien el fondo | Sirve: `--zona` solo sobre lo que querías quitar |
| Avisa de desplazamiento o cambio excesivo | Otro candidato: ese ha redibujado la escena. Si has usado `--zona`, mira el resultado: el aviso mide toda la imagen |
| Quedan restos de color al recortar | Si es una sombra, otro candidato. Si es el color, `fondo: verde` o `fondo: blanco` en la lista, y volver a generar |
| Dos capas se tocan | Júntalas en una |
| Una vista cercana de un mueble no se parece a la sala | Parte de un recorte de la sala: `elegir.py L <recorte> --recortar <sala> X Y ANCHO ALTO` (imagen intermedia con `final: false`, en proporción 16:9). La vista va con `de` al recorte y un `cambio` que pide redibujarla nítida; se elige con `--entera`. Así salió `maquina-cerrada` (entonces se recortó a mano y se importó) |
| El modelo no añade o no cambia algo pequeño de una sala (tres vasos en una bandeja) | Retoca un recorte ampliado y devuélvelo: `--recortar` la zona, un asset intermedio con `de` y `cambio` que se elige con `--entera`, y `elegir.py L <sala> --pegar <retoque>`, que lo reduce y pega solo lo que ha cambiado. Queda como una edición más de la sala. Después hay que rehacer sus capas. Así salieron los vasos de prueba |
| Una sala cambia después de sacar un recorte con `--recortar` | **Los scripts no avisan** de que la vista cercana ha quedado antigua (con las capas, sí). Vuelve a recortar, genera otra vez la vista y rehaz su capa |
| Un objeto de una sala sale enredado o fusionado con otro | Retocarlo conserva el enredo. Quítalo primero («Remove…») y pídelo de nuevo sobre el hueco. Así salieron los libros, el fusible y la carpeta |
| Un ojo mira hacia otro lado | Retoque con `--zona` solo sobre ese ojo |
| El objeto añadido a una vista sale pequeño o flota delante del mueble | Cierra más el recorte de la sala y di dónde se apoya («its bottom edge rests on the flat desk top») |
| Al quitar un objeto queda un parche o un rectángulo en la pared | Es el tono. Da a la capa un `conservar` propio que fije los colores («exactly the same blue tones and the same soft light on the wall»), o amplía la zona hasta incluir el mueble entero de detrás |
| Al quitar un objeto queda su sombra o su reflejo | Amplía la `--zona` hasta incluirlos |
| Borrar algo pequeño estropea lo que tiene al lado | Si no molesta, déjalo. Pegar una zona mínima junto a otro objeto lo daña |
| Tres tandas y sigue sin salir | Para y propón otra solución: otra forma, un retoque o aceptar la diferencia. Con un objeto, cámbialo por otro más macizo: el silbato de la estación acabó siendo una gorra |
| ComfyUI se cierra con «Memory access fault» | Fallo esporádico del controlador. Vuelve a abrirlo ([comfyui.md](comfyui.md), «Abrir y reiniciar») y repite la orden: no se pierde nada |

## Zonas de cada personaje

Para `elegir.py --zona X Y ANCHO ALTO`. La ropa usa `0 Y 832 (1216−Y)`, con la Y de la línea de corte.

| Personaje | Cara (expresiones) | Línea de corte (ropa) |
|---|---|---|
| `tecnico` | 330 190 210 214 | 404 |
| `profesora` | 325 185 210 295 | 485 |
| `conserje` | 335 100 190 308 | 408 |
| `encargada` | 230 120 370 330 (cabeza entera, fase 1) | 466 |
| `alumna` | 300 140 240 305 | 480 |
| `alumno` | 310 180 235 300 | 484 |

- **`encargada`:** no subas el corte de 466, porque sus expresiones ocupan hasta Y=465.
- **`alumna`:** el corte cruza el pañuelo, pero solo se pega lo que cambia y los pliegues se conservan. Más abajo no vale: los hombros de la rebeca empiezan hacia Y=530.
- **`conserje` y `alumno`:** el cuello de su ropa sube a los lados por encima del corte (desde Y=365 y Y=450). Con otra prenda quedarían restos; está sin resolver y por eso no cambian de ropa.

### Ropa de oficios

Cada prenda se genera una sola vez, sobre la cara neutra. Las demás caras se combinan con las que ya existen, sin ComfyUI:

```bash
$PY elegir.py $L tecnico-neutro --traer ~/IA/escape-assets/fase-2       # 1. caras de otra fase («final: false»)
$PY generar.py $L --solo tecnico-mono-neutro                            # 2. la prenda, sobre la cara neutra
$PY elegir.py $L tecnico-mono-neutro 1 --zona 0 404 832 812             # 3. pegar por debajo de la línea de corte
$PY elegir.py $L tecnico-mono-contento --combinar tecnico-contento      # 4. las otras tres caras
```

Mira después las cuatro caras juntas y el cuello ampliado. `elegir.py` avisa de cambio fuera de la zona y de zona muy grande: es normal al cambiar de ropa. También avisa si la ropa toca más del 10 % de la cara; en `tecnico` pasa y no se nota.

## Tandas grandes

- Lanza las imágenes en una sola serie, no en paralelo: `generar.py` guarda el registro al terminar cada una. **No uses `elegir.py` mientras genera**, porque se perdería la elección.
- Si ComfyUI se cierra, ábrelo y repite la orden: continúa por donde iba. Con `--otra` no: repite solo los `id` que falten.
- Enseña los iconos juntos: a 52 px reales sobre `#103c3b` y al lado de su capa.
- Cuenta, por cada cuatro imágenes, con unos 18 s los objetos, 22 s las salas nuevas, 31 s la ropa y 43 s las ediciones de una sala.
- Genera juntas las salas de varios kits, y después sus vistas, sus capas y sus objetos. Así se elige una hoja por paso y se espera menos.

## Fases hechas

| Fase | Lista | Finales |
|---|---|---|
| 1 | `listas/fase-1.yaml` | 16 |
| 2 | `listas/fase-2.yaml` | 85 |
| 3 | `listas/fase-3.yaml` | 112 |

Las finales están en `skills/escape-room-evaluable/assets/biblioteca/`, con las zonas de todas las salas.

Comprobaciones hechas el 21/12/2026, antes de generar en serie:

1. **Fondo de color plano:** el magenta sirve. Hay que descartar los candidatos con sombra ([assets.md](assets.md), sección 3).
2. **Vista cercana por referencia:** conserva la máquina, pero se inventa el fondo. Funciona mejor partir de un recorte de la sala (tabla «Si algo sale mal»).
3. **Primeros planos en blanco:** salen sin letras ni líneas.

**Las imágenes de la fase 1 ya están en `juegos-modo-escape/vaso-doble/piloto/`,** que lleva su propia copia. Cambiar una allí es otra tarea y se habla antes: hay que copiar el archivo a `renpy/game/images/` y, si cambian sus zonas o la posición de una capa, actualizar `escape_datos.rpy` o `escape_pantallas.rpy`.

## Formato de la lista

```yaml
trabajo: ~/IA/escape-assets/fase-1   # fuera del repositorio
assets:
  - id: cafeteria          # identificador y nombre del archivo
    tipo: sala             # sala, capa, objeto, detalle o personaje
    uso: Para qué sirve.
    contenido: >-          # qué se ve, en inglés
      A bright cafeteria…
    zonas:                 # solo salas, en coordenadas de 1280 × 720
      - {id: maquina, etiqueta: Máquina de devolución, x: 905, y: 145, ancho: 205, alto: 495}
  - id: papelera
    tipo: capa
    sala: cafeteria        # la sala que contiene el objeto
    cambio: Remove the metal waste bin and its shadow
  - id: encargada-contenta
    tipo: personaje
    de: encargada-neutra   # imagen de partida
    cambio: "Change only her facial expression: she now has a gentle warm happy smile, with eyes open"
```

Opcionales:
- `conservar`: lo que una edición no debe tocar, si no basta con el texto de serie.
- `fondo`: `magenta`, `verde` o `blanco`.
- `colocacion`: postura de un objeto, en lugar de la diagonal.
- `lote`: cuántos candidatos.
- `final: false`: imagen intermedia que no pasa a la biblioteca.
- `de` con `contenido`, en lugar de `cambio`: imagen nueva que usa otra como referencia.
