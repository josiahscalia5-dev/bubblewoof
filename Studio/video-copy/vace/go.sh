#!/bin/bash
# go.sh : starts the film painter (installs it the first time) and paints what is still open in the opening, one piece after the other, about 8 minutes each. Finished pieces are skipped. Start: nohup bash vace/go.sh > vace/go.log 2>&1 &
cd "$(dirname "$0")" || exit 1; bash install.sh; [ -s m/fast.safetensors ] || exit 1
pgrep -f "serve.py 4" >/dev/null || { nohup ../sd/env/bin/python -I serve.py 4 > serve.log 2>&1 & }
[ -s strip/back/0012.png ] || python3 -I back.py 12 49      # look: strip/back012_1.jpg
[ -s strip/back/0001.png ] || python3 -I back.py 1 13       # look: strip/back001_1.jpg
[ -s water/A_1.jpg ] || python3 -I water.py A
[ -s water/B_1.jpg ] || python3 -I water.py B
[ -s strip/blob_1.jpg ] || python3 -I blob.py 1
echo "all pieces painted"
