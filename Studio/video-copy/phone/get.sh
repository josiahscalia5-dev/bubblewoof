# get.sh : loads Google's Android emulator and an Android 14 image and makes the simulated phone "test" (360 x 780). Free, about 5 GB unpacked, 2 minutes.
set -e; E=/tmp/claude-0/s/336304574931/scratchpad/bw/bw/phone; mkdir -p $E; cd $E
curl -sS -f --retry 3 -o emulator.zip https://dl.google.com/android/repository/emulator-linux_x64-16970787.zip &
curl -sS -f --retry 3 -o img34.zip https://dl.google.com/android/repository/sys-img/android/x86_64-34_r04.zip &
wait
mkdir -p sdk/system-images/android-34/default avd/test.avd home; (cd sdk && unzip -q ../emulator.zip); (cd sdk/system-images/android-34/default && unzip -q ../../../../img34.zip); rm -f emulator.zip img34.zip
printf 'avd.ini.encoding=UTF-8\npath=%s/avd/test.avd\ntarget=android-34\n' $E > avd/test.ini
cat > avd/test.avd/config.ini <<'INI'
AvdId = test
PlayStore.enabled = false
abi.type = x86_64
avd.ini.displayname = test
avd.ini.encoding = UTF-8
disk.dataPartition.size = 6442450944
hw.accelerometer = no
hw.audioInput = no
hw.battery = yes
hw.camera.back = none
hw.camera.front = none
hw.cpu.arch = x86_64
hw.cpu.ncore = 4
hw.gps = no
hw.gpu.enabled = yes
hw.gpu.mode = swiftshader_indirect
hw.initialOrientation = portrait
hw.keyboard = yes
hw.lcd.density = 160
hw.lcd.height = 780
hw.lcd.width = 360
hw.mainKeys = no
hw.ramSize = 4096
hw.sdCard = no
image.sysdir.1 = system-images/android-34/default/x86_64/
tag.display = Default Android System Image
tag.id = default
vm.heapSize = 256
INI
echo "ready. Next: start.sh (in the background), then first.sh"
