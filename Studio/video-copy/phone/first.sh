# first.sh : once, after the first start: makes the simulated phone calm enough to work with, and a copy of its web view that opens pages.
# Its processor miscalculates the checksum the web view's own engine tests at its start, so no page would ever open. The copy steps over that one test
# (6 bytes at libwebviewchromium.so + 0x19133e9; Android 14 "default" image r04, web view 113.0.5672.136). The game itself is not touched.
A="/opt/android-sdk/platform-tools/adb -s emulator-5554"
# While it starts: more patience for the watchdog (else Android ends itself before it is ready) and no Bluetooth. Again after every restart, until it is up.
until timeout 60 $A shell getprop sys.boot_completed 2>/dev/null | grep -q 1; do sleep 4
  [ "$(timeout 60 $A shell settings get global system_server_watchdog_timeout_ms 2>/dev/null | tr -d '\r')" = 900000 ] ||
    timeout 100 $A shell 'settings put global system_server_watchdog_timeout_ms 900000; settings put global bluetooth_on 0; pm disable-user --user 0 com.android.bluetooth; pm disable-user --user 0 com.android.providers.media.module' >/dev/null 2>&1
done; echo "$(date -u +%H:%M:%S) Android is up"; $A root; sleep 3; $A wait-for-device
$A shell 'settings put global system_server_watchdog_timeout_ms 900000; settings put global hide_error_dialogs 1; settings put global verifier_verify_adb_installs 0; settings put secure immersive_mode_confirmations confirmed; settings put system screen_off_timeout 1800000; settings put global bluetooth_on 0
for p in com.android.bluetooth com.android.providers.media.module com.android.traceur com.android.launcher3 com.android.providers.calendar com.android.dialer com.android.messaging com.android.camera2 com.android.calendar com.android.deskclock com.android.music com.android.gallery3d com.android.cellbroadcastreceiver.module com.android.managedprovisioning com.android.printspooler com.android.wallpaper.livepicker; do pm disable-user --user 0 $p; done
cp /product/app/webview/webview.apk /data/local/tmp/webview.apk; printf "\x90\x90\x90\x90\x90\x90" > /data/local/tmp/nop'
O=$((0x6f1b000+0x19133e9)); echo "must be 0f 84: $($A exec-out "dd if=/data/local/tmp/webview.apk bs=1 skip=$O count=6 2>/dev/null" | od -An -tx1)"
$A shell "dd if=/data/local/tmp/nop of=/data/local/tmp/webview.apk bs=1 seek=$O conv=notrunc; chcon u:object_r:system_file:s0 /data/local/tmp/webview.apk; chmod 644 /data/local/tmp/webview.apk; touch -r /product/app/webview/webview.apk /data/local/tmp/webview.apk"
echo "Next: look.sh, then ready.sh"
