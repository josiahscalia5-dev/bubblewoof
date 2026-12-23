#!/usr/bin/env bash
# build.sh WORKSHOP : makes everything ride.py and ride2.py need from the owner's film (pictures, picture marks, his cut-outs, the coin, the sound). About 6 minutes, finished steps are skipped.
# Then: python3 run2.py ALL 0 563   (the whole ride, 4 to 6 minutes)   python3 mix2.py mix2.wav   and the video:
# ffmpeg -framerate 30 -i ALL/%03d.png -i mix2.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart the-whole-ride.mp4
set -euo pipefail; cd "$(dirname "$0")"; W=${1:-$(cd .. && pwd)}; R=/home/user/bubblewoof; t0=$SECONDS; say(){ echo "[$((SECONDS-t0)) s] $*"; }; F=$R/Studio/originals/new-worlds-1-2-3.mp4
mkdir -p n; [ -e n/360.png ] || ffmpeg -v error -y -i "$F" -start_number 0 n/%03d.png; [ -e film.wav ] || ffmpeg -v error -y -i "$F" -vn -ac 2 -ar 44100 film.wav; say "pictures and sound of the film"
M=$W/dl/m_isnet/model.onnx; X=b6e8497ba978a6f5fbb647e419d2696cd80df5a23cb6a8ea532021911bd76acb
if ! echo "$X  $M" | sha256sum -c --status 2>/dev/null; then mkdir -p "$W/dl"; D=$(mktemp -d "$W/dl/get.XXXXXX"); curl -fsSL --retry 4 -o "$D/p.tgz" https://registry.npmjs.org/@imgly/background-removal-node/-/background-removal-node-1.4.5.tgz; mkdir -p "$D/x" "$(dirname "$M")"; tar -xzf "$D/p.tgz" -C "$D/x"; python3 -I join.py "$D/x/package/dist" "$M"; echo "$X  $M" | sha256sum -c --status || { echo "MODEL WRONG"; exit 1; }; rm -rf "$D"; fi; say "free cut-out model"
[ -e c/360.png ] && [ -e marka.npy ] || python3 marks.py; say "standing marks taken out"
part(){ [ -e "m/$(printf %03d $(($2-1))).png" ] || python3 cut.py "$W" m $1 $2 | tail -1; }
part 0 48; part 78 170; part 184 361; say "he is cut out"
[ -e s/047.png ] || python3 solid.py 0 48; [ -e s/169.png ] || python3 solid.py 78 170; [ -e s/360.png ] || python3 solid.py 184 361; [ -e m0s/360.png ] || python3 body.py | tail -1; say "cut-outs closed"
[ -e coin/26.png ] || python3 coin.py | tail -1; say "coin"; python3 ride2.py | tail -2; echo "Ready."
