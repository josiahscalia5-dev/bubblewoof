# ear.sh [milliseconds] command... : runs a command with a pretended loudspeaker (needs: apt-get install pulseaudio pulseaudio-utils). A phone's loudspeaker is about 200 ms behind.
# What it plays can be recorded meanwhile: parec -d ear.monitor --file-format=wav out.wav
export XDG_RUNTIME_DIR=/tmp/claude-0/s/058206007938/scratchpad/bw/bw/pulse HOME=/tmp/claude-0/s/058206007938/scratchpad/bw/bw/pulse PULSE_LATENCY_MSEC=${1:-200};shift
mkdir -p "$HOME"; pactl info >/dev/null 2>&1 || { pulseaudio -n -D --exit-idle-time=-1 --log-target=file:$HOME/log -L "module-native-protocol-unix" -L "module-null-sink sink_name=ear rate=48000" >/dev/null 2>&1; sleep 1; }
pactl info >/dev/null 2>&1 || { echo "no loudspeaker"; exit 1; }
exec "$@"
