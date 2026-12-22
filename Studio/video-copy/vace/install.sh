#!/bin/bash
# install.sh : everything for the free film painter: Wan2.1-VACE-1.3B (Alibaba, Apache-2.0) + Self-Forcing (Apache-2.0, 4 steps instead of 50), python in ../sd/env. 25 GB, 10 to 15 minutes. Can be run again, goes on where it stopped.
# Makes m/fast.safetensors (merge.py) and, if the repository does not have it already, words.pt (words.py, needs the 11 GB language model and 12 GB of memory: only when words.py was changed). Then: nohup ../sd/env/bin/python -I serve.py 4 > serve.log 2>&1 &
cd "$(dirname "$0")"; mkdir -p m/{transformer,vae,text_encoder,tokenizer} lora ../sd logs; t0=$SECONDS; say(){ echo "[$((SECONDS-t0)) s] $*"; }
one(){ [ -s "$1" ] && return 0; for i in 1 2 3 4 5 6 7 8 9 10; do curl -fsSL -C - -o "$1.part" "$2" && { mv "$1.part" "$1"; say "got $1 $(du -h "$1" | cut -f1)"; return 0; }; sleep $((i*6)); done; say "MISSING $1"; return 1; }
B=https://huggingface.co/Wan-AI/Wan2.1-VACE-1.3B-diffusers/resolve/main
( cd ../sd; [ -x env/bin/python ] || python3 -m venv env; ./env/bin/python -I -c 'import torch,diffusers,transformers,sentencepiece,ftfy' 2>/dev/null || { ./env/bin/pip install -q --disable-pip-version-check torch --index-url https://download.pytorch.org/whl/cpu && ./env/bin/pip install -q --disable-pip-version-check diffusers transformers safetensors accelerate peft opencv-python-headless ftfy sentencepiece; }; ./env/bin/python -I -c 'import torch,diffusers;print("python of the painter ready",torch.__version__,diffusers.__version__)' ) 2>&1 | tail -3 &
( for f in transformer/config.json transformer/diffusion_pytorch_model.safetensors.index.json vae/config.json; do one m/$f $B/$f; sleep 1; done; one m/vae/diffusion_pytorch_model.safetensors $B/vae/diffusion_pytorch_model.safetensors
  one lora/self_forcing_dmd.pt https://huggingface.co/gdhe17/Self-Forcing/resolve/main/checkpoints/self_forcing_dmd.pt ) &
( sleep 4; for i in 1 2; do one m/transformer/diffusion_pytorch_model-0000$i-of-00002.safetensors $B/transformer/diffusion_pytorch_model-0000$i-of-00002.safetensors; done ) &
[ -s words.pt ] || ( sleep 7; for f in text_encoder/config.json text_encoder/model.safetensors.index.json tokenizer/tokenizer.json tokenizer/tokenizer_config.json tokenizer/special_tokens_map.json tokenizer/spiece.model; do one m/$f $B/$f; sleep 1; done; for i in 1 2 3; do one m/text_encoder/model-0000$i-of-00003.safetensors $B/text_encoder/model-0000$i-of-00003.safetensors; done ) &
wait; say "all files are there"
[ -s m/fast.safetensors ] || { ../sd/env/bin/python -I merge.py > logs/merge.txt 2>&1 && say "merged: $(tail -1 logs/merge.txt)" || say "MERGE FAILED: $(tail -2 logs/merge.txt)"; }
[ -s words.pt ] || { ../sd/env/bin/python -I words.py > logs/words.txt 2>&1 && say "words: $(tail -1 logs/words.txt)" || say "WORDS FAILED: $(tail -2 logs/words.txt)"; }
[ -s m/fast.safetensors ] && [ -s words.pt ] && say "painter ready"
