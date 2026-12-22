> **This is for the earlier version** with four other rooms (branch `main`): it draws the old 3D rooms without a web view. The game as it is now is made of
> videos and is built with `Game/scripts/build-android.sh`.

# Android OpenGL ES edition

This build uses the artwork, models, shaders, scoring, gestures, music and story scripts from the game. It runs them inside the APK using QuickJS. No WebView, hosted assets or internet permission are required. Canvas graphics and MediaPlayer draw on top of a GLSurfaceView. The in-game music and sound effects use a stereo AudioTrack synthesizer.

## Build on Linux

Use the Android SDK, JDK and command-line tools in START-HERE.md. Install NDK r28c (28.2.13676358), curl, tar with xz support and Node.js 18+. Run the following from the top of the extracted archive.

```sh
BW_RENDERER=native bash Game/scripts/build-android.sh
```

The script uses Android SDK 36 and expects the NDK under the SDK's ndk/28.2.13676358 directory. ANDROID_NDK_HOME overrides that path. It downloads the pinned QuickJS release from bellard.org, checks the SHA-256 digest before extraction, builds ARM64, ARMv7, x86-64 and x86 libraries with 16 KB alignment, and bundles the MIT license. To build offline, set QUICKJS_ARCHIVE to the previously downloaded quickjs-2025-09-13-2.tar.xz. No compiler, private key, downloaded library or other machine-specific build product belongs in a source backup.

The WebView edition is also available with BW_RENDERER=webview. Both editions use the same package identifier. Install one at a time. A local debug key can update an earlier test only when the original private key is still present.
