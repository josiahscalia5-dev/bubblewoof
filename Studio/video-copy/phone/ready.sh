# ready.sh : after every start: waits for Android, puts the copy of the web view in place, starts the game and waits for its start screen (about 2 minutes)
E=/tmp/claude-0/s/336304574931/scratchpad/bw/bw/phone; A="/opt/android-sdk/platform-tools/adb -s emulator-5554"
until $A shell getprop sys.boot_completed 2>/dev/null | grep -q 1; do sleep 5; done; echo "$(date -u +%H:%M:%S) Android is up"; $A root | tail -1; sleep 3; $A wait-for-device
$A shell 'am force-stop com.bubblewashkingdom.ride; grep -q webview.apk /proc/1/mounts || mount -o bind /data/local/tmp/webview.apk /product/app/webview/webview.apk; cmd webviewupdate disable-multiprocess; p=$(pidof webview_zygote) && kill $p; logcat -G 4M; logcat -c; locksettings set-disabled true; input keyevent 82; am start -n com.bubblewashkingdom.ride/.KingdomActivity'
for i in $(seq 1 60); do sleep 5; R=$(timeout 60 node $E/see.cjs 'typeof BW!=="undefined"&&BW.app?BW.app.mode:"not yet"' 2>&1 | cut -c1-80); echo "$R" | grep -q '"title"' && break; done; echo "$(date -u +%H:%M:%S) $R"
echo "Next: node ride.cjs 90 2 one; pictures of the screen: adb exec-out screencap -p > x.png; look inside: node see.cjs 'BW.app.mode'; files: node bytes.cjs"
