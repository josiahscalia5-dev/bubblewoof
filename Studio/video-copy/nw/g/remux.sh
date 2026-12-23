#!/bin/bash
# remux.sh : only the numbers changed (g/info.json): writes them into ride.mp4 and ride.webm without packing the pictures again, and into the tiny g/quick.webm for the tests
cd /tmp/claude-0/s/518830892029/scratchpad/nw || exit 1; bash g/quick.sh > /dev/null
ffmpeg -v error -y -i ride.mp4 -i g/quick.txt -map 0 -map_metadata 1 -c copy -movflags +faststart ride_m.mp4 && mv ride_m.mp4 ride.mp4; [ -s ride.webm ] && ffmpeg -v error -y -i ride.webm -i g/quick.txt -map 0 -map_metadata 1 -c copy ride_m.webm && mv ride_m.webm ride.webm; ls -la ride.mp4 ride.webm | awk '{print $5,$9}'
