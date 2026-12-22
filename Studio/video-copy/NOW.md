# Where the work stands right now

Newest branch: `claude/funny-davinci-kepcxi` (since 22 Dec, 02:10 UTC; it carries on from `claude/exciting-einstein-2vx787`). The counts at the bottom of `STATE.txt` are written by every save.

## The owner's order (22 Dec, OK given)

Fix 3 small things in the laundry room → build ROOM 1 → join everything → one recording of the whole game + test app with easy steps.

## Steps

- [x] Fix 1: small gold buttons between 6.5 and 13.5 s of the recording. 16 new ones, their ways through the bends are in `room/plan.json`
      (made by `room/ways.py`), drawn by `room.js`. Seen in the game at rest, steering left and right: good.
- [x] Fix 3: he stays sitting with both paw pads in the jump (`room/sit.py`, pictures 229-253). Seen while steering and jumping: good.
- [x] New Room 2 file is in the game (`Game/web/art/tube.mp4`): 0.74 % mean difference to the video at rest.
- [ ] Fix 2: camera turn with a clean, sharp background. Designed in `NOTES.md` ("Fix 2"). Needs Room 1's first tall picture `r1/ext/000.png`.
- [ ] ROOM 1 (tools in `room1/`, workshop folder `r1/`; section 7 of `NOTES.md` says how they work together):
  - [x] sharpened pictures `up/`, cut-outs `mat/` (`matfix.py`), where he sits `seat.npy` (`pose5.py`), way of the water and the walls (`flow.py`)
  - [x] first tall picture `start0.png` (`first.py`) – the camera turn of Fix 2 must end exactly on it
  - [ ] tall pictures: `tall2.py` (0-182 good in `ext2/`, 183-330 are being made again in `ext3/`; at the end both together are `ext/`)
  - [ ] calm water without him: `calm.py det` → `world.py look` (looks good at rest, steering, jumping) → `world.py save part parts` → `cw/`
  - [ ] `plan.json` for Room 1, then `pics.py`, `pack.py` → `Game/web/art/tunnel.mp4`
- [ ] Join: `index.html` gets a second `<video class="room" data-file="tunnel">` in front of the tube. `room.js` (Journey) already plays rooms one after
      the other: a room's `info.next` says after how many pictures the next one takes over (Room 1: 318).
- [ ] Clock for both rooms (each room file has its own `limit`, they are added up), old four rooms out, pictures of the new rooms behind Pause and
      Time's up.
- [ ] Test programs `record`, `chain`, `real`, `after`, `old`, `go`, `begin` must tap the real buttons `#play` and `#quick`.
- [ ] One recording of the whole game, test app (APK) with easy steps, tests, old notes, `SHA256SUMS`, honest scores out of 10.

## What I am doing at this moment

Room 1: the last tall pictures (rainbow rings) are being made, then the calm water for all pictures, then the packed game file.
