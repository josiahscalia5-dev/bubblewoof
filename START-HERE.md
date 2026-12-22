> **This page describes an earlier version** with four other rooms. It is still on the branch `main`. The game as it is now: [README.md](README.md),
> [CONTINUE-HERE.md](CONTINUE-HERE.md) and [Studio/video-copy/NOW.md](Studio/video-copy/NOW.md).

# Play Bubble Wash Kingdom

Download the game ZIP and extract it. Open Play.html in a browser with WebGL 2 and sound enabled. Select Play for the story or Quick play to start riding. Drag sideways to steer and swipe up to jump. Collect the gold buttons and aim for rainbow rings. A boost clears a slowdown.

The editable files live under Game/web. See CONTINUE-HERE.md to build the offline game or render the recordings. Progress.md describes the four rooms. Status.md lists verified behavior and platform limits.

## Play and build

- To export the single-file game, run `node Game/scripts/export.cjs` from this directory with Node.js 18 or later. Open `Game/Play.html` in a browser with WebGL 2 enabled. The exported file contains the music, artwork and movie and can run without network access.
- To create a small game ZIP to send someone, run `python3 Game/scripts/share.py ../Bubble-Wash-Kingdom.zip` after the HTML export. This includes only Play.html and How to play.txt.
- To play from source during development, run `python3 -m http.server 3000 --bind 127.0.0.1 --directory Game/web` and visit `http://127.0.0.1:3000/`.
- For the Android build that avoids system WebView, see [Game/native/README.md](Game/native/README.md). It uses the same 3D scene and game scripts.
- To build the Android test APK on Linux, set `ANDROID_SDK_ROOT` to an Android SDK with platform 36 and build-tools 36.0.0. Use JDK 17 or newer, OpenSSL and zip. Run `bash Game/scripts/build-android.sh`. The output is `Game/build/Bubble-Wash-Kingdom.apk`. The script makes a private local test key on first use. It supports a separately managed signing key for distribution. A new test key cannot update an installation signed with another key.
- To create an updated one-time transfer with recording logs and guide sheets, run `python3 Studio/checkpoint.py ../Bubble-Wash-Continue.zip`. Use a new path for each version you want to keep. This excludes private keys, exported binaries, temporary frames and external tools.

After extracting the ZIP on Linux, `sha256sum --check SHA256SUMS` verifies all source files before editing.

## Controls

**Play** starts the Kling opening and continues straight into the whirlpool movie. **Quick play** goes straight to the water. Drag sideways anywhere to steer. Swipe up to jump over a foam wave. Rings accelerate Pip, and gold buttons add to the score. Follow the center line for easy pickups or try the edges and jumps for bonus buttons. Dodge floating socks and steer into the heart in Bubble Cavern and the spiral in the glass tube for 16 buttons each. On a keyboard, steer with the left and right arrows, jump with the up arrow or Space, pause with Escape, and toggle sound with M.

## Test and record

- Run `node Game/test/ride.cjs` for the story boundaries, gestures, zero-time frames, full routes, scores and timeout.
- Run `node Game/test/rooms.cjs` to check room timing, obstacle spacing, sock collisions and peak speeds.
- Run `node Game/test/framing.cjs` to check the 3D character stays inside the viewport.
- Run `node Game/test/glass.cjs` to check the camera distance and the clearance inside the glass tube.
- Run `node Game/test/collectibles.cjs` to check the spacing, bonus rows, pickup chimes and sparkle positions.
- After exporting both editions, run `python3 Studio/tests/verify-build.py Game/build/Bubble-Wash-Kingdom.apk Game/Play.html`.
- With the Playwright package available in Node and Chromium installed at `/usr/bin/chromium` or located by `CHROMIUM`, run `node Studio/tests/offline.cjs Game/Play.html`. It serves one in-memory HTML response, blocks all external requests and exercises the actual touch targets.
- To record all four rooms, run `W=720 H=1280 node Studio/tests/rooms.cjs`. This saves 3,600 frames and their event logs in Studio/work/Rooms. Allow 9 GB of temporary space. Render each recording with `bash Studio/tests/encode-room.sh 1` through `bash Studio/tests/encode-room.sh 4`. Each MP4 is 15 seconds at 60 fps. Done includes the arrival in the basket. Run `bash Studio/tests/full-ride.sh` after encoding all four rooms to assemble the smaller 60-second video and the collection of HD clips.
- Run `W=720 H=1280 FORMAT=png node Studio/tests/take.cjs` from this directory to capture a 15-second touch-driven ride at 60 simulation frames per second. It needs about 2 GB of temporary space. The capture uses the live WebGL game and its HUD, with scripted pointer gestures. It is separate from phone performance testing.
- With FFmpeg and FFprobe installed, run `bash Studio/tests/encode.sh` to render the game music and sound effects from that run, encode the MP4 and verify it. For a smaller video use `COMPACT=yes bash Studio/tests/encode.sh`. Outputs live in `Studio/work/`.
- Use `node Studio/tests/playback.cjs Studio/work/Rinse.mp4` to check one HD room. For the continuous videos use `node Studio/tests/playback.cjs Studio/work/Full-HD.mp4 60` and `node Studio/tests/playback.cjs Studio/work/Full.mp4 60 small`.

## Android checks

To verify the JavaScript bridge commands and buffer sizes with the actual bundle, run the two commands below. This test uses stub GL functions and does not replace a phone test.

```sh
node Game/native/bundle.cjs Game/web Studio/work/Native
node Studio/tests/native.cjs
```

Use a test device with OpenGL ES 3 and a WebGL 2 capable system WebView. The app runs offline and requests no network permission. After building it, select the intended device in ADB and run the following from the extracted folder.

```sh
adb install -r Game/build/Bubble-Wash-Kingdom.apk
adb shell am start -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -n com.bubblewashkingdom.ride/.KingdomActivity
```

In airplane mode, verify the title, Play, movie transition, Quick play, steering, upward swipe and pause. Background the game and check that it remains paused after returning. Check the score at the end of a ride and after reopening the app. A physical phone is best for checking sustained frame rate and touch latency.

## Recording and transfer tools

The source backup is editable and includes the full 60 Hz event timeline. The separate portable ZIP also includes **Start.html** in the top folder. Open it to play or watch any of the four short recordings. Studio/start.html.in is the template used during packaging. The game ZIP for players contains only Play.html and the controls.

With a recording in progress, each finished frame has a PNG and a JSON file under Studio/work/Rooms. Resume on the same computer by using the first missing frame number and the exclusive end number with rooms.cjs. After a move with only the source ZIP, capture the images again for the rooms you need. The portable edition lets you watch the small recordings immediately.

The first room covers frames 0–899. Rinse covers 900–1799, Spin covers 1800–2699 and Done covers 2700–3599. The stereo mixer can recover all sound cues directly from the saved events, including earlier rooms. It checks the captured events against the replay before encoding. The continuous HD export reuses the four video tracks with uninterrupted sound. A separate 540 × 960 version and four smaller clips are created from the same run.

## Screen gallery

In the full project, open **SCREENS.html** to browse the story, ride, return, controls, HD stills, screen sizes and video player. Choose a picture for a larger view, then swipe or use the left and right arrow keys to move between images. Use **Open PNG** for the original. The separate screen ZIP opens the same way and does not include the game.

The compact source contains the gallery tools. Its full-size gallery is a separate download. With the Screens folder in place, use the commands below from the project root to rebuild it and check the result.

```sh
python3 Studio/gallery.py . --zip ../Bubble-Wash-Screens.zip
node Studio/tests/gallery.cjs .
```

## Verify a transfer

In a fresh copy, run `python3 Studio/tests/verify-project.py`. For a complete repository checkout, add `--full` to also compare the player ZIP and original video files with their recorded checksums. The lower-resolution portable edition uses its own SHA256SUMS manifest. Its video files differ from the HD originals.

Use `python3 Studio/package.py ../Bubble-Wash-Everything.zip` from the full checkout to create a single archive with the gallery, project, game and completed media. Add `--compact` for the small editable source. If you are starting with only the compact source, the packager creates another compact copy.
