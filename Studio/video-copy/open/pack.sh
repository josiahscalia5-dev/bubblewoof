#!/bin/bash
# pack.sh : film/0001..0170.png + sound -> Game/web/art/whirlpool.mp4 (480x848, 170 pictures, 7.08 s), and the copies the test programs use (cut/whirlpool.webm, cut/mv/whirlpool/*.jpg)
# Before it: whirl/cut.py 2 109 116 1 (he cut out), open/plate.py 0 1 (the wall without him), open/join.py
W=/tmp/claude-0/s/336304574931/scratchpad/bw/bw; G=/home/user/bubblewoof/Game/web/art/whirlpool.mp4; cd $W/open || exit 1; N=$(ls film/*.png | wc -l)
[ "$N" -ge 170 ] || { echo "pictures missing"; exit 1; }
python3 -I sound.py join.wav
I=(-framerate 24 -start_number 1 -i film/%04d.png -i join.wav -frames:v $N); V=scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p; C=(-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709)
( ffmpeg -nostdin -v error -y "${I[@]}" -vf $V -c:v libx264 -preset veryslow -crf ${CRF:-14} -profile:v high -level 4.0 -g 24 -bf 0 "${C[@]}" -video_track_timescale 12288 -c:a aac -b:a 160k -movflags +faststart w.new.mp4 && mv w.new.mp4 $G ) &
( ffmpeg -nostdin -v error -y "${I[@]}" -vf $V -c:v libvpx-vp9 -crf 18 -b:v 0 -row-mt 1 -cpu-used 5 "${C[@]}" -c:a libopus -b:a 160k w.new.webm && mv w.new.webm $W/cut/whirlpool.webm ) &
wait; mkdir -p $W/cut/mv/whirlpool $W/r2/stage/aud; rm -f $W/cut/mv/whirlpool/*.jpg; ffmpeg -nostdin -v error -y -i $G -q:v 1 $W/cut/mv/whirlpool/%04d.jpg; cp join.wav $W/r2/stage/aud/whirlpool.wav
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,color_space -of csv=p=0 $G; ls -la $G | awk '{print $5}'; ls $W/cut/mv/whirlpool | wc -l
