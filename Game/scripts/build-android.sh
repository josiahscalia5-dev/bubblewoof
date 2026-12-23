#!/usr/bin/env bash
# Standalone offline APK build. Requires Android SDK 36 (or the tools of Studio/video-copy/get-tools-ubuntu.sh, given by the variables below), a JDK 17+ and zip.
set -euo pipefail
umask 077
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"
sdk="${ANDROID_SDK_ROOT:-${ANDROID_HOME:-$root/../Studio/tools/sdk}}"
tools="$sdk/build-tools/${BUILD_TOOLS:-36.0.0}"
platform="${ANDROID_JAR:-$sdk/platforms/android-36/android.jar}"
aapt2="${AAPT2:-$tools/aapt2}"; zipalign="${ZIPALIGN:-$tools/zipalign}"; d8="${D8_JAR:-$tools/lib/d8.jar}"; signer="${APKSIGNER_JAR:-$tools/lib/apksigner.jar}"
main="$root/app/src/main"
[[ -f "$platform" && -x "$aapt2" ]] || { echo "Set ANDROID_SDK_ROOT to an SDK with platform 36 and build-tools 36.0.0."; exit 1; }
# A framework without the java.* classes (android-all from Maven Central): those come from the JDK then.
if unzip -l "$platform" java/lang/Object.class >/dev/null 2>&1; then boot=(-bootclasspath "$tools/core-lambda-stubs.jar:$platform"); lib=(--lib "$platform")
else boot=(-classpath "$platform"); lib=(--lib "$platform" --lib "${JAVA_HOME:-$(dirname "$(dirname "$(readlink -f "$(command -v java)")")")}"); fi
mkdir -p "$root/build"
work="$(mktemp -d "$root/build/apk.XXXXXXXX")"
out="${1:-$root/build/Bubble-Wash-Kingdom.apk}"
mkdir -p "$work/classes" "$work/dex" "$(dirname "$out")"
extra=()
sources=("$main"/java/com/bubblewashkingdom/ride/*.java)
renderer="${BW_RENDERER:-webview}"
if [[ "$renderer" = native ]];then
  echo "The native edition belongs to the earlier version with four other rooms (branch main)."; exit 1
  bash "$root/native/build.sh" "$root" "$work" "$sdk"
  extra=(--java "$work/javagen" -A "$work/mobile")
  sources=("$root"/native/*.java "$work/javagen/com/bubblewashkingdom/ride/R.java")
elif [[ "$renderer" != webview ]];then
  echo "Use BW_RENDERER=native or BW_RENDERER=webview"; exit 1
fi
"$aapt2" compile --dir "$main/res" -o "$work/resources.zip"
"$aapt2" link -o "$work/app.apk" -I "${FRAMEWORK_APK:-$platform}" --manifest "$main/AndroidManifest.xml" \
  --min-sdk-version 26 --target-sdk-version 36 -A "$root/web" \
  -0 mp4 -0 webp -0 ttf "${extra[@]}" "$work/resources.zip"
java -m jdk.compiler/com.sun.tools.javac.Main -encoding UTF-8 -source 8 -target 8 \
  "${boot[@]}" -Xlint:-options -d "$work/classes" "${sources[@]}"
if [[ "$renderer" = native ]];then (cd "$work" && zip -9 -q app.apk lib/*/*.so);fi
mapfile -t classes < <(find "$work/classes" -name '*.class' -type f | sort)
java -cp "$d8" com.android.tools.r8.D8 --release --min-api 26 "${lib[@]}" \
  --output "$work/dex" "${classes[@]}"
(cd "$work/dex" && zip -q -0 "$work/app.apk" classes.dex)
"$zipalign" -f -p 4 "$work/app.apk" "$work/aligned.apk"
# Auto-created local TEST key only. The private folder is never transferred.
if [[ -z "${BW_KEYSTORE:-}" ]]; then
  dir="$root/private"
  mkdir -p "$dir"
  BW_KEYSTORE="$dir/phone-test.p12"
  BW_KEY_ALIAS=phone-test
  if [[ ! -f "$BW_KEYSTORE" ]]; then
    openssl rand -hex 24 > "$dir/test.pass"
    keytool -genkeypair -noprompt -alias "$BW_KEY_ALIAS" -keyalg RSA -keysize 3072 \
      -storetype PKCS12 -keystore "$BW_KEYSTORE" -storepass:file "$dir/test.pass" \
      -dname 'CN=Bubble Wash Kingdom Local Test' -validity 10000
  fi
  export BW_STORE_PASS="$(cat "$dir/test.pass")"
else
  : "${BW_STORE_PASS:?Set the password for the supplied keystore}"
  : "${BW_KEY_ALIAS:?Set the key alias}"
fi
export BW_KEY_PASS="${BW_KEY_PASS:-$BW_STORE_PASS}"
java -jar "$signer" sign --ks "$BW_KEYSTORE" --ks-key-alias "$BW_KEY_ALIAS" \
  --ks-pass env:BW_STORE_PASS --key-pass env:BW_KEY_PASS --v4-signing-enabled false \
  --out "$out" "$work/aligned.apk"
java -jar "$signer" verify --verbose --print-certs "$out" | head -17
"$zipalign" -c -p 4 "$out"
"$aapt2" dump badging "$out" | grep -E '^(package|sdkVersion|targetSdkVersion|application-label:|launchable-activity|uses-gl-es|uses-permission)'
echo "Verified APK: $out"
