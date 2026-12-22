#!/bin/bash
# install.sh : the free video painter Wan2.1-VACE-1.3B (Alibaba, licence Apache-2.0) + Self-Forcing speed-up LoRA (Apache-2.0) + tiny decoder taew2_1 (MIT). About 19 GB. Uses the python of sd/ (../sd/env).
cd "$(dirname "$0")"; mkdir -p m/{transformer,vae,text_encoder,tokenizer} lora
one(){ [ -s "$1" ] && [ ! -e "$1.part" ] && return; for i in 1 2 3 4 5 6 7 8; do curl -fsSL -C - -o "$1.part" "$2" && { mv "$1.part" "$1"; echo "got $1 $(du -h $1 | cut -f1)"; return; }; sleep $((i*6)); done; echo "MISSING $1"; }
B=https://huggingface.co/Wan-AI/Wan2.1-VACE-1.3B-diffusers/resolve/main; K=https://huggingface.co/Kijai/WanVideo_comfy/resolve/main
for f in transformer/config.json transformer/diffusion_pytorch_model.safetensors.index.json vae/config.json text_encoder/config.json text_encoder/model.safetensors.index.json tokenizer/tokenizer.json tokenizer/tokenizer_config.json tokenizer/special_tokens_map.json tokenizer/spiece.model; do one m/$f $B/$f; sleep 1; done
one lora/sf.safetensors $K/LoRAs/Wan2_1_self_forcing_1_3B/Wan2_1_self_forcing_dmd_1_3B_lora_rank_32_fp16.safetensors
one lora/taew2_1.safetensors $K/taew2_1.safetensors
one m/vae/diffusion_pytorch_model.safetensors $B/vae/diffusion_pytorch_model.safetensors
for f in transformer/diffusion_pytorch_model-00001-of-00002.safetensors transformer/diffusion_pytorch_model-00002-of-00002.safetensors text_encoder/model-00001-of-00003.safetensors text_encoder/model-00002-of-00003.safetensors text_encoder/model-00003-of-00003.safetensors; do one m/$f $B/$f; done
../sd/env/bin/pip install -q --disable-pip-version-check ftfy sentencepiece 2>&1 | tail -1; ../sd/env/bin/python -I -c 'import diffusers;from diffusers import WanVACETransformer3DModel,AutoencoderKLWan;print("ready",diffusers.__version__)'
