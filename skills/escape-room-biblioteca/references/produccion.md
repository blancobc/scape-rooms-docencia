# Producir imágenes

Guía para quien ejecuta la producción en el PC con ComfyUI: Claude Code, otro agente o una persona.

## Quién hace qué

- **El agente:** lanza los scripts, mira las hojas, descarta lo claramente malo, recomienda y propone los retoques.
- **El usuario:** elige y aprueba. Quiere entender ComfyUI, así que conviene explicarle en una o dos frases qué se cambia y por qué cuando haya algo que aprender.
- **Repositorio:** se habla antes de cualquier cambio, commit o push. El push lo hace el usuario.

## Preparación

1. ComfyUI abierto en otra terminal ([comfyui.md](comfyui.md)).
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

- **¿Ninguno sirve?** Con el mismo texto y otra semilla: `generar.py $L --solo llave --otra`. Si falla siempre lo mismo, cambia el texto en la lista.
- **¿Casi sirve?** `generar.py $L --retocar llave "Remove the small mark on the ring"`, y se elige entre los candidatos nuevos. Los retoques se encadenan y quedan registrados.
- **Lo que depende de otra imagen** (capas, expresiones, vistas) espera a que se elija la de partida. Vuelve a ejecutar `generar.py $L` tras elegirla.

## Orden dentro de una fase

1. **Sala principal.** Elige la de objetos más claros y separados, no la más bonita. Límpiala con `--retocar` **antes** de sacar capas: si la sala cambia después, hay que rehacerlas, y los scripts lo exigen.
2. **Capas y vistas cercanas.**
3. **Zonas.** `preparar.py`, mirar `revisar.py zonas $L <sala>`, escribir las coordenadas en la lista y repetir hasta que encajen. La hoja lleva una cuadrícula de 100 px. Al acabar, `preparar.py` otra vez para que pasen al registro.
4. **Personaje.** Valida primero la cara neutra: relajada, sin sudor ni manchas. Después, las expresiones, siempre a partir de ella.
5. **Objetos y primeros planos.**
6. **Montaje.** `revisar.py montaje $L cafeteria --personaje encargada-neutra --objetos llave ticket vasos nota`.

## Si algo sale mal

| Problema | Qué hacer |
|---|---|
| `elegir.py` no encuentra ningún cambio | El modelo no ha hecho caso. Otro candidato, o un texto más concreto |
| Pega de más o de menos | `--zona X Y ANCHO ALTO`, en píxeles de la imagen generada; `--entera` como último recurso |
| Avisa de desplazamiento o cambio excesivo | Otro candidato: ese ha redibujado la escena |
| Quedan restos de color al recortar | `fondo: verde` o `fondo: blanco` en la lista, y volver a generar |
| Dos capas se tocan | Júntalas en una |
| Una vista cercana no se parece a la sala | Quita su campo `de` y describe la máquina con las mismas palabras que en la sala |

## Fase 1: por dónde empezar

Esto aún no se ha comprobado con el modelo real. Resuélvelo antes de generar en serie:

1. **Fondo de color plano.** Genera `llave` y `encargada-neutra` con el fondo magenta de serie, prepáralas y mira el recorte. Si el color no es plano o tiñe los bordes, prueba `verde` y después `blanco`. Anota el resultado en [assets.md](assets.md).
2. **Vista cercana por referencia.** Comprueba si `maquina-cerrada`, generada a partir de la cafetería, conserva la misma máquina.
3. **Primeros planos en blanco.** Comprueba que `ticket-blanco` y `nota-blanca` salen sin letras ni líneas.

La lista está en `listas/fase-1.yaml`: 16 imágenes. Las finales van a `skills/escape-room-evaluable/assets/biblioteca/`. Falta rellenar las zonas de las cuatro salas. **Integrar las imágenes en `operacion-vaso-doble-escape/` es otra tarea** y se habla antes: hay que cambiar los nombres `.png` de `escape_pantallas.rpy` y `script.rpy`, las zonas de `escape_datos.rpy` y la posición de las capas en `escape_flujo.rpy`.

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
    cambio: "Change only her facial expression: she now smiles warmly and happy"
```

Opcionales:
- `conservar`: lo que una edición no debe tocar, si no basta con el texto de serie.
- `fondo`: `magenta`, `verde` o `blanco`.
- `colocacion`: postura de un objeto, en lugar de la diagonal.
- `lote`: cuántos candidatos.
- `final: false`: imagen intermedia que no pasa a la biblioteca.
- `de` con `contenido`, en lugar de `cambio`: imagen nueva que usa otra como referencia.
