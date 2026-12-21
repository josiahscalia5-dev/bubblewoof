# Bubble Wash Kingdom · 2026-12-21 20:02:15 UTC

This is the editable project. Extract the ZIP into its own folder. The browser game, Android source, art, music, controls and recording tools are included. The exported game, temporary images, rendered videos and signing keys are separate.

This compact edition includes the 480 × 848 opening with all 385 frames and stereo audio. The washer scene cuts to the whirlpool at 9.5 seconds. The original high-resolution video is outside this edition.

![Wash, Rinse, Spin and Done](Studio/Rooms.jpg)

## Recording progress

- The transfer holds 3,600 of 3,600 event records in Studio/work/Rooms/events.jsonl. The timeline can be recovered from the scripted touches before the video images are finished.
- Frame pairs on the exporting computer at the time of this backup were Wash 623/900, Rinse 288/900, Spin 568/900, Done 578/900. Images stay on that computer.
- Video checksums on record in Studio/recordings.json cover Rinse. An entry identifies an external MP4 and does not put the video in this ZIP.
- The scripted run uses the same steering and jumping controls as a player. The dial starts at 75 seconds. The clean route reaches the basket after 57 seconds and the lift fits in the remaining three seconds of the video.

## Play offline

From the extracted folder, use Node.js 18 or later. The HTML export needs no extra packages.

```sh
sha256sum --check --quiet SHA256SUMS
node Game/scripts/export.cjs
for test in ride rooms collectibles glass framing; do node "Game/test/$test.cjs"; done
```

Open Game/Play.html in a WebGL 2 browser. To package the game and control guide, run `python3 Game/scripts/share.py ../Bubble-Wash-Kingdom.zip`. See START-HERE.md for controls and Status.md for checks.

## Recreate the videos

Use Node.js with Playwright, Chromium, FFmpeg, FFprobe and Python 3. Allow 9 GB for temporary frames. A Linux host with Mesa and surfaceless EGL can set `export BW_GL=mesa` for a faster CPU render. The default uses SwiftShader. Set CHROMIUM if the browser is outside /usr/bin/chromium.

```sh
W=720 H=1280 node Studio/tests/rooms.cjs 0 3600
W=720 H=1280 node Studio/tests/check-frames.cjs 0 3600
for room in 1 2 3 4; do bash Studio/tests/encode-room.sh "$room"; done
bash Studio/tests/full-ride.sh
```

Mesa occasionally leaves a stray one-pixel line in a random frame. check-frames.cjs renders every saved frame again, compares the two and replaces a faulty image. To save time, split rooms.cjs and check-frames.cjs into frame ranges and run one per processor core with `LP_NUM_THREADS=1`.

To regenerate a single room, capture from its first frame to the first frame after it. For Rinse use `W=720 H=1280 node Studio/tests/rooms.cjs 900 1800` then `bash Studio/tests/encode-room.sh 2`. The mixer checks the captured events against the saved timeline. Full exports require all four sets of images. The continuous versions have uninterrupted sound. The four smaller recordings are written into Studio/work/compact.

To check or rebuild the sound timeline without capturing images, run `node Studio/tests/replay-log.cjs`. To render just the music and effects, run `TAKE=Studio/work/Rooms FORMAT=png LOG_ONLY=yes ROOM_COUNT=4 node Studio/tests/mix.cjs`. The raw audio is stereo 48 kHz in 32-bit floating point format.

Create a new compact backup with `python3 Studio/checkpoint.py ../Bubble-Wash-Continue.zip`. The optional second argument names a folder of completed recordings.

To carry the game and small videos together, use `python3 Studio/portable.py ../Bubble-Wash-Continue.zip ../Bubble-Wash-Kingdom.zip Studio/work/compact ../Bubble-Wash-Portable.zip`.

# Bubble Wash Kingdom • current ride

The current playable source is in Game/web. All three supplied guide videos were reviewed. Compact contact sheets in Studio/guides show the reference art. The original videos and exported recordings are separate to keep the source file small.

## Keep the story

Play runs 9.5 seconds of the supplied Kling film through Pip's surprised expression. It cuts directly to the whirlpool clip, then hands off to the live camera. There are no slides. Skip and Quick play are available. The opening and camera handoff do not use the 75-second countdown.

Pip is a pink furry toy in a knitted purple hat. He sits on his bottom with his paw pads facing forward, including on jumps. Keep the camera at a fixed distance through Rinse and Spin. He becomes an ordinary motionless toy on touching the clean towels. Mia only returns after this happens. She picks up the basket.

## The four rooms

1. **Wash** keeps the knitted tunnel with glowing stars, two rings, two foam jumps, curved button lines and a floating sock.
2. **Rinse** follows guide-1-rinse-bubble-cavern.mp4. Ride through a knitted arch and a wall of bubbles into the lavender cavern. Giant rainbow bubbles and foam banks surround clear turquoise water and sparkling curtains of water. Plunge over the falls and through a big splash, then steer through a heart of gold buttons.
3. **Spin** follows 20261221_125043973(1).mp4. The rider and camera stay inside a fully enclosed glass water tube twisting through a rotating silver washer drum with soft pink and purple light. Eight rainbow boost rings create a rainbow wake. The last six are in a row.
4. **Done** follows IMG_31609.mp4 through the final approach, then continues the written story beyond the reference. The current slows and turns golden. The glass parts inside the round, gold-bulb washer door under a glowing star. The central line of buttons leads through it. Golden rays and sparkles carry into the drop onto the towels. The landing is at 0.74 seconds after entering the basket scene. Mia is first visible at 1.66 seconds and lifts the basket at 1.88 seconds. The results appear after 3.22 seconds.

## Buttons, controls and recordings

All rooms have central lines plus optional edge and aerial bonuses, including arcs, zigzags, a heart and a spiral. A pickup disappears and leaves a short sparkle at its world position. The score and chime advance once per button. Movement is continuous. Use a horizontal drag to steer and swipe up to jump. Each new boost clears any slowdown.

The clean recorded run uses scripted touches. The room-end scores are 87, 194, 304 and 350. Frames 0, 900, 1800 and 2700 start the rooms. Frame 3420 starts the basket scene. Frame 3465 shows the still toy, 3520 shows Mia and 3599 is the last frame of the minute. All recordings use the actual game canvas, HUD and audio cues. Each separate MP4 is 15 seconds. The continuous copy runs one minute. For current export status, see CONTINUE-HERE.md.

Conversation.md records historical project discussion. The playable build is in Game/web.
