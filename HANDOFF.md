> **This page describes an earlier version** with four other rooms. It is still on the branch `main`. The game as it is now: [README.md](README.md),
> [CONTINUE-HERE.md](CONTINUE-HERE.md) and [Studio/video-copy/NOW.md](Studio/video-copy/NOW.md).

# Bubble Wash Kingdom handoff

The current game is the four-room browser build. Its editable files, artwork, sound, Android source and capture tools are together on [the main branch of bubblewoof](https://github.com/josiahscalia5-dev/bubblewoof). The opening film in this build is the compact 480 × 848 copy from the supplied backups. It retains the source preview watermark.

## Choose a starting point

| Goal | Where to start |
| --- | --- |
| Play the game | Extract the player ZIP and open **Play.html**. From a full checkout, use **Game/Play.html**. |
| Watch the four rooms | In the portable edition, open **Start.html**. The four MP4s in **Clips** also play directly. |
| Review the screens | Open **SCREENS.html** in the full project or standalone screen ZIP. The compact source omits the PNG gallery. |
| Work on the game | Use **Game/web**. Build the playable page with Node.js as described in [CONTINUE-HERE.md](CONTINUE-HERE.md). |
| Check what was tested | See [Status.md](Status.md). The full desktop browser test uses a local copy of the HTML and blocks outside requests. |
| Bring the work to another computer | Clone the main branch or extract the editable ZIP into a clean directory. The ZIP contains the full replay timeline and does not need access to this workspace. |

## Where to edit

- **Game/web/story.js** handles the film and camera transition. The washer ends on frame 227 and the whirlpool starts on frame 228. The countdown begins after the transition.
- **Game/web/track.js** and **play.js** define the course, player motion, boosts, collectibles and timer. **app.js** connects input, menus and saved state.
- **Game/web/toy.js**, **channel.js**, **render.js**, **objects.js**, **effects.js** and **shading.js** draw Pip and the ride. See [Progress.md](Progress.md) for the room designs and story.
- **Game/web/arrival.js** controls the landing. Pip goes still on the towels before Mia returns. She lifts the basket.
- **Game/web/sound.js** defines the soundtrack and game cues. **Studio/tests/ride.cjs** supplies repeatable touch input for the recordings. **Studio/tests/mix.cjs** builds stereo audio from those events.

## Known reference run

The dial starts at 75 seconds. The recording scores 87, 194, 304 and 350 at the four room exits. It takes 11 boosts, clears four foam waves, and reaches the basket at 57 seconds without a collision. The one-minute recording includes the lift. The interactive game continues to the results screen.

The supplied archives contained the same source. The first 1,571 event records from the transfer matched the new replay. The current log has 3,600 records. The handoff preserves all four rooms even when individual video files travel separately. See [CONTINUE-HERE.md](CONTINUE-HERE.md) for the export snapshot and [START-HERE.md](START-HERE.md) for the build steps.

## Reproduce the checks

The verified browser toolchain here used Node.js 24, Playwright 1.62.1, Chromium 156, Python 3 and FFmpeg 7.1.5 with H.264 and AAC. A browser with WebGL 2 is enough to play. Exporting the standalone HTML uses Node.js without extra packages. The scripted capture needs the Playwright library, a Chromium executable and FFmpeg with FFprobe on the path. Run the scripts from the project root. Use a scratch folder for capture outputs.

A fresh checkout can be verified with `python3 Studio/tests/verify-project.py --full`. In an extracted compact or portable ZIP, omit `--full`. The browser bundle check is `python3 Studio/tests/verify-build.py --web-only Game/Play.html` after export. To test the player, use `node Studio/tests/start.cjs .` in the extracted portable edition or `node Studio/tests/start.cjs . hd` in the full repository with all four HD clips.

The public repository includes a summary of design decisions. An original project discussion, when included in a personal transfer, is historical context and may contain earlier drafts. Keep personal notes and signing files separate from public downloads.

## Platform and access

The supported deliverable here is the offline browser game in a WebGL 2 browser. The Android project is available for further device testing. This handoff contains no signing credentials, account tokens or device-specific files. A new local Android test key cannot update an earlier installation signed with a different key. Game progress and sound preferences live in the browser on each device.
