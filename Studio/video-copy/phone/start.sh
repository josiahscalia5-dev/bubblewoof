# start.sh [swiftshader|swangle] [soft] : runs the simulated phone (leave it in the background). Without hardware help it is slow: 5 to 12 minutes until Android is up.
# "swiftshader" (best): start screen, water, camera turn, Room 1 run, but the whole emulator stops (exit 139) as soon as the second big film opens beside the first: ride.cjs one.
# WIPE=1 : begins with a fresh phone (needed when it does not start any more after a crash); then first.sh and look.sh are needed again.
# "swangle" draws in another way, much slower, and the lock screen stays in front. "soft": without the emulator's own video part, far too slow for these films.
E=/tmp/claude-0/s/518830892029/scratchpad/phone
export ANDROID_SDK_ROOT=$E/sdk ANDROID_HOME=$E/sdk ANDROID_AVD_HOME=$E/avd ANDROID_EMULATOR_HOME=$E/home ANDROID_USER_HOME=$E/home HOME=$E/home ANDROID_I_WANT_MY_TCG=yes
mkdir -p $E/sdk/platforms $E/home; [ -e $E/sdk/platform-tools ] || ln -s /opt/android-sdk/platform-tools $E/sdk/platform-tools
exec nice $E/sdk/emulator/emulator -avd test -no-window -no-audio -no-snapshot -no-boot-anim -accel off -gpu ${1:-swiftshader} -cores 4 -memory 4096 -no-metrics ${WIPE:+-wipe-data} $([ "${2:-}" = soft ] && echo -feature -HardwareDecoder)
