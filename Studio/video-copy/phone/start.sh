# start.sh [swangle|swiftshader] [soft] : runs the simulated phone (leave it in the background). Without hardware help it is slow: 5 to 12 minutes until Android is up.
# "swangle" (best): the whole ride runs from start to end, about ten times slower than real.
# WIPE=1 : begins with a fresh phone (needed when it does not start any more after a crash); then first.sh and look.sh are needed again.
# "swiftshader": start screen, water, camera turn, then the whole emulator stops (exit 139) as soon as the big film is drawn. "soft": without the emulator's own video part, far too slow for these films.
E=/tmp/claude-0/s/336304574931/scratchpad/bw/bw/phone
export ANDROID_SDK_ROOT=$E/sdk ANDROID_HOME=$E/sdk ANDROID_AVD_HOME=$E/avd ANDROID_EMULATOR_HOME=$E/home ANDROID_USER_HOME=$E/home HOME=$E/home ANDROID_I_WANT_MY_TCG=yes
mkdir -p $E/sdk/platforms $E/home; [ -e $E/sdk/platform-tools ] || ln -s /opt/android-sdk/platform-tools $E/sdk/platform-tools
exec nice $E/sdk/emulator/emulator -avd test -no-window -no-audio -no-snapshot -no-boot-anim -accel off -gpu ${1:-swangle} -cores 4 -memory 4096 -no-metrics ${WIPE:+-wipe-data} $([ "${2:-}" = soft ] && echo -feature -HardwareDecoder)
