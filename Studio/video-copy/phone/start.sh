# start.sh [soft] : runs the simulated phone (leave it in the background). Without hardware help it is very slow: 5 to 12 minutes until Android is up.
# "soft": without the emulator's own video part. That part stopped the whole emulator (exit 139) twice when the second big film was opened; without it Android itself decodes, slower.
E=/tmp/claude-0/s/518830892029/scratchpad/phone
export ANDROID_SDK_ROOT=$E/sdk ANDROID_HOME=$E/sdk ANDROID_AVD_HOME=$E/avd ANDROID_EMULATOR_HOME=$E/home ANDROID_USER_HOME=$E/home HOME=$E/home ANDROID_I_WANT_MY_TCG=yes
mkdir -p $E/sdk/platforms $E/home; [ -e $E/sdk/platform-tools ] || ln -s /opt/android-sdk/platform-tools $E/sdk/platform-tools
exec nice $E/sdk/emulator/emulator -avd test -no-window -no-audio -no-snapshot -no-boot-anim -accel off -gpu swiftshader_indirect -cores 4 -memory 4096 -no-metrics $([ "${1:-}" = soft ] && echo -feature -HardwareDecoder)
