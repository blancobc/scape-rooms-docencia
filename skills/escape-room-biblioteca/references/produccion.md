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
| Un retoque pequeño o una capa encuentra cambios en otros sitios | El modelo retoca un poco todo y a veces quita otro objeto (al quitar los vasos se llevó la papelera). Usa siempre `--zona` alrededor del objeto |
| En un personaje, la zona editada es casi toda la imagen | La edición cambia el tono del fondo y el contorno del cuerpo. Pega solo la cabeza con `--zona` (en la encargada, `230 120 370 330`); así el cuerpo es idéntico en todas las expresiones. El aviso de cambio fuera de la zona sale por el fondo, que luego se recorta |
| Un objeto oscuro sobre fondo oscuro se quita a medias (un cable sobre el rodapié) | `--entera`, si aún no hay capas ni vistas sacadas de esa imagen y el aviso de cambio fuera es pequeño |
| Un candidato borra de más, pero deja bien el fondo | Sirve: `--zona` solo sobre lo que querías quitar |
| Avisa de desplazamiento o cambio excesivo | Otro candidato: ese ha redibujado la escena. Si has usado `--zona`, mira el resultado: el aviso mide toda la imagen |
| Quedan restos de color al recortar | Si es una sombra, otro candidato. Si es el color, `fondo: verde` o `fondo: blanco` en la lista, y volver a generar |
| Dos capas se tocan | Júntalas en una |
| Una vista cercana no se parece a la sala | Parte de un recorte de la sala: `elegir.py L <recorte> --recortar <sala> X Y ANCHO ALTO` (imagen intermedia con `final: false`, en proporción 16:9). La vista va con `de` al recorte y un `cambio` que pide redibujarla nítida; se elige con `--entera`. Así salió `maquina-cerrada` (entonces se recortó a mano y se importó) |
| El modelo no añade o no cambia algo pequeño de una sala (tres vasos en una bandeja) | Retoca un recorte ampliado y devuélvelo: `--recortar` la zona, un asset intermedio con `de` y `cambio` que se elige con `--entera`, y `elegir.py L <sala> --pegar <retoque>`, que lo reduce y pega solo lo que ha cambiado. Queda como una edición más de la sala. Después hay que rehacer sus capas. Así salieron los vasos de prueba |
| ComfyUI se cierra con «Memory access fault» | Fallo esporádico del controlador ([comfyui.md](comfyui.md)). Vuelve a abrirlo y repite la orden: no se pierde nada |

## Fase 1: por dónde empezar

Comprobaciones hechas el 21/12/2026, antes de generar en serie:

1. **Fondo de color plano:** el magenta sirve. Hay que descartar los candidatos con sombra ([assets.md](assets.md), sección 3).
2. **Vista cercana por referencia:** conserva la máquina, pero se inventa el fondo. Funciona mejor partir de un recorte de la sala (tabla de arriba).
3. **Primeros planos en blanco:** salen sin letras ni líneas.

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
