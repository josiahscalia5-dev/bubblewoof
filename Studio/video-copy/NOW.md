# Where the work stands right now

Newest branch: `claude/exciting-einstein-2vx787`. The counts at the bottom of `STATE.txt` are written by every save.

## The owner's order (22 Dec, OK given)

Fix 3 small things in the laundry room → build ROOM 1 → join everything → one recording of the whole game + test app with easy steps.

## Steps

- [x] Fix 1: small gold buttons between 6.5 and 13.5 s of the recording. 16 new ones, their ways through the bends are in `room/plan.json`
      (made by `room/ways.py`), drawn by `room.js`. Seen in the game at rest, steering left and right: good.
- [x] Fix 3: he stays sitting with both paw pads in the jump (`room/sit.py`, pictures 229-253). Seen while steering and jumping: good.
- [x] New Room 2 file is in the game (`Game/web/art/tube.mp4`): 0.74 % mean difference to the video at rest.
- [ ] Fix 2: camera turn with a clean, sharp background. Designed in `NOTES.md` ("Fix 2"). Needs Room 1's first tall picture `r1/ext/000.png`.
- [ ] ROOM 1, steps: sharpen `up/` → cut out `matte/`, `mat/` → tall pictures `ext/` → world without him `cw/` → `plan.json` → `pics.py` →
      `pack.py` → `Game/web/art/tunnel.mp4`.
- [ ] Join: `index.html` gets a second `<video class="room" data-file="tunnel">` in front of the tube. `room.js` (Journey) already plays rooms one after
      the other: a room's `info.next` says after how many pictures the next one takes over (Room 1: 318).
- [ ] Clock for both rooms (each room file has its own `limit`, they are added up), old four rooms out, pictures of the new rooms behind Pause and
      Time's up.
- [ ] Test programs `record`, `chain`, `real`, `after`, `old`, `go`, `begin` must tap the real buttons `#play` and `#quick`.
- [ ] One recording of the whole game, test app (APK) with easy steps, tests, old notes, `SHA256SUMS`, honest scores out of 10.

## What I am doing at this moment (paused by the owner at 10:43 UTC, go on when they say "continue")

Room 1. All 331 pictures are sharpened (`r1/up`, stored in `stock/r1-up`). The raw cut-outs of him are in `r1/matte` (stored in `stock/r1-matte`; if
some of 268-331 are missing: `cd r1; python3 -I mat4.py m_lite 2 matte $(seq 268 1 331)`). They are very good; only pictures 22-122 have extras to
take off (gold buttons over the pompom, small foam corners under him): run `pose2.py` -> `redo.py` -> `mat4p.py` as in Room 2.

Next, in this order:
1. Final cut-outs `mat/`, then `seat.npy`. He leans a little in the curves, but the water is flat: write `lean.npy` as zeros, steering stays level.
2. Tall pictures `ext/`: as in Room 2, but the camera turns, so the strips beside the video come from earlier AND later pictures; what no picture shows
   (first pictures) is filled in once in picture 0 (LaMa) and carried along. Motion of the camera: `maps.npy` (done). Speed of the water: about
   1.1 x maps[:,0] x 1e-4 (checked against `flowlow.npy`).
3. World without him `cw/`: everything below his foam lines is his wake and moves with him. Plain water = smooth fill from the bare water + glints.
4. The video's own gold buttons: `gold.py` finds them, `link.py` joins them to tracks (`tracks.npy`, arrivals at about pictures 44, 65, 80, 95, 106,
   112, 118, 128; the one that passes left at 0-31 is never collected in the video). While he steers, the game draws them itself, so the player only
   gets them when he is really there. At rest the video shows its own.
5. `room.js` needs per picture: distance of the far point, water speed, how far up his wake begins (Room 2 keeps its numbers), and a mask for things
   that are not his (buttons, gold sparks).
6. `plan.json` (rings, more small buttons left, right and high, `next` 318, `limit` about 14) -> `pics.py` -> `pack.py` -> `Game/web/art/tunnel.mp4`.
