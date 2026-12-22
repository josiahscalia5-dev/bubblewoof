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
- [ ] **Recording – IN PROGRESS**: `stage/plan.py` makes the finger plan, `stage/record.cjs` the pictures (48 a second, 720×1560, 2620 pictures in four parts),
      `stage/mix.cjs` the sound, then ffmpeg puts them together. Look at every part before sending it.
- [ ] Test app (APK) with easy steps: `get-sdk.sh`, then `Game/scripts/build-android.sh`. A new machine makes a new test key, so the owner must
      remove the old test app from the phone first. Tell them.
- [ ] Tests in `Game/test` and `Studio/tests`, `Studio/package.py`, `Studio/gallery.py`, `Game/Play.html`, old notes (`HANDOFF.md, START-HERE.md, Status.md, …`) and
      `SHA256SUMS` still know the old rooms: adapt or take out.
- [ ] Honest scores out of 10 for the owner, pictures of the camera turn and the golden doorway.

## What I am doing at this moment

Recording the whole game with a finger that plays it; then building the test app.
