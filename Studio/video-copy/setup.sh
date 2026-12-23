#!/usr/bin/env bash
# setup.sh [/absolute/work/folder] : builds the whole workshop again on a new machine, just as the last session left it.
# Without a folder it uses the same path as before, so every tool runs unchanged. About 3 to 5 minutes. It can be run twice.
set -euo pipefail
O=/tmp/claude-0/s/518830892029/scratchpad; W=${1:-$O}; H=$(cd "$(dirname "$0")" && pwd); R=$(cd "$H/../.." && pwd); t0=$SECONDS
say(){ echo "[$((SECONDS-t0)) s] $*"; }
mkdir -p "$W"/{whirl/mat,open/new,open/up,bridge,phone,r1/{n,logs,up,matte,matte_r,mat,pnt,ext,cw,pics,stage},r2/{stage,n,logs},turn/tex,cam/{n,up,mat,fil,ext,out,logs},t2/w,home,cover,cut/mv,apk,dl/m_general}
put(){ [ -d "$H/$1" ] && cp -rp "$H/$1/." "$W/$2/" || true; }
put room r2; put room1 r1; put stage r2/stage; put turn turn; put cam cam; put title cover; put cut cut; put start home; put phone phone; put whirl whirl; put open open; put bridge bridge; put sd sd; put vace vace; put coin coin; put gold gold; put edge edge; put tall tall; put suds suds; put swirl swirl; put enemy enemy; put far far; put nw nw; put models/general dl/m_general; ln -sfn . "$W"/bw      # some tools look for the workshop next to themselves
cp -p "$H"/{save.sh,stock.sh,get-sdk.sh} "$W"/; say "tools copied to $W"
if [ "$W" != "$O" ] || [ "$R" != /home/user/bubblewoof ]; then
  grep -rlIE "$O|/home/user/bubblewoof" "$W" --include='*.py' --include='*.sh' --include='*.cjs' --include='*.js' --include='*.json' --include='*.html' 2>/dev/null | grep -v '/pylib/' | xargs -r sed -i "s|$O|$W|g;s|/home/user/bubblewoof|$R|g"
  sed "s|/home/user/bubblewoof|$R|g" "$H"/save.sh > "$W"/save.sh      # it must keep the usual path (O), or every save writes this machine's folder into the tools
fi
command -v ffmpeg >/dev/null || { apt-get update -qq && apt-get install -y -qq ffmpeg imagemagick >/dev/null; }
command -v montage >/dev/null || apt-get install -y -qq imagemagick >/dev/null || true
[ -d "$W"/pylib/cv2 ] || python3 -m pip install -q --target "$W"/pylib opencv-python-headless onnxruntime numpy; say "picture tools ready"
# the two larger free models (checked by their fingerprints)
model(){ local d=$W/dl/$1; mkdir -p "$d"; echo "$3  $d/model.onnx" | sha256sum -c --status 2>/dev/null || { curl -fsSL --retry 4 -o "$d/model.onnx" "https://huggingface.co/$2" && echo "$3  $d/model.onnx" | sha256sum -c --status || echo "MODEL MISSING: $1 from huggingface.co/$2"; }; }
model m_lite onnx-community/BiRefNet_lite-ONNX/resolve/main/onnx/model.onnx 5600024376f572a557870a5eb0afb1e5961636bef4e1e22132025467d0f03333 &
model m_lama Carve/LaMa-ONNX/resolve/main/lama_fp32.onnx 1faef5301d78db7dda502fe59966957ec4b79dd64e16f03ed96913c7a4eb68d6 &
# the pictures of the owner's videos
[ -e "$W"/r2/n/360.png ] || ffmpeg -v error -y -i "$R"/Studio/originals/room2-laundry-tube.mp4 -start_number 0 "$W"/r2/n/%03d.png &
[ -e "$W"/r1/n/360.png ] || ffmpeg -v error -y -i "$R"/Studio/originals/room1-rainbow-tunnel.mp4 -start_number 0 "$W"/r1/n/%03d.png &
[ -e "$W"/t2/w/0200.png ] || ffmpeg -v error -y -i "$R"/Studio/originals/whirlpool-full.mp4 "$W"/t2/w/%04d.png &
[ -e "$W"/open/new/0121.png ] || ffmpeg -v error -y -i "$R"/Studio/originals/washer-to-new-world.mp4 "$W"/open/new/%04d.png &
wait; say "models and pictures ready"
for g in $(seq 150 241); do [ -e "$W"/cam/n/$g.png ] || cp "$W"/t2/w/0$g.png "$W"/cam/n/$g.png; done      # the whirlpool's own camera move, for cam/
# what the last session had finished already
REPO=$R bash "$W"/stock.sh back; bash "$W"/enemy/install.sh; say "finished steps are back"
# copies of the game's films that the test browser can play, and stills for the picture-by-picture player
A=$R/Game/web/art
for n in landing whirlpool turn; do mkdir -p "$W"/cut/mv/$n; ( [ -e "$W"/cut/mv/$n/0001.jpg ] || ffmpeg -v error -y -i $A/$n.mp4 -q:v 1 "$W"/cut/mv/$n/%04d.jpg; [ -e "$W"/cut/$n.webm ] || ffmpeg -v error -y -i $A/$n.mp4 -c:v libvpx-vp9 -crf 20 -b:v 0 -row-mt 1 -cpu-used 6 -c:a libopus "$W"/cut/$n.webm ) & done; wait
room(){ local n=$1 d=$2; [ -e $A/$n.mp4 ] || return 0; mkdir -p "$W"/$d/stage/sn; ( ls "$W"/$d/stage/sn/*.jpg >/dev/null 2>&1 || ffmpeg -v error -y -i $A/$n.mp4 -fps_mode passthrough -vf "scale=in_color_matrix=bt709:out_color_matrix=bt601:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,format=yuvj444p" -q:v 1 -start_number 0 "$W"/$d/stage/sn/%03d.jpg ) & ( [ -e "$W"/$d/stage/$n.webm ] || ffmpeg -v error -y -i $A/$n.mp4 -c:v libvpx-vp9 -crf 22 -b:v 0 -row-mt 1 -cpu-used 6 -c:a libopus "$W"/$d/stage/$n.webm ) & }
room tube r2; room tunnel r1
# the ride with the three new worlds: its pictures (STILLS=ride=nw/sn), a small copy that the test browser plays in real time, and the tiny film with only its numbers (RIDE=nw/g/quick.webm)
if [ -e $A/ride.mp4 ]; then mkdir -p "$W"/nw/sn "$W"/nw/rec/aud; ( [ -e "$W"/nw/sn/562.jpg ] || ffmpeg -v error -y -i $A/ride.mp4 -fps_mode passthrough -vf "scale=in_color_matrix=bt709:out_color_matrix=bt601:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,format=yuvj444p" -q:v 1 -start_number 0 "$W"/nw/sn/%03d.jpg ) &
  ( [ -e "$W"/nw/ride_s.webm ] || ffmpeg -v error -y -i $A/ride.mp4 -vf scale=960:544 -c:v libvpx-vp9 -crf 30 -b:v 0 -row-mt 1 -cpu-used 8 -deadline realtime -g 60 -c:a libopus -b:a 128k -map_metadata 0 "$W"/nw/ride_s.webm ) & ( [ -e "$W"/nw/g/quick.webm ] || bash "$W"/nw/g/quick.sh >/dev/null ) & wait; fi
mkdir -p "$W"/r2/stage/aud; for n in landing whirlpool turn ride; do [ -e "$W"/r2/stage/aud/$n.wav ] || ffmpeg -v error -y -i $A/$n.mp4 -vn -ac 2 -ar 48000 "$W"/r2/stage/aud/$n.wav & done
wait; ln -sfn sn "$W"/r1/stage/sg; [ -e "$W"/r1/stage/quick.webm ] || ln -sfn tunnel.webm "$W"/r1/stage/quick.webm; say "test copies of the films ready"
say "for the free painter (only when something must be painted anew): cd $W/sd && bash install.sh && nohup ./env/bin/python -I serve.py 4 > serve.log 2>&1 &"
say "for the three new worlds (the whole ride): bash $W/nw/build.sh $W   (about 7 minutes)"
echo "Ready in $W. Read Studio/video-copy/NOW.md and go on there."
