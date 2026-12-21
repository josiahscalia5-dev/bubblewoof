#!/usr/bin/env bash
# Both continuous versions use one uninterrupted stereo performance.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
studio="$root/work"
out="${1:-$studio}"
mkdir -p "$studio/even" "$out"
export OUTPUT="$(cd "$out" && pwd)"
out="$OUTPUT"
cd "$studio/Rooms"
# The rooms may have been rendered in any order. Always use a full minute
# of sound from the complete, verified event log.
TAKE="$PWD" FORMAT=png LOG_ONLY=no ROOM_COUNT=4 MIX_OUT="$PWD/game.f32le" node "$root/tests/mix.cjs"
test "$(stat -c %s game.f32le)" -eq 23040000
python3 - <<'PY'
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
import json,os
probes=Path('../even')
for i in range(3600):
  base=Path(f'{i:04d}')
  a=json.loads(base.with_suffix('.json').read_text())
  assert a['stage']==i//900 and a['frame']==i
  if i%2==0:
    dst=probes/f'{i//2:04d}.png'
    src=base.with_suffix('.png').resolve()
    if not dst.is_symlink():dst.symlink_to(src)
    assert dst.resolve()==src and src.is_file()
folder=Path(os.environ['OUTPUT'])
bundle=folder/'Bubble-Wash-Recordings.zip.part'
names=['Wash','Rinse','Spin','Done']
with ZipFile(bundle,'w',ZIP_STORED) as z:
  for i,name in enumerate(names):
    z.write(folder/(name+'.mp4'),f'{i+1:02d} {name}.mp4')
with ZipFile(bundle) as z:
  assert z.testzip() is None
  for entry,name in zip(z.namelist(),names): assert z.read(entry)==(folder/(name+'.mp4')).read_bytes()
print('Checked all four files in the collection.',bundle.stat().st_size,flush=True)
bundle.replace(folder/'Bubble-Wash-Recordings.zip')
PY
# Reuse the four encoded video tracks without a second compression pass.
# Strip each short AAC track first so encoder delay cannot shift a cut.
join="$studio/assembly"
mkdir -p "$join" "$out/compact"
printf 'ffconcat version 1.0\n' > "$join/video.ffconcat"
for room in Wash Rinse Spin Done; do
  ffmpeg -nostdin -v error -y -i "$out/$room.mp4" -an -map 0:v:0 -c:v copy "$join/$room.mp4"
  printf 'file %s.mp4\nduration 15.000000\n' "$room" >> "$join/video.ffconcat"
done
ffmpeg -nostdin -v error -y -f concat -safe 1 -i "$join/video.ffconcat" \
  -f f32le -ar 48000 -ac 2 -i game.f32le -map 0:v:0 -map 1:a:0 -t 60 -c:v copy \
  -af 'afade=in:d=0.023,afade=out:st=59.91:d=0.09' -c:a aac -b:a 192k -ar 48000 \
  -metadata title="Bubble Wash Kingdom • All four rooms in HD" -movflags +faststart "$out/Full-HD.part.mp4"
node "$root/tests/check-video.cjs" "$out/Full-HD.part.mp4" hd
mv "$out/Full-HD.part.mp4" "$out/Full-HD.mp4"
video=(-vf 'scale=540:960:in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709' \
  -c:v libx264 -threads 4 -preset slow -b:v 1980k -maxrate 3000k -bufsize 4800k -g 90 -profile:v high -level:v 3.1 \
  -force_key_frames 0,15,30,45 -flags +cgop \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -passlogfile "$studio/short")
source=(-nostdin -v warning -y -threads 2 -framerate 30 -start_number 0 -i "$studio/even/%04d.png")
ffmpeg "${source[@]}" -map 0:v:0 -t 60 "${video[@]}" -pass 1 -an -f null /dev/null
echo "Finished bitrate analysis"
ffmpeg "${source[@]}" -f f32le -ar 48000 -ac 2 -i game.f32le -map 0:v:0 -map 1:a:0 -t 60 \
  "${video[@]}" -pass 2 -af 'afade=in:d=0.023,afade=out:st=59.91:d=0.09' -c:a aac -b:a 144k -ar 48000 \
  -metadata title="Bubble Wash Kingdom • All four rooms" -movflags +faststart "$out/Full.part.mp4"
node "$root/tests/check-video.cjs" "$out/Full.part.mp4" full
mv "$out/Full.part.mp4" "$out/Full.mp4"
ls -lh "$out/Full.mp4"
# Cut on the forced keyframes. A little audio taper lets each short clip
# play once, without a click or a gap at either end.
offset=0
for room in Wash Rinse Spin Done; do
  ffmpeg -nostdin -v error -y -ss "$offset" -i "$out/Full.mp4" -an -map 0:v:0 \
    -c:v copy -frames:v 450 "$join/$room-small.mp4"
  ffmpeg -nostdin -v error -y -i "$join/$room-small.mp4" -f f32le -ar 48000 -ac 2 \
    -ss "$offset" -i game.f32le -map 0:v:0 -map 1:a:0 -t 15 -c:v copy \
    -af 'afade=in:d=0.023,afade=out:st=14.90:d=0.10' -c:a aac -b:a 144k -ar 48000 \
    -metadata title="Bubble Wash Kingdom • $room" -movflags +faststart "$out/compact/$room.part.mp4"
  node "$root/tests/check-video.cjs" "$out/compact/$room.part.mp4" small
  mv "$out/compact/$room.part.mp4" "$out/compact/$room.mp4"
  offset=$((offset+15))
done
node "$root/tests/check-set.cjs" "$out" "$studio/Rooms/game.f32le"
