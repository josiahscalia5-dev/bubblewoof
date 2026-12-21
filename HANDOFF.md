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

## Platform and access

The supported deliverable here is the offline browser game in a WebGL 2 browser. The Android project is available for further device testing. This handoff contains no signing credentials, account tokens or device-specific files. A new local Android test key cannot update an earlier installation signed with a different key. Game progress and sound preferences live in the browser on each device.
