# Where the work stands right now

Newest branch: `claude/funny-davinci-kepcxi` (since 22 Dec, 02:10 UTC; it carries on from `claude/exciting-einstein-2vx787`). The counts at the bottom of `STATE.txt` are written by every save.

## The owner's order (22 Dec, OK given)

Fix 3 small things in the laundry room → build ROOM 1 → join everything → one recording of the whole game + test app with easy steps.
"Make sure you save everything every 5 minutes … to my GitHub repository", so the other Claude account can go on when the credits run out.

## Steps

- [x] Fix 1 (small gold buttons) and Fix 3 (he stays sitting in the jump): done, in `Game/web/art/tube.mp4`.
- [ ] **Fix 2: camera turn with a clean, sharp background – IN PROGRESS** (tools in `cam/`, workshop folder `cam/`, `NOTES.md` section 8).
- [ ] **ROOM 1**: it runs in the real game (`Game/web/art/tunnel.mp4`, made by `room1/pack.py`). Tall pictures, clean water, buttons, rings are done.
      Seen in the game: at rest, steered left/right and jumping at pictures 2, 33, 60, 98, 125, 150: good, two flaws found:
  - [x] a thin line at the top and bottom when a ring passes: `fin3.py` (done in `r1/ext/`, not yet packed)
  - [ ] pictures 44-62: the video's golden burst on the left is cut off hard in the clean world when he is steered (`world.py`, `clean()`)
  - [ ] then `pics.py` again (2 parts), `pack.py stage/tunnel.mp4 12 331`, copy it to `Game/web/art/tunnel.mp4`
  - [ ] look at steering/jumping at the rings (174-306), check that Room 2 looks exactly as before with the changed `room.js`
- [ ] Join: `index.html` gets a second `<video class="room" data-file="tunnel">` line in front of the tube, `KingdomActivity.java` gets `tunnel.mp4` in its
      list of files. `room.js` (Journey) already plays rooms one after the other.
- [ ] Clock for both rooms (each room file has its own `limit`, they are added up: 14 + 18 s), old four rooms out, pictures of the new rooms behind
      Pause and Time's up.
- [ ] Test programs `record`, `chain`, `real`, `after`, `old`, `go`, `begin` must tap the real buttons `#play` and `#quick`.
- [ ] One recording of the whole game, test app (APK) with easy steps, tests, old notes, `SHA256SUMS`, honest scores out of 10.

## What I am doing at this moment

The camera turn: the owner's own whirlpool pictures 154-206 (1-based) without him become the background, he sits in front of it (3D figure of
`turn/`), and the last 12 pictures blend into Room 1's own pictures 0-11. Room 1's file therefore begins with picture 12.
