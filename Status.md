> **This page describes an earlier version** with four other rooms. It is still on the branch `main`. The game as it is now: [README.md](README.md),
> [CONTINUE-HERE.md](CONTINUE-HERE.md) and [Studio/video-copy/NOW.md](Studio/video-copy/NOW.md).

# Bubble Wash Kingdom • release checks

The starting dial is 75 seconds. A clean run reaches the basket scene in 57 seconds and shows the drop, landing and lift during the next 3 seconds. Obstacle hits and missed rings can lengthen a ride. The first collision slows the current for about 2 seconds. Repeated collisions extend the slowdown, and any boost clears it.

| Room | In the recording | Buttons placed | Largest gap between available buttons |
| --- | --- | --- | --- |
| Wash | 0–15 seconds | 154 | 0.659 seconds |
| Rinse | 15–30 seconds | 157 | 0.817 seconds |
| Spin | 30–45 seconds | 211 | 0.560 seconds |
| Done | 45–60 seconds | 80 | 0.556 seconds |

The 602 buttons include alternate routes. The gap checks use half of normal speed in the first three rooms and the actual easing curve in Done. Each heart or spiral contains 16 individual buttons. The last 16 buttons on the central path lead through the star door. The door starts to open at 6.22 seconds into Done and is fully open by 9.86 seconds. Pip crosses at 11.42 seconds.

## Checks on this version

- The browser edition embeds 385 movie frames at 24 fps in art/landing.mp4. The first 228 frames come from the supplied Kling clip and the next 157 from the whirlpool. The source's preview watermark remains. The offline Chromium test checks that the joined movie plays, Skip and Quick play work, and the clock starts after the opening.
- Simulations at 24, 30, 60, 90 and 120 Hz returned home with 348–350 buttons, 11 boosts, four cleared foam waves and no hits. The idle run timed out. The longest gap between course events was 4.53 seconds.
- The touch recording takes two optional rows and scores 350. The game plays a sound for every pickup. The checks for the two 16-button shapes verify the position of each burst.
- Across 28,089 sampled ride positions, the camera stayed 4.806 metres from the seat in Rinse and Spin. During Spin both the camera and the seated model stayed inside the glass. The framing test also checked repeated swipes and both edges.
- The offline test uses the exported Play.html in Chromium, with requests blocked. It covers seven viewport sizes, the opening, controls, mute, pause, retry, all rooms, the ending and high-score persistence. Screen recordings advance the game at 60 steps per second and use its event log to render audio. No physical phone frame rate has been measured.
- The current deliverable is the browser game. The Android sources are included for further work. Previous Android builds and historical emulator tests described in older notes predate this version. The new rooms have not been verified on an Android device.

## Compact edition verification · 21 December 2026

Both source ZIPs supplied for this pass contained the same 84 files. Their checksums passed. The game assets and controls are unchanged. The joined opening is 480 × 848 with 385 frames at 24 fps and a stereo AAC track. Inspection of consecutive frames 227 and 228 confirmed the cut at 9.5 seconds.

The offline browser suite passed in Chromium 156 with the HTML read from memory and external requests blocked. All seven screen sizes, touch and keyboard controls, audio, pausing, timeout, retry, the ending and the saved best score passed. The full scripted run reached 350 buttons with 11 boosts and no collisions. The game ZIP contains the same HTML plus its controls. The native JavaScript bridge check covered 37 packets using test doubles for OpenGL. No Android phone test was performed in this pass.

For recording, the optional Mesa path uses Chromium WebGL 2 with four antialiasing samples on this Linux host. Frame files are written via temporary files and renamed on completion. The browser game itself does not require Mesa.

The recovered event log has 3,600 entries from a deterministic replay of the game's touch controls. The first 1,571 entries matched the uploaded log byte for byte. Separate checks compare the rendered frame records to this timeline. To check one completed room, run `python3 Studio/tests/check-capture.py 2` for Rinse, for example. Omit the number to check all four rooms.

## Screen gallery

The offline game test captures the title, opening, ride, controls and return. The decoder seeks directly to the middle of opening frames 227 and 228 for the images on either side of the cut. The complete film is also tested separately at normal playback speed. The 55 initial gallery images decoded at their listed sizes. The category controls, image viewer, original PNG links, touch controls and keyboard navigation passed checks in six desktop, tablet and phone viewports, including 320 × 568 and landscape 568 × 320.

## Recovery check

A fresh GitHub checkout reproduced the saved standalone HTML byte for byte. The ride, room, collectible, glass and framing checks passed in the restored copy. Both a full project ZIP and a compact transfer were then extracted into clean folders, verified against their manifests and compared with the working HTML. The compact copy regenerated all 3,600 game steps from the saved touch route with no temporary frames available. The gallery checker compares each current PNG with the gallery entry and its original-file link.

Rinse and Spin each passed their 900-frame capture checks. The decoded stereo tracks matched their portions of the game mix. A trial cut across the room change preserved the frames in order and each half finished at 15 seconds.

Done passed its 900-frame video and event checks. The 46 pickups bring the score to 350. The basket scene begins on frame 3420, the landing is on frame 3465, and Mia appears on frame 3520. The lift begins on frame 3533. Both decoded audio channels matched the mix for the final 15 seconds.

Wash passed with 900 frames, 87 pickups and two boosts. The complete run has 3,600 matching frame and event pairs. All four HD room files decode to 720 × 1280 video at 60 fps and two 48 kHz audio channels. Each is exactly 15 seconds long. The 60-second HD version preserves the original room video streams with one continuous stereo performance. All 3,600 HD timestamps and both audio channels passed the full-file decode.

## Player and screen review

The offline HD player was checked with real MP4s in a browser with touch enabled. The start page and video controls fit 1280 × 800, 360 × 800, 320 × 568, 393 × 873, 768 × 1024, 915 × 412 and 568 × 320. Each room stopped at 15 seconds without looping. Forward and back navigation, the close control, Escape, the direct video links and launching the WebGL game passed. The HD file on GitHub was downloaded again and matched the local movie byte for byte.

The standalone screen ZIP was extracted and checked offline. Its 78 original PNGs include 14 start page and player views. Each PNG has a corresponding gallery entry, the expected pixel dimensions and a link to open the original. All seven filters and the full-screen viewer passed on six viewport sizes. The compact one-minute movie decoded to 1,800 evenly spaced frames at 540 × 960 and 30 fps with 48 kHz stereo sound.

## Final movie comparisons

Both one-minute files were decoded and compared frame by frame with their respective sets of four clips. All 3,600 HD frames and all 1,800 smaller frames matched in order, including the three room transitions. The stereo tracks were compared with the original 48 kHz game mix in half-second windows for each channel. The lowest correlation across all recordings was 0.9704. Neither continuous file had a gap between rooms.

The portable player was tested with the four smaller videos. All four were 540 × 960 at 30 fps. They opened, stopped at 15 seconds, and remained stopped. The game opened offline from the same page. The compact source and full project preserve the same game logic, artwork and controls.

The offline real-time playback check serves the MP4 in byte ranges of up to 2 MiB. This keeps the 85 MB HD file from being sent as a single oversized browser debugging message. The video itself is unchanged.
