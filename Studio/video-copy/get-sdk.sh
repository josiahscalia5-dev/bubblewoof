#!/usr/bin/env bash
# Downloads the free Android SDK parts used by Game/scripts/build-android.sh.
# bash get-sdk.sh [folder for the downloads]   (default: a new one in the temporary folder)
set -euo pipefail
base=https://dl.google.com/android/repository
dl="${1:-${TMPDIR:-/tmp}/bw-sdk}"
mkdir -p "$dl"
sdk=/opt/android-sdk
cd "$dl"
get(){ [[ -s "$1" ]] || curl -sS --fail --retry 4 --retry-delay 3 --cacert /root/.ccr/ca-bundle.crt -o "$1.part" "$base/$1" && { [[ -f "$1.part" ]] && mv "$1.part" "$1" || true; }; }
get platform-36_r02.zip & get build-tools_r36_linux.zip & get platform-tools_r37.0.4-linux.zip & get commandlinetools-linux-13114758_latest.zip &
wait
mkdir -p "$sdk/platforms" "$sdk/build-tools" "$sdk/cmdline-tools"
for z in platform-36_r02 build-tools_r36_linux platform-tools_r37.0.4-linux commandlinetools-linux-13114758_latest;do
  mkdir -p "x-$z"; unzip -q -o "$z.zip" -d "x-$z"; ls "x-$z"
done
[[ -d "$sdk/platforms/android-36" ]] || mv x-platform-36_r02/* "$sdk/platforms/android-36"
[[ -d "$sdk/build-tools/36.0.0" ]] || mv x-build-tools_r36_linux/* "$sdk/build-tools/36.0.0"
[[ -d "$sdk/platform-tools" ]] || mv x-platform-tools_r37.0.4-linux/platform-tools "$sdk/platform-tools"
[[ -d "$sdk/cmdline-tools/latest" ]] || mv x-commandlinetools-linux-13114758_latest/cmdline-tools "$sdk/cmdline-tools/latest"
ls "$sdk" "$sdk/platforms/android-36" "$sdk/build-tools/36.0.0" | head -60
echo SDK-READY
