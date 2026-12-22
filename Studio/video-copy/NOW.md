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
      this better recording goes to the owner together with the test app.
- [x] A film that is over is closed: never more than four videos open, only two during the ride (`story.js closeStory`, test `stage/again.cjs`).
- [x] Bug found by reading Chromium's source and fixed: the phone's web view skips to the asked part of a video by itself, the app must not skip too (`FirstBytes.java`,
      test `Game/test/FirstBytesTest.java`).
- [ ] **Test app (APK)**: built (05:10 UTC, 73.2 MB; 15 s with `Game/scripts/build-android.sh`), everything new is inside, signed with a test key made on this machine. A new machine makes a
      new test key, so the owner must remove the old test app from the phone first. Tell them. Being tried on Google's phone emulator: no KVM here, so extremely slow (`emulator -accel off`
      with `ANDROID_I_WANT_MY_TCG=yes`, Android 14 image; `NOTES.md` section 11 says what it needs). Installed and started there; its web view stopped once before it had asked for any
      file of the game, so that says nothing about the game yet. Do not spend much longer on it: send the app and say honestly that it was not seen on a real phone.
- [x] `Game/test/ride.cjs`, `Game/test/files.cjs`, `README.md`, `CONTINUE-HERE.md`, `NOTES.md`, `How to play.txt` fit the new game. What is left over from the earlier version is
      listed at the end of `README.md`; its tools stop with a message.
- [ ] Honest scores out of 10 for the owner, pictures of the camera turn and the golden doorway.

## What I am doing at this moment

Sending the better recording and the test app with easy steps, then the honest scores out of 10. A last try on the simulated phone runs beside it.
