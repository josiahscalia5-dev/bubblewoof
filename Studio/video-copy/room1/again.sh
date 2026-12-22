#!/bin/bash
# again.sh : Room 1's working pictures back on a new machine (step 1 of part B in NOW.md): up/ and matte/ from older commits, un/ from the game's film, ext/ and cw/ by unpack2.py, copies ext_film/ cw_film/ for pics2.py
S=/tmp/claude-0/s/518830892029/scratchpad; R=/home/user/bubblewoof; T=$S/oldstock; P=Studio/video-copy/stock; mkdir -p $T/$P $S/r1/un; cd $R || exit 1
for c in 56c6075 e7cab19; do git cat-file -e $c^{commit} 2>/dev/null || git fetch -q --unshallow origin 2>/dev/null || git fetch -q origin claude/exciting-einstein-2vx787; done
for p in 56c6075:r1-up.film 56c6075:r1-up.mkv.00 e7cab19:r1-matte.box e7cab19:r1-matte.tar.00; do git show ${p%%:*}:$P/${p#*:} > $T/$P/${p#*:} || { echo "missing $p"; exit 1; }; done
cd $S; REPO=$T bash stock.sh back; cd r1
[ "$(ls un | wc -l)" -ge 319 ] || ffmpeg -nostdin -v error -y -i $R/Game/web/art/tunnel.mp4 -vf "scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp" -fps_mode passthrough -pix_fmt rgb24 -start_number 12 un/%03d.png
for i in 0 1 2 3; do python3 -I unpack2.py $i 4 12 331 > logs/unpack2_$i.txt 2>&1 & done; wait
[ -d ext_film ] || cp -r ext ext_film; [ -d cw_film ] || cp -r cw cw_film
echo "Room 1: up $(ls up | wc -l) (331), un $(ls un | wc -l) (319), ext $(ls ext | wc -l), cw $(ls cw | wc -l) (638)"
