# Where the work stands right now

Newest branch: `claude/funny-davinci-kepcxi` (since 22 Dec, 02:10 UTC; it carries on from `claude/exciting-einstein-2vx787`). The counts at the bottom of `STATE.txt` are written by every save.

## The owner's order (22 Dec, OK given)

Fix 3 small things in the laundry room → build ROOM 1 → join everything → one recording of the whole game + test app with easy steps.
"Make sure you save everything every 5 minutes … to my GitHub repository", so the other Claude account can go on when the credits run out.

## Steps

- [x] Fix 1 (small gold buttons), Fix 2 (camera turn, clean and sharp, `turn.mp4`, 64 pictures) and Fix 3 (he stays sitting in the jump).
- [x] **ROOM 1**: finished, `Game/web/art/tunnel.mp4` (pictures 12 to 330 of the owner's video, made by `room1/pack.py`).
- [x] **Join**: everything runs without a gap, tested in real time: Play, Skip, Quick play, Pause in every film and in the change-over, Room 1 → Room 2.
      Room 2 looks exactly as before (66 pictures compared, 0 difference).
- [x] Clock for both rooms: 0:32 (14 + 18 s), the ride takes 27.8 s.
- [x] **Old four rooms are out** (22 Dec, 04:15 UTC). The game is now `base, swipe, gl, sound, ui, room, arrival, story, front, app` (.js). The ending looks
      exactly as before (0 difference). Behind Pause and Time's up stands the place in the new rooms where he was.
- [x] Edges of the rainbow rings (seen only when he steers) are clean: `room1/ringedge.py run`, `stay`, `clean`, then packed again. Checked steered to both sides at all six.
- [x] **Final recording made, looked at from start to end and sent to the owner** (22 Dec, 04:41 UTC, 54.6 s, 43.7 MB). After that the camera turn got cleaner once more:
      in the water the change-over lies along his wave (`cam/comp.py back()`), above the video stands the owner's real knitted wall instead of stripes (`cam/topwall.py`), also while he
      sits in the water before the turn (`art/wall.webp`, `story.js wall()`), and the still picture `art/sits.webp` fits again (`cam/still.py`). Recorded again with all that (05:09 UTC):
      **this better recording was sent to the owner** at 05:17 UTC, together with the test app.
- [x] A film that is over is closed: never more than four videos open, only two during the ride (`story.js closeStory`, test `stage/again.cjs`).
- [x] Bug found by reading Chromium's source and fixed: the phone's web view skips to the asked part of a video by itself, the app must not skip too (`FirstBytes.java`,
      test `Game/test/FirstBytesTest.java`).
- [x] **Test app (APK) built and sent to the owner** (05:17 UTC, 73.2 MB) with easy steps; the owner was told that it was not yet seen on a real phone. Built in 15 s with
      `Game/scripts/build-android.sh`, signed with a test key made on this machine. A new machine makes a new test key, so with an app from another session the owner must remove
      the old one from the phone first. Tell them.
- [x] **It runs on a simulated Android phone** (22 Dec, 05:28 UTC; Android 14, its real web view 113): installed, start screen, Quick play, he sits in the water, the camera turn, Room 1 starts with
      clock and buttons, all looks right. Then the emulator program itself crashed (not the game). How it is done: `NOTES.md` section 11.
- [x] Found there and fixed: on a very slow phone the game gave up after 20 seconds ("The room video did not open") and stayed stuck. Now it waits 90 seconds, and a tap tries again
      (`Film.open` in `room.js`, end of `app.js`; test `stage/lazy.cjs none|stuck|slow`).
- [x] The app with that fix was sent to the owner at 05:51 UTC. It can be installed over the one from 05:17 (same test key).
- [x] In the real web view all parts of the films arrive right, also from the middle (`phone/bytes.cjs`).
- [x] Weak phones (22 Dec, 06:05 UTC): if a phone cannot hold two big films open, the first one closes at the golden doorway, its last picture stays and the second one goes on; a film that
      breaks off can be played again from the menu; a film that found no room before is opened once more. Tests: `stage/lazy.cjs one|fail|wait|lost|noturn|late`, all good, and Play, Quick play,
      Skip, Pause, Play again as before.
- [x] **The app with that was sent to the owner at 06:50 UTC, as the one to use** (built 06:04 UTC, 73.2 MB, same test key as before, goes over the older one).
- [x] `Game/test/ride.cjs`, `Game/test/files.cjs`, `README.md`, `CONTINUE-HERE.md`, `NOTES.md`, `How to play.txt` fit the new game. What is left over from the earlier version is
      listed at the end of `README.md`; its tools stop with a message.
- [x] **The whole ride seen in Android's own web view** (simulated phone, `start.sh swangle`, 22 Dec, 07:57 and 08:18 UTC): camera turn, Room 1, golden doorway, Room 2, "Home safe!", no errors.
- [x] Found there and fixed: when a slow phone was not ready with Room 2 in time, Room 1's film ran on past the golden doorway into its unfinished last pictures, and one saw where he had been.
      Now the picture and the clock wait at the door (`Journey` in `room.js`, `NOTES.md` section 10). Normal ride: identical to before, point for point, so the recording is still true.
      Tests again: `lazy.cjs none|busy|one|fail|wait|lost|noturn|late|stuck`, `chain.cjs`, `again.cjs`, `Game/test`: all good.
- [x] **New app with that built (08:25 UTC, same test key, goes over the older ones) and sent to the owner: this is the one to use.**
- [ ] Honest scores out of 10 for the owner in the closing message.

## What I am doing at this moment (22 Dec, 12:15 UTC)

The owner played the app on their real phone and sent a recording (not in this repository: it shows private things of their phone). It runs evenly there. Then new wishes came. In this order:

1. [x] **A file for ChatGPT** (asked 11:29 UTC): made and sent at 11:37 UTC, PDF and one picture with all screens, in `Studio/for-chatgpt/` (its README says how to renew it).
      [ ] Renew it when the opening is finished (its sections 4 to 6 still show the old blue part).
2. [x] **Two short stops of 0.2 s** seen in the recording, where the ride begins and at the golden doorway: a film that starts silently and gets loud a moment later stands still until the
      phone's loudspeaker is ready. Fixed in `Game/web` (`room.js`, `story.js`, `app.js`), all tests good.
3. [x] **The blue whirlpool** ("there's something about it where it doesn't look right to me"): in pictures 69 to 97 the old AI video turned him into a long rope with a pointed hat. While I was
      repairing it, **the owner made a new film with Kling** (sent 11:58 UTC: "Here is what Kling built for the very beginning"), 121 pictures: `Studio/originals/washer-to-new-world.mp4`. It begins with
      exactly the last picture of the girl's film and ends with exactly picture 109 of the old whirlpool film, so it takes the place of pictures 1 to 109. `Game/web/art/whirlpool.mp4` is now: the new
      film, then the old film from 110 on (he falls into the water), one file of 170 pictures, 7.08 s, made by `open/join.py`, `open/sound.py`, `open/pack.sh`. The camera glides backward at the end of
      the new film and pushes forward in the old one, so the time runs slower for a moment there (6 pictures more). The repair of the old film (`whirl/`) is not needed any more.
      [x] **Test app with it (and without the two stops) sent to the owner at 12:12 UTC, together with a 24 s recording of the new opening: this is the app to use.** All tests good.
4. [ ] **The opening "more fitting in a game"**, "not changing how the video is", "not the structure". Plan: the three opening films as tall and as sharp as the rooms, so that they fill the whole
      phone (now they are 480x848 and above and below stands a soft mirror image), content untouched. Matters of taste first as pictures.
