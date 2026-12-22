# unpack.sh room.mp4 folder : the pictures a phone would see, as files for the frame-by-frame player (three parts side by side)
mkdir -p $2; rm -f $2/*.jpg
for i in 0 1 2; do ffmpeg -v error -y -ss $((i*5)) -i $1 -frames:v $((i==2?121:120)) -fps_mode passthrough -vf "scale=in_color_matrix=bt709:out_color_matrix=bt601:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,format=yuvj444p" -q:v 1 -start_number $((i*120)) $2/%03d.jpg & done; wait; ls $2 | wc -l
