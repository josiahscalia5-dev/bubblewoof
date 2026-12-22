#!/bin/bash
# look.sh out.jpg width per_row pictures... : makes them (4 at a time) and lays them out as the phone shows them
cd "$(dirname "$0")"; o=$1; w=$2; r=$3; shift 3; for p in 0 1 2 3; do python3 -I swing.py $p 4 "$@" > log$p.txt 2>&1 & done; wait; grep -h "Error" log?.txt | sort | uniq -c
L=""; for n in "$@"; do [ -e out/$n.png ] && L="$L -label $n ( out/$n.png -crop 720x1602+72+33 +repage )"; done; montage $L -tile ${r}x -resize ${w}x -geometry +2+2 -background '#222' -fill white -pointsize 14 -quality 88 $o; identify $o | cut -c1-70
