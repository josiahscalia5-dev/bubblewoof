# start.sh [swangle|swiftshader] [soft] : runs the simulated phone (leave it in the background). Without hardware help it is slow: 5 to 12 minutes until Android is up.
# With "swiftshader" (its old way of drawing) the whole emulator stopped three times (exit 139) as soon as the ride was drawn; "swangle" draws like the test browser here does.
# "soft": without the emulator's own video part, Android decodes by itself, far too slowly for these films.
E=/tmp/claude-0/s/518830892029/scratchpad/phone
export ANDROID_SDK_ROOT=$E/sdk ANDROID_HOME=$E/sdk ANDROID_AVD_HOME=$E/avd ANDROID_EMULATOR_HOME=$E/home ANDROID_USER_HOME=$E/home HOME=$E/home ANDROID_I_WANT_MY_TCG=yes
mkdir -p $E/sdk/platforms $E/home; [ -e $E/sdk/platform-tools ] || ln -s /opt/android-sdk/platform-tools $E/sdk/platform-tools
exec nice $E/sdk/emulator/emulator -avd test -no-window -no-audio -no-snapshot -no-boot-anim -accel off -gpu ${1:-swangle} -cores 4 -memory 4096 -no-metrics $([ "${2:-}" = soft ] && echo -feature -HardwareDecoder)
