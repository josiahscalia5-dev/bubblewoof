#!/usr/bin/env bash
# The free tools for the Android app when the session's network does not allow dl.google.com (get-sdk.sh ends with "403" then): the same kind of tools from places that are allowed:
# aapt2, zipalign, apksigner from Ubuntu's own packages, d8 from Google's storage, the Android framework (only for building, nothing of it gets into the app) from Maven Central:
# version 16 for the Java part, the resource table of version 14 for the names of settings (Ubuntu's aapt2 cannot read the table of 16).
#   bash get-tools-ubuntu.sh [folder for the downloads]     then:  source <folder>/env.sh; cd Game; bash scripts/build-android.sh OUT.apk
set -euo pipefail
d="${1:-${TMPDIR:-/tmp}/bw-tools}"; mkdir -p "$d"
command -v aapt2 zipalign apksigner >/dev/null || { apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends aapt zipalign apksigner >/dev/null; }
[[ -s "$d/r8.jar" ]] || curl -sS --fail --retry 5 --retry-all-errors -o "$d/r8.jar" https://storage.googleapis.com/r8-releases/raw/8.13.19/r8.jar
get(){ local b=https://repo1.maven.org/maven2/org/robolectric/android-all/$1/android-all-$1.jar; [[ -s "$d/$2" ]] || curl -sS --fail --retry 5 --retry-all-errors -o "$d/$2" "$b"; echo "$(curl -sS --fail --retry 5 --retry-all-errors "$b.sha1")  $d/$2" | sha1sum -c -; }
get 16-robolectric-13921718-2 android-all.jar
if [[ ! -s "$d/framework-14.apk" ]]; then get 14-robolectric-10818077 all14.jar; (cd "$d"; rm -rf x14; mkdir x14; cd x14; unzip -q ../all14.jar AndroidManifest.xml resources.arsc; zip -q -0 ../framework-14.apk AndroidManifest.xml resources.arsc); rm -rf "$d/x14" "$d/all14.jar"; fi
printf 'export ANDROID_JAR=%s FRAMEWORK_APK=%s AAPT2=/usr/bin/aapt2 ZIPALIGN=/usr/bin/zipalign D8_JAR=%s APKSIGNER_JAR=/usr/share/java/apksigner.jar\n' "$d/android-all.jar" "$d/framework-14.apk" "$d/r8.jar" > "$d/env.sh"; cat "$d/env.sh"
