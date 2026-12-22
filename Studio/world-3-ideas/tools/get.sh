#!/bin/bash
# model files, checked by size
P="$1"; cd "$P/models"
B=https://huggingface.co/black-forest-labs/FLUX.2-klein-4B/resolve/main
get(){ mkdir -p "$(dirname "$2")"; [ -s "$2" ] || curl -sSfL --retry 4 --retry-delay 3 -o "$2.part" "$1" && { [ -s "$2" ] || mv "$2.part" "$2"; }; }
for f in model_index.json scheduler/scheduler_config.json transformer/config.json vae/config.json text_encoder/config.json text_encoder/generation_config.json text_encoder/model.safetensors.index.json tokenizer/tokenizer.json tokenizer/tokenizer_config.json tokenizer/vocab.json tokenizer/merges.txt tokenizer/special_tokens_map.json tokenizer/added_tokens.json tokenizer/chat_template.jinja; do get $B/$f klein/$f 2>/dev/null || echo "none: $f"; done
get $B/vae/diffusion_pytorch_model.safetensors klein/vae/diffusion_pytorch_model.safetensors &
get $B/text_encoder/model-00001-of-00002.safetensors klein/text_encoder/model-00001-of-00002.safetensors &
get $B/text_encoder/model-00002-of-00002.safetensors klein/text_encoder/model-00002-of-00002.safetensors &
get https://huggingface.co/unsloth/FLUX.2-klein-4B-GGUF/resolve/main/flux-2-klein-4b-Q8_0.gguf klein-Q8_0.gguf &
wait; ls -la klein klein/* klein-Q8_0.gguf; echo DOWNLOADED
