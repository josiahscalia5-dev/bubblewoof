#!/usr/bin/env bash
# Invoked by scripts/build-android.sh. Writes only to Game/build.
set -euo pipefail
root="$1"
work="$2"
sdk="$3"
ndk="${ANDROID_NDK_HOME:-$sdk/ndk/28.2.13676358}"
tool="$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin"
test -x "$tool/clang" || { echo "Install Android NDK r28c or set ANDROID_NDK_HOME."; exit 1; }
cache="$root/build/quickjs-2025-09-13"
mkdir -p "$cache" "$work/mobile" "$work/javagen"
archive="${QUICKJS_ARCHIVE:-$cache/quickjs-2025-09-13-2.tar.xz}"
if [[ ! -f "$archive" ]]; then
  curl --fail --location --retry 3 --proto '=https' --proto-redir '=https' \
       https://bellard.org/quickjs/quickjs-2025-09-13-2.tar.xz -o "$work/source.tar.xz"
  archive="$work/source.tar.xz"
fi
echo "996c6b5018fc955ad4d06426d0e9cb713685a00c825aa5c0418bd53f7df8b0b4  $archive" | sha256sum --check -
if [[ "$archive" = "$work/source.tar.xz" ]];then cp "$archive" "$cache/quickjs-2025-09-13-2.tar.xz";fi
tar -xJf "$archive" -C "$work"
src="$work/quickjs-2025-09-13"
cp "$src/LICENSE" "$work/mobile/QuickJS-LICENSE.txt"
node "$root/native/bundle.cjs" "$root/web" "$work/mobile"
for abi in ${BW_ABIS:-arm64-v8a armeabi-v7a x86_64 x86};do
  case "$abi" in
    arm64-v8a) target=aarch64-linux-android ;;
    armeabi-v7a) target=armv7a-linux-androideabi ;;
    x86_64) target=x86_64-linux-android ;;
    x86) target=i686-linux-android ;;
    *) echo "Unsupported Android ABI $abi";exit 1 ;;
  esac
  cc="$tool/${target}26-clang"
  flags=(-std=gnu11 -D_GNU_SOURCE '-DCONFIG_VERSION="2025-09-13"' -O2 -fPIC -fvisibility=hidden -ffunction-sections -fdata-sections)
  key=$(printf '%s\n' "$("$cc" --version)" "${flags[@]}" "$abi" | sha256sum | cut -c1-16)
  dir="$cache/$key"
  mkdir -p "$dir" "$work/lib/$abi"
  if [[ ! -r "$dir/libquickjs.a" ]];then
    echo "Building QuickJS for $abi"
    (cd "$dir"
     "$cc" "${flags[@]}" -c "$src"/{quickjs,cutils,dtoa,libregexp,libunicode}.c
     "$tool/llvm-ar" rcs libquickjs.a quickjs.o cutils.o dtoa.o libregexp.o libunicode.o)
  fi
  out="$work/lib/$abi/libkingdom.so"
  "$cc" "${flags[@]}" -Wall -I"$src" -shared -Wl,-z,max-page-size=16384,--gc-sections,--no-undefined -s \
      "$root/native/bridge.c" "$dir/libquickjs.a" -landroid -lGLESv3 -llog -lm -o "$out"
  "$tool/llvm-readelf" -l "$out" | awk '/^  LOAD/ { n++; if ($NF!="0x4000") exit 1 } END { if (!n) exit 1 }'
  echo "Built $abi with 16 KB alignment"
done
