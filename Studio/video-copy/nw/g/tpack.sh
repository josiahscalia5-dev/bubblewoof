#!/bin/bash
# tpack.sh : the new camera turn: tn/001..027 (as they were, whirlpool numbers 154..180) + tt/out/181..215 + tt/turn.wav -> tt/turn.mp4 (864x1680, 62 pictures, 2.583 s, the last 10 = the ride's beginning, LEAD in story.js) and tt/turn.webm (for the browser tests)
cd /tmp/claude-0/s/518830892029/scratchpad/nw/tt || exit 1; rm -rf seq; mkdir seq
for i in $(seq 1 27); do ln -s ../../tn/$(printf %03d $i).png seq/$(printf %03d $i).png; done; for n in $(seq 181 215); do [ -s out/$n.png ] || { echo "missing $n"; exit 1; }; ln -s ../out/$n.png seq/$(printf %03d $((n-153))).png; done
I=(-framerate 24 -start_number 1 -i seq/%03d.png -i turn.wav -frames:v 62); V=scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p; C=(-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709)
ffmpeg -v error -y "${I[@]}" -vf $V -c:v libx264 -preset veryslow -crf ${CRF:-15} -profile:v high -level 4.0 -g 24 -bf 2 "${C[@]}" -video_track_timescale 12288 -c:a aac -b:a 160k -movflags +faststart turn.mp4 &
ffmpeg -v error -y "${I[@]}" -vf $V -c:v libvpx-vp9 -crf 18 -b:v 0 -row-mt 1 -cpu-used 5 "${C[@]}" -c:a libopus -b:a 160k turn.webm & wait
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,color_space -of csv=p=0 turn.mp4; ls -la turn.mp4 turn.webm | awk '{print $5,$9}'
