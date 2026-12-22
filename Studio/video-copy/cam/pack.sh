#!/bin/bash
# pack.sh : out/154..225.png (154..180 cam/comp.py, 181..225 bridge/swing.py) + turn.wav -> Game/web/art/turn.mp4 (864x1680, 72 pictures, 3.0 s; the last 10 = the first 10 of the ride, LEAD in story.js), and the copies the test programs use (cut/turn.webm, cut/mv/turn/*.jpg)
W=/tmp/claude-0/s/336304574931/scratchpad/bw/bw; G=/home/user/bubblewoof/Game/web/art/turn.mp4; cd $W/cam || exit 1
for n in $(seq 181 225); do cp -p ../bridge/out/$n.png out/$n.png || exit 1; done
[ "$(ls out/*.png | wc -l)" -ge 72 ] || { echo "pictures missing"; exit 1; }
I=(-framerate 24 -start_number 154 -i out/%d.png -i turn.wav -frames:v 72); V=scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p; C=(-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709)
( ffmpeg -v error -y "${I[@]}" -vf $V -c:v libx264 -preset veryslow -crf ${CRF:-15} -profile:v high -level 4.0 -g 24 -bf 2 "${C[@]}" -video_track_timescale 12288 -c:a aac -b:a 160k -movflags +faststart turn.new.mp4 && mv turn.new.mp4 $G ) &
( ffmpeg -v error -y "${I[@]}" -vf $V -c:v libvpx-vp9 -crf 18 -b:v 0 -row-mt 1 -cpu-used 5 "${C[@]}" -c:a libopus -b:a 160k turn.new.webm && mv turn.new.webm $W/cut/turn.webm ) &
wait; rm -f $W/cut/mv/turn/*.jpg; ffmpeg -v error -y -i $G -q:v 1 $W/cut/mv/turn/%04d.jpg
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,color_space -of csv=p=0 $G; ls -la $G | awk '{print $5}'; ls $W/cut/mv/turn | wc -l
