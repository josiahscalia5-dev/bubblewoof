#!/usr/bin/env bash
# Run after capture, or set FOLLOW_CAPTURE=yes during a fresh capture with a replay log.
set -euo pipefail
studio="$(cd "$(dirname "$0")/.." && pwd)"
export TAKE="$studio/work/Rooms"
export FORMAT=png
export ROOM_COUNT="${1:?Supply the room number (1 through 4)}"
[[ "$ROOM_COUNT" =~ ^[1-4]$ ]]
names=(Intro Wash Rinse Spin Done)
name="${names[$ROOM_COUNT]}"
out="${2:-$studio/work/$name.mp4}"
mkdir -p "$(dirname "$out")"
start=$(( (ROOM_COUNT-1)*900 ))
offset=$(( (ROOM_COUNT-1)*15 ))
export MIX_OUT="$TAKE/$name.f32le"
if [[ "${FOLLOW_CAPTURE:-no}" == yes ]]; then
  LOG_ONLY=yes node "$studio/tests/mix.cjs"
  input=(-f image2pipe -framerate 60 -c:v png -i pipe:0)
  send_frames() { node "$studio/tests/pipe-room.cjs"; }
else
  LOG_ONLY=no node "$studio/tests/mix.cjs"
  input=(-framerate 60 -start_number "$start" -i "$TAKE/%04d.png")
  send_frames() { true; }
fi
tmp="$out.part.mp4"
send_frames | ffmpeg -nostdin -v error -y -threads 2 "${input[@]}" \
  -f f32le -ar 48000 -ac 2 -ss "$offset" -i "$MIX_OUT" -map 0:v:0 -map 1:a:0 -t 15 \
  -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709' \
  -c:v libx264 -threads 3 -preset slow -g 120 -crf 17 -maxrate 11100k -bufsize 13400k \
  -profile:v high -level:v 3.2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -af 'afade=in:d=0.023,afade=out:st=14.90:d=0.10' -c:a aac -b:a 192k -ar 48000 \
  -metadata title="Bubble Wash Kingdom • $name" -movflags +faststart "$tmp"
if [[ -f "$TAKE/events.jsonl" ]] && [[ "$(wc -l < "$TAKE/events.jsonl")" -eq 3600 ]]; then
  python3 "$studio/tests/check-capture.py" "$ROOM_COUNT"
fi
node "$studio/tests/check-video.cjs" "$tmp"
mv "$tmp" "$out"
