#!/usr/bin/env bash
# Encode a 15 s vertical screen capture with the score of the same run.
# First run W=720 H=1280 FORMAT=png node Studio/tests/take.cjs at the project root.
set -euo pipefail
studio="$(cd "$(dirname "$0")/.." && pwd)"
export TAKE="${TAKE:-$studio/work/Take}"
export FORMAT="${FORMAT:-png}"
out="${1:-$studio/work/Bubble-Wash-Kingdom-15s.mp4}"
mkdir -p "$(dirname "$out")"
node "$studio/tests/mix.cjs"
ext=png
if [[ "$FORMAT" == jpeg ]]; then ext=jpg; fi
rate=(-crf 17 -maxrate 15000k -bufsize 17500k)
if [[ "${COMPACT:-no}" == yes ]]; then
  rate=(-crf 21 -maxrate 4650k -bufsize 4800k)
fi
ffmpeg -nostdin -hide_banner -loglevel warning -stats -y \
  -threads 2 -framerate 60 -start_number 0 -i "$TAKE/%04d.$ext" \
  -f f32le -ar 48000 -ac 2 -i "$TAKE/game.f32le" \
  -map 0:v:0 -map 1:a:0 -t 15 \
  -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709' \
  -c:v libx264 -threads 4 -preset slow -g 120 "${rate[@]}" \
  -profile:v high -level:v 3.2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -af 'afade=t=out:st=14.88:d=0.12' -c:a aac -b:a 192k -ar 48000 \
  -metadata title='Bubble Wash Kingdom' -metadata comment='15 seconds of gameplay' \
  -movflags +faststart "$out"
node "$studio/tests/check-video.cjs" "$out"
