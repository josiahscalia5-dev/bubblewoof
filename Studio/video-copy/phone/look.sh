# look.sh : builds a copy of the app that can be looked into (see.cjs) and that writes down every file it is asked for, and installs it. Never give this copy to anybody.
set -e; E=/tmp/claude-0/s/058206007938/scratchpad/bw/bw/phone; G=/home/user/bubblewoof/Game; A="/opt/android-sdk/platform-tools/adb -s emulator-5554"; rm -rf $E/app; mkdir -p $E/app; cp -r $G/app $G/scripts $G/web $E/app/
python3 - $E/app/app/src/main/java/com/bubblewashkingdom/ride/KingdomActivity.java <<'PY'
import sys;p=sys.argv[1];s=open(p).read()
for a,b in (("        page = new WebView(this);\n","        WebView.setWebContentsDebuggingEnabled(true);\n        page = new WebView(this);\n"),("                if (!address.startsWith(ORIGIN)) return missing();\n","                android.util.Log.i(\"BubbleWash\",\"asked: \"+address+\" \"+req.getRequestHeaders().get(\"Range\"));\n                if (!address.startsWith(ORIGIN)) return missing();\n")):
    assert s.count(a)==1;s=s.replace(a,b)
open(p,'w').write(s)
PY
(cd $E/app && ANDROID_SDK_ROOT=/opt/android-sdk bash scripts/build-android.sh $E/look.apk | tail -1)
$A push $E/look.apk /data/local/tmp/look.apk | tail -1; $A shell 'pm uninstall com.bubblewashkingdom.ride; pm install -g /data/local/tmp/look.apk'      # this copy has another test key each time
