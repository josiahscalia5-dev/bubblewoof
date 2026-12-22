#!/usr/bin/env bash
# setup.sh /absolute/work/folder : puts the tools where they can run again on a new machine.
# The tools were written with fixed paths; this copies them and writes the new path into them.
set -euo pipefail
W=${1:?give an absolute work folder}; H=$(cd "$(dirname "$0")" && pwd); O=/tmp/claude-0/s/518830892029/scratchpad
mkdir -p "$W"/r2/stage "$W"/turn "$W"/cover "$W"/cut "$W"/dl/m_general "$W"/apk
cp -r "$H"/room/. "$W"/r2/; cp -r "$H"/stage/. "$W"/r2/stage/; cp -r "$H"/turn/. "$W"/turn/; cp -r "$H"/title/. "$W"/cover/; cp -r "$H"/cut/. "$W"/cut/; cp "$H"/models/general/* "$W"/dl/m_general/; cp "$H"/save.sh "$H"/get-sdk.sh "$W"/
grep -rlI "$O" "$W" --include='*.py' --include='*.sh' --include='*.cjs' --include='*.js' --include='*.json' --include='*.html' | xargs -r sed -i "s|$O|$W|g"
python3 -m pip install -q --target "$W"/pylib opencv-python-headless onnxruntime numpy
mkdir -p "$W"/r2/n; ffmpeg -v error -y -i "$H"/../originals/room2-laundry-tube.mp4 -start_number 0 "$W"/r2/n/%03d.png
echo "Ready in $W. Other models are listed in Studio/video-copy/README.md."
