#!/bin/bash
# pack.sh [landing] [whirlpool] : tall/film/0001..0398.png -> Game/web/art/landing.mp4 (pictures 1..228, the girl's own sound untouched) and whirlpool.mp4 (229..398, sound open/join.wav), 720x1680 = film x 0..480, y -104..1016,
#   and the copies the test programs use (cut/*.webm, cut/mv/*/*.jpg, r2/stage/aud/whirlpool.wav). The girl's sound comes from the film in the repository before (git show HEAD~:...), copied, never coded twice.
W=/tmp/claude-0/s/518830892029/scratchpad; A=/home/user/bubblewoof/Game/web/art; cd $W/tall || exit 1; [ "$(ls film/*.png | grep -v tmp | wc -l)" -ge 398 ] || { echo "pictures missing"; exit 1; }
V=scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p; C=(-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709)
[ -s land.m4a ] || ffmpeg -nostdin -v error -y -i $A/landing.mp4 -vn -c:a copy land.m4a
[ -s ../open/join.wav ] || ( cd ../open && python3 -I sound.py join.wav )
one(){ # name first count sound
  local n=$1 a=$2 c=$3 s=$4 k=(-c:a aac -b:a 160k); [ "$s" = land.m4a ] && k=(-c:a copy)
  local I=(-framerate 24 -start_number $a -i film/%04d.png -i $s -frames:v $c)
  ffmpeg -nostdin -v error -y "${I[@]}" -vf $V -c:v libx264 -preset slow -crf ${CRF:-15} -profile:v high -level 4.0 -g 24 -bf 0 "${C[@]}" -video_track_timescale 12288 "${k[@]}" -movflags +faststart $n.new.mp4 && mv $n.new.mp4 $A/$n.mp4
  ffmpeg -nostdin -v error -y -i $A/$n.mp4 -c:v libvpx-vp9 -crf 20 -b:v 0 -row-mt 1 -cpu-used 5 -c:a libopus -b:a 160k $n.new.webm && mv $n.new.webm $W/cut/$n.webm
  mkdir -p $W/cut/mv/$n; rm -f $W/cut/mv/$n/*.jpg; ffmpeg -nostdin -v error -y -i $A/$n.mp4 -q:v 1 $W/cut/mv/$n/%04d.jpg
  ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,color_space -of csv=p=0 $A/$n.mp4; echo "$n $(stat -c %s $A/$n.mp4) bytes, $(ls $W/cut/mv/$n | wc -l) pictures"; }
for n in ${@:-landing whirlpool}; do case $n in landing) one landing 1 228 land.m4a &;; whirlpool) one whirlpool 229 170 ../open/join.wav &;; esac; done; wait
mkdir -p $W/r2/stage/aud; cp ../open/join.wav $W/r2/stage/aud/whirlpool.wav
