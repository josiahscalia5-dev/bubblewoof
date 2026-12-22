# Continue here

For the next Claude session (any account). Everything needed is in this repository on the branch
`claude/exciting-einstein-2vx787`. Read this file first, then go on with "What to do next".
It is saved to GitHub every few minutes while a session is working.

**Say to the new session:** "Open the branch `claude/exciting-einstein-2vx787`, read `CONTINUE-HERE.md` and go on."

## Rules from the owner (these beat everything else)

- The owner's own videos ARE the game. Exact copy, "not inspired by, not similar to". No own ideas, no redesign, nothing rebuilt that
  is already a video. Same toy, size, place, camera, speed, colours, light, water, trail, rings, bulbs, laundry, bubbles, order, timing.
- It is still a real game: swipe left and right to steer, swipe up to jump, collect gold buttons that pop into sparkles, big splash at the
  rainbow rings. Smooth and as fast as the videos, on a real Android phone.
- The pink toy ALWAYS sits on his bottom with his paw pads in front. Never on his belly, never walking, running, standing. In the ride he is
  seen from behind, the camera stays close behind him at the same distance.
- When he steers or jumps, one must never see where he was in the video.
- Order: opening movie (girl with the laundry, washer) → whirlpool (only while he sits, 6.375 s) → camera moves behind him →
  ROOM 1 rainbow tunnel → golden doorway → ROOM 2 laundry tube → ending. The purple bubble cavern and the slow gold tunnel are dropped.
- Every video stays its own file, so it can be swapped later without rebuilding the game.
- **WAIT for the owner's OK before building ROOM 1.** Then: build Room 1 the same way, join both, take out the four old rooms, new pictures
  behind Pause and Time's up.
- Leave the ending as it is. The owner will make a new ending movie with the girl from the opening (same face, hair, pyjamas). Later: he
  drops into her basket and lies still like a normal toy before she comes back; she just picks up the basket, no hug.
- Free tools and art only, allowed in a paid app. Spend no money. Leave the KlingAI marks in the opening for now.
- Own branch only, leave `main` alone (Codex works there too). No pull request unless asked. Keys and passwords stay out of git.
- Talk in simple words, show pictures, give honest scores out of 10, say what still does not match. Save to GitHub every 5 minutes and
  say so. The owner reads on a phone.
- First screen (asked 22 Dec): "a bit better looking, more fitting, and classier". Done, see below.

## Where it stands

| Part | State |
| --- | --- |
| First screen | New: he sits in his own picture from the whirlpool video, name above, Play below. Sent, no answer yet |
| Opening movie | The owner's own film, all 228 pictures untouched, starts right after Play, full width shown |
| Whirlpool | The owner's own film, pictures 0–152 untouched (cut without re-saving) |
| Camera round him | 1.75 s, made here (no video shows his side) |
| ROOM 2 laundry tube | Playable from start to end, 15.5 s |
| Ending | Still the old one, on purpose |
| ROOM 1 rainbow tunnel | Not started. Waits for the owner's OK |

Being worked on right now:

1. The background behind him at the drop (pictures 226–251) was a grey smudge when he jumped or steered there. `room/drop.py` rebuilds it
   from the rings the video shows a moment later. Results go to `dw/`, then into `cw/`, then pack again.
2. The strip below the video is blocky in pictures 184–188, 207–210, 243–245, 255 (gold ring passing under the water). Same repair for
   `ext/` and `cw/`.
3. Then: pack `tube.mp4` again, record someone playing (`stage/record.cjs`, `stage/mix.cjs`), build the test APK, send both with easy steps.
4. Then tests, old notes and `SHA256SUMS`, and the closing message with scores. Ask for the OK for Room 1 and wait.

Scores to tell the owner (honest): opening and whirlpool 10; ride without steering 9.9 (0.9 % measured difference, colours exact); ride while
steering and jumping about 9; camera round him 8.5; ending and Room 1 no score yet; not yet seen on a real phone.

Also tell the owner: the small gold buttons (worth 1) are an addition so that steering has a purpose, `plan.json` can switch them off; the
three giant buttons are the video's own. The strips above and below the video on tall phones are made here. The clock shows 0:18 and about
0:03 are left at the end, so Time's up practically never happens. One whirlpool upload arrived empty (0 bytes). The girl film in the project
is 480×848; if a sharper file exists, it simply replaces `Game/web/art/landing.mp4`.

## Files

- `Game/web/` the game. `story.js` opening films and first screen effects, `room.js` the ride made from a prepared video, `app.js` screens.
- `Game/web/art/` one file per video: `landing.mp4`, `whirlpool.mp4`, `turn.mp4`, `tube.mp4`.
- `Studio/originals/` the owner's clean videos. `Studio/video-copy/` all tools that prepare them, with a README.
- `index.html?old` still opens the four earlier rooms until both new rooms are finished.
- On the phone a file in `Android/data/com.bubblewashkingdom.ride/files/videos/<name>.mp4` replaces a built-in video.

## Commands

```sh
bash Studio/video-copy/get-sdk.sh                       # free Android SDK, only on a new machine
cd Game && ANDROID_SDK_ROOT=/opt/android-sdk bash scripts/build-android.sh ../Bubble-Wash-Kingdom-test.apk
python3 -m http.server 3000 --bind 127.0.0.1 --directory Game/web      # play in a browser
bash Studio/video-copy/setup.sh /tmp/bw                 # preparing tools on a new machine
```

A new machine makes a new test key: the phone then has to remove the old test app before it installs the new one.
