# ComfyUI

Configuración con la que se han hecho las pruebas (21/12/2026): LMDE 7, RX 9060 XT de 16 GB, PyTorch 2.14.1 con ROCm 7.2 y ComfyUI en `~/IA/ComfyUI`. Con NVIDIA cambia solo la orden de instalar PyTorch.

## Instalar

```bash
sudo apt install git python3-venv python3-pip wget
sudo usermod -aG render,video "$USER"     # solo AMD; después, cerrar la sesión
mkdir -p ~/IA && cd ~/IA
git clone https://github.com/Comfy-Org/ComfyUI.git && cd ComfyUI
python3 -m venv .venv && source .venv/bin/activate
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/rocm7.2
pip install -r requirements.txt
```

Modelos, en `ComfyUI/models/`:

```bash
wget -c -P diffusion_models https://huggingface.co/black-forest-labs/FLUX.2-klein-4b-fp8/resolve/main/flux-2-klein-4b-fp8.safetensors
wget -c -P text_encoders https://huggingface.co/Comfy-Org/flux2-klein-4B/resolve/main/split_files/text_encoders/qwen_3_4b.safetensors
wget -c -P vae https://huggingface.co/Comfy-Org/flux2-dev/resolve/main/split_files/vae/flux2-vae.safetensors
```

FLUX.2 klein **4B** tiene licencia Apache 2.0. La versión de 9B y otros FLUX tienen licencias más restrictivas.

## Usar

```bash
cd ~/IA/ComfyUI && source .venv/bin/activate && python main.py
```

- **Dirección:** http://127.0.0.1:8188. Si es otra, `export COMFYUI_URL=…` antes de usar los scripts.
- **Tiempos de referencia:** de 24 a 35 s por ejecución de una sala o una edición.
- **Liberar memoria sin cerrar:** `curl -X POST http://127.0.0.1:8188/free -H "Content-Type: application/json" -d '{"unload_models": true, "free_memory": true}'`

## Abrir y reiniciar

El agente puede hacerlo sin preguntar. Primero mira si ya está abierto, para no arrancar dos:

```bash
curl -s -m 5 http://127.0.0.1:8188/system_stats | head -c 300    # si responde, está abierto
ss -ltnp | grep 8188                                            # qué proceso usa el puerto
```

Para abrirlo en segundo plano, con el registro en la carpeta de trabajo de la fase, fuera del repositorio:

```bash
T=~/IA/escape-assets/fase-2; mkdir -p $T
cd ~/IA/ComfyUI && setsid nohup .venv/bin/python main.py >> $T/comfyui.log 2>&1 < /dev/null &
```

Espera a que responda `system_stats` antes de generar. Si tarda más de dos minutos, lee el final del registro.

- **Si se ha cerrado:** vuelve a abrirlo y repite la orden de `generar.py`.
- **Si parece colgado:** `generar.py` espera hasta 15 minutos. Comprueba antes que no está trabajando: el registro no avanza y `http://127.0.0.1:8188/queue` no responde o no cambia. Localiza el proceso con `ss`, confirma que es el `main.py` de `~/IA/ComfyUI`, ciérralo con `kill <PID>` (`kill -9` solo si no obedece) y ábrelo otra vez.
- **Si falla tres veces seguidas** con la misma orden: para y avisa al usuario con las últimas líneas del registro. No cambies versiones de PyTorch, ROCm ni controladores.
- **Al terminar la sesión**, di si lo dejas abierto.

## Flujos

Los de `workflows/` se abren en la interfaz (**Abrir un archivo**) y son los mismos que usa `generar.py`, que solo cambia texto, tamaño, lote, semilla, nombre e imagen de referencia.

- `crear-flux.json`: de texto a imagen.
- `editar-flux.json`: usa una imagen como referencia. La codifica (VAE Encode) y la añade a las instrucciones (Reference Latent). El modelo **redibuja la imagen entera** mirándola: por eso `elegir.py` pega solo lo que ha cambiado.

Klein es un modelo acelerado: 4 pasos, cfg 1 y sin texto negativo. Si se guarda un flujo con nodos nuevos, hay que añadirlos a `CAMPOS` en `generar.py`.

## Repetir una imagen

Hacen falta el mismo flujo, texto, tamaño, semilla **y lote**: la imagen es la que ocupa esa posición en el lote. Con otra tarjeta u otra versión de PyTorch puede variar. Los PNG originales llevan dentro el flujo que los generó: se arrastran a la ventana de ComfyUI para recuperarlo.

## Problemas

| Síntoma | Qué hacer |
|---|---|
| «No se puede hablar con ComfyUI» | No está abierto, o usa otro puerto |
| Rechaza la petición con `value_not_in_list` | Falta un modelo o tiene otro nombre |
| PyTorch no ve la GPU (AMD) | Falta el grupo `render`, o no se ha cerrado la sesión |
| Sin memoria o el escritorio va a tirones | `python main.py --reserve-vram 3` |
| Se cierra con «Memory access fault by GPU» y `Fatal Python error: Aborted` | Fallo esporádico de ROCm: pasó tres veces en la fase 1, con lotes de 4 y de 2, y también con `--reserve-vram 3`. Vuelve a abrirlo y repite la orden. Si se hace frecuente, revisa la versión de ROCm o del controlador |
| Imagen negra o distorsionada | Volver a la versión de PyTorch anotada arriba |
