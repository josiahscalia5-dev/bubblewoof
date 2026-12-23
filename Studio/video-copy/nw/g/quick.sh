#!/bin/bash
# quick.sh : a tiny film (webm) that carries the ride's numbers: the browser tests take the pictures from pk/ and only need the numbers and a film that opens
cd /tmp/claude-0/s/518830892029/scratchpad/nw || exit 1
python3 - <<'PY'
import json
h="BWROOM"+json.dumps(json.load(open("g/info.json")),separators=(",",":"))+"BWROOM"
open("g/quick.txt","w").write(";FFMETADATA1\ncomment="+h.replace("\\","\\\\").replace("=","\\=").replace(";","\\;").replace("#","\\#")+"\n")
PY
ffmpeg -v error -y -f lavfi -i color=c=black:s=320x180:r=30 -f lavfi -i anullsrc=r=48000:cl=stereo -i g/quick.txt -map 0:v -map 1:a -map_metadata 2 -t 18.7667 -c:v libvpx-vp9 -deadline realtime -cpu-used 8 -b:v 20k -c:a libopus -b:a 24k g/quick.webm && ls -la g/quick.webm | awk '{print $5}'
