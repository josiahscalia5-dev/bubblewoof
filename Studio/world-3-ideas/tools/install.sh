#!/bin/bash
# free local painter: FLUX.2 klein 4B (Apache-2.0), runs on the processor
set -e
P="$1"; cd "$P"
export PIP_DISABLE_PIP_VERSION_CHECK=1
if command -v uv >/dev/null; then uv venv -q env --python 3.13; PIPI="uv pip install -q --python env/bin/python"; else python3 -m venv env; PIPI="env/bin/pip install -q"; fi
$PIPI torch torchvision --index-url https://download.pytorch.org/whl/cpu
$PIPI diffusers transformers accelerate gguf safetensors sentencepiece pillow numpy opencv-python-headless scipy
env/bin/python -I -c "import torch,diffusers,transformers;print('torch',torch.__version__,'diffusers',diffusers.__version__,'transformers',transformers.__version__)"
echo INSTALLED
