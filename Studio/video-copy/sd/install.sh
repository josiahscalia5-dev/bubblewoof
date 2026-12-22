#!/bin/bash
# install.sh : the free picture painter (Stable Diffusion, dreamshaper-8-inpainting + LCM, licence CreativeML OpenRAIL-M: results may be used in a paid app). 2 minutes, 4 GB. Then: ./env/bin/python -I fill.py is used by other tools
cd "$(dirname "$0")" && mkdir -p model/{scheduler,text_encoder,tokenizer,unet,vae} lora
[ -x env/bin/python ] || { python3 -m venv env && ./env/bin/pip install -q --disable-pip-version-check torch --index-url https://download.pytorch.org/whl/cpu && ./env/bin/pip install -q --disable-pip-version-check diffusers transformers safetensors accelerate peft opencv-python-headless; }
B=https://huggingface.co/Lykon/dreamshaper-8-inpainting/resolve/main
one(){ [ -s "$1" ] && return; for i in 1 2 3 4 5 6 7 8; do curl -fsSL -C - -o "$1" "$2" && { echo "got $1"; return; }; sleep $((i*8)); done; echo "MISSING $1"; }
for f in model_index.json scheduler/scheduler_config.json text_encoder/config.json unet/config.json vae/config.json tokenizer/merges.txt tokenizer/vocab.json tokenizer/special_tokens_map.json tokenizer/tokenizer_config.json; do one model/$f $B/$f; done
one model/text_encoder/model.safetensors $B/text_encoder/model.fp16.safetensors; one model/vae/diffusion_pytorch_model.safetensors $B/vae/diffusion_pytorch_model.fp16.safetensors; one model/unet/diffusion_pytorch_model.safetensors $B/unet/diffusion_pytorch_model.fp16.safetensors
one lora/pytorch_lora_weights.safetensors https://huggingface.co/latent-consistency/lcm-lora-sdv1-5/resolve/main/pytorch_lora_weights.safetensors
./env/bin/python -I -c 'import torch,diffusers,transformers,peft;print("ready",torch.__version__,diffusers.__version__)'
