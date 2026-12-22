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
- [x] First full recording made, looked at from start to end and sent to the owner (04:25 UTC).
- [ ] **Edges of the rainbow rings – IN PROGRESS** (seen only when he steers): `room1/ringedge.py run`, then `clean` made new strips left and right of the video at all six
      rings. Then `pics.py`, `pack.py`, `packq.py` → `tunnel.mp4`. After that check steered at the rings, record pictures 1326 to 1568 again, mix, encode, send.
- [x] A film that is over is closed, so the phone never has more than four videos open and only the rooms during the ride (`story.js closeStory`).
- [ ] Test app (APK) with easy steps: `get-sdk.sh`, then `Game/scripts/build-android.sh`. A new machine makes a new test key, so the owner must
      remove the old test app from the phone first. Tell them.
- [x] `Game/test/ride.cjs`, `Game/test/files.cjs`, `README.md`, `CONTINUE-HERE.md`, `NOTES.md` fit the new game. The old documents and `Studio/tests` say at the top that they
      belong to the earlier version.
- [ ] `Studio/checkpoint.py`, `package.py`, `portable.py`, `gallery.py`, `Game/Play.html`, `Game/scripts/{export,materials}.cjs, share.py`, `Game/native`, `SHA256SUMS` still know the old rooms.
- [ ] Honest scores out of 10 for the owner, pictures of the camera turn and the golden doorway.

## What I am doing at this moment

Packing ROOM 1 with the clean ring edges, then the check, the final recording and the test app.
