# all.sh : everything in one go, about 25 minutes: loads the phone if it is missing, starts a fresh one, installs the game, plays the ride and takes pictures. Log: all.log, emu.log
E=/tmp/claude-0/s/336304574931/scratchpad/bw/bw/phone; A="/opt/android-sdk/platform-tools/adb -s emulator-5554"; cd $E; [ -x sdk/emulator/emulator ] || bash get.sh
pkill -f qemu-system; sleep 3; rm -f avd/test.avd/*.lock; WIPE=1 nohup bash start.sh swangle > emu.log 2>&1 &
sleep 30; cd $E; { bash first.sh; bash look.sh; bash ready.sh; node ride.cjs 90 2 one; } 2>&1 | tee all.log
