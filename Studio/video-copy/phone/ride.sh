# ride.sh [pictures] : Quick play on the simulated phone with a few swipes; writes a line about the game and takes a picture every few seconds: ride_01.png ...
E=/tmp/claude-0/s/518830892029/scratchpad/phone; A="/opt/android-sdk/platform-tools/adb -s emulator-5554"; cd $E; rm -f ride_*.png
S='(()=>{const a=BW.app,f=a.film,g=a.g;return a.mode+(a.mode==="clip"?a.reel+" at "+a.video.currentTime.toFixed(2):"")+" | room "+(f.at+1)+" film "+f.films.map(x=>x.v.readyState+"@"+x.v.currentTime.toFixed(2)+(x.held!==null?" held":"")+(x.v.error?" ERROR "+x.v.error.message:"")).join(" ")+" | clock "+g.time.toFixed(2)+" score "+g.score+" x "+g.x.toFixed(0)})()'
$A shell input tap 181 708
for i in $(seq -w 1 ${1:-30}); do
  pgrep -f qemu-system >/dev/null || { echo "the simulated phone has stopped"; exit 1; }
  R=$(timeout 90 node $E/see.cjs "$S" 2>&1 | cut -c1-260); echo "$(date -u +%H:%M:%S) $R"; timeout 120 $A exec-out screencap -p > ride_$i.png
  case $((10#$i%4)) in 1) $A shell input swipe 180 500 250 500 300;; 2) $A shell input swipe 180 500 180 380 200;; 3) $A shell input swipe 180 500 90 500 300;; esac
  echo "$R" | grep -q '^"home' && [ -z "${END:-}" ] && END=$i; [ -n "${END:-}" ] && [ $((10#$i)) -gt $((10#$END+3)) ] && break
done
