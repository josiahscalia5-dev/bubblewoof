# ear.sh [pipe bytes] command... : runs a command with a pretended loudspeaker that is late like a phone's (needs: apt-get install pulseaudio pulseaudio-utils).
#  65536 = 0.19 s late (like the owner's phone, together with the player's own share about 0.25 s), 131072 = 0.37 s (wireless headphones), 16384 = 0.05 s
# What was heard: ear.f32 beside the workshop (44100 a second, 2 x float)
D=/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pulse;mkdir -p $D
export XDG_RUNTIME_DIR=$D HOME=$D PULSE_LATENCY_MSEC=40 EARPIPE=${1:-65536};shift
pkill -f "ear.py $D" 2>/dev/null;pkill pulseaudio 2>/dev/null;sleep .3;rm -f $D/ear.fifo
pulseaudio -n -D --exit-idle-time=-1 --log-target=file:$D/log -L "module-native-protocol-unix" -L "module-pipe-sink sink_name=ear file=$D/ear.fifo format=float32le rate=44100 channels=2" >/dev/null 2>&1
for i in 1 2 3 4 5 6 7 8 9 10;do [ -p $D/ear.fifo ] && break;sleep .1;done
python3 "$(dirname "$0")/ear.py" $D/ear.fifo $D/ear.f32 $EARPIPE & E=$!
sleep .3;pactl info >/dev/null 2>&1 || { echo "no loudspeaker"; exit 1; }
"$@";r=$?;kill $E 2>/dev/null;pkill pulseaudio;exit $r
