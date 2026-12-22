#!/bin/bash
# ref.sh : the owner's approved video (22 Dec) as pictures: full/ = pictures 0..159 in full size (start of Room 1), hd/ = all 678 in 720x1280, orig1/ orig2/ = the two old films
D=/tmp/claude-0/s/518830892029/scratchpad/ref; R=/home/user/bubblewoof/Studio/originals; mkdir -p $D/full $D/hd $D/orig1 $D/orig2; cp -n $R/approved-gameplay-clean-run.mp4 $D/ref.mp4
C="scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24"
ffmpeg -v error -y -i $D/ref.mp4 -vf "select=lt(n\,160),$C" -vsync 0 -start_number 0 $D/full/%04d.png &
ffmpeg -v error -y -i $D/ref.mp4 -vf "scale=720:1280:flags=area:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24" -vsync 0 -q:v 2 -start_number 0 $D/hd/%04d.jpg &
ffmpeg -v error -y -i $R/room1-rainbow-tunnel.mp4 -vsync 0 -start_number 0 $D/orig1/%04d.png &
ffmpeg -v error -y -i $R/room2-laundry-tube.mp4 -vsync 0 -start_number 0 $D/orig2/%04d.png & wait; ls $D/full | wc -l; ls $D/hd | wc -l
