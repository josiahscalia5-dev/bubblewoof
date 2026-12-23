# Everything the session before knew (for Claude, not for the owner)

Written for a new Claude session on another account. `NOW.md` says where the work stands, `CONTINUE-HERE.md` holds the owner's wishes and rules,
this file holds the technical knowledge. `S` is the workshop folder `/tmp/claude-0/s/518830892029/scratchpad`, which `setup.sh` builds again.

## 1. Wishes with details that are easy to miss

### Start screen – built, tested, must be in the test app
Owner's own picture `moonlit-menu.png` as start screen, unchanged, with real transparent buttons (Play, Quick play, sound), gentle animations, reduced motion, safe areas, no stretching/cropping, keep functionality and saved progress. Full wording is in the repo: `Studio/originals/start-screen-instructions.md`. Still open there: look at the softened glint at his paw, fades into the girl film, remove unused `art/title.webp`, `art/name.webp`, `art/bubble.webp`, send a side-by-side picture (reference | game).

### Other standing requests
- Their own girl-with-laundry video plays first after Play, untouched (480×848, 9.5 s; a sharper file simply replaces it).
- "I should never see where he used to be."; "Make the timer fit the new, shorter ride."; "When both rooms are done, take out the four old rooms and change the pictures behind Pause and Time's up to the new rooms."; "Leave the ending as it is for now. I'll make a new ending movie with the same girl as my opening."; "Leave the KlingAI marks for now."
- keep each video as its own separate file so a new video can be swapped in later without rebuilding the game; show a screen recording of someone playing; test app with easy steps; "It must run smoothly and as fast as my videos."
- Exact-copy brief: "My two Kling videos ARE my game … Make the game an EXACT copy of both videos. Not "inspired by" and not "similar to". Don't redesign, simplify or add your own ideas. … it must be a REAL Android game, not a video that plays by itself … tell me honestly what still doesn't match." Scores out of 10.
- Order: opening movie → whirlpool (he sits) → camera moves behind him → rainbow tunnel → golden doorway → laundry tube → ending. Purple cavern and slow gold tunnel dropped.

### Permanent rules (verbatim where quoted)
"Codex is also working in this repository. Make your own branch and leave main alone." · "Use only free tools and art that are allowed in a paid app. Don't spend any money." · "ALWAYS: he sits on his bottom, paw pads forward, seen from behind. The camera stays close behind him. He never stands or turns around." · "The pink character must SIT ON HIS BUTT the whole game, with his paw pads in front. Never on his belly, never walking or running." · "In my whirlpool video he only sits until about 6.4 seconds, so never show anything after that. Start the game with him sitting the same way, and move the camera around behind him." · "He never runs, walks or lies down. The girl never sees him alive. Swipe left or right to steer, swipe up to jump. Keep the camera behind him at the same distance." · Ending later: "he drops into her basket and lies still like a normal toy before she comes back. She just picks up the basket. No hug." / "The girl in the ending must match the girl in my opening movie: same face, hair and pajamas."


## 2. Key Technical Concepts / Architecture

- Vanilla HTML/JS game in an Android WebView; `#water` = WebGL2 canvas (ride), `#menu` = 2D canvas (HUD, title, films), three `.movie` videos plus `#room` video; logical width W=400 units, video coordinates 480×848.
- **One file per video** in `Game/web/art/`: `landing.mp4` (228 pictures), `whirlpool.mp4` (153 pictures, 6.375 s), `turn.mp4` (camera move, 64 pictures, 2.667 s, 864×1680 = x −48..528, y −104..1016 at K=1.5; its last 10 pictures are Room 1's first 10, `LEAD=10/24`), `tunnel.mp4` (Room 1, packed 1920×1088, 319 pictures), `tube.mp4` (Room 2, packed 1920×1088, 361 pictures). `story.js:8`: `const REEL=['landing','whirlpool','turn'],SITS=2`; at the end of `turn` → `app.ride(1)`. Room numbers sit in the file as comment `BWROOM{json}BWROOM`, written by `pack.py` from `plan.json`.
- **Packed layout** (room.js ⇔ pack.py): `main` (0,0) 1272×864 transposed K=1.5; `low` (8,880) 576×176; `top` (600,880) 576×112; `clean` (1288,8) 520×646 = x −48..528, y 300..1016; `him` alpha (1288,662) 405×418 over `box` (Room 2: [77,358,283,315]); masks M (1704,662), S (1704,849) 144×179; frame-number code x=1704+16·i, y 1040..1056.
- At rest the ride shows the video's own pictures; when steering/jumping, layers (him, trail/wake) move separately over the clean world. FAR=(240,320), LINE=303, REACH ±80 px, jump .60 s, 112 px (`BW.LEAP`, `BW.filmLift`).
- Phone replacement folder `Android/data/com.bubblewashkingdom.ride/files/videos/<name>.mp4`. (The four earlier rooms and `index.html?old` were taken out on 22 Dec.)
- Headless Chromium has no H.264 → `.webm` copies (`S/cut/landing.webm, whirlpool.webm, turn.webm`, `S/r2/stage/tube.new.webm`, now the current v2 one) or stills.
- Free tools: LaMa, Real-ESRGAN general v3, BiRefNet (models in `S/dl/m_*/model.onnx`), OpenCV, ONNX Runtime; ffmpeg.

## 3. Files and Code Sections

Scratchpad `S=/tmp/claude-0/s/518830892029/scratchpad/`. Python: `python3 -I file.py`, first lines `import sys;sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/r2")` / `from rl import *` (cv2, np, K=1.5, MX,MT,MB=48,104,168, CW,CH=864,1680, HX,HY,HS=80,350,320, helpers lp, ss, samp, save, raw, matte…).

**Repo** `/home/user/bubblewoof`, branch `claude/exciting-einstein-2vx787`, last commit seen 7bb38e1 (01:42 UTC). `CONTINUE-HERE.md` was rewritten (OK for Room 1 word for word, state table, order of work). `Game/web/index.html`: `aria-hidden="true"` added to the room and movie videos (tap tests were run before this small change). `S/save.sh "message"` copies tools into `Studio/video-copy/` (room=r2, stage, turn, title, cut), checks JS, commits, pushes, prints one line. **To do in save.sh:** also copy `S/home/` tools (e.g. to `Studio/video-copy/start/`) and the `S/r1/` numbers/tools (e.g. `Studio/video-copy/room1/`). 

**Fix 3 (sitting jump) – DONE in the pictures:** `S/r2/sit.py [frames]` transplants his own lower half with both paw pads from picture 227 into pictures 229–253 (soft seam at seat−50, feet rise 5 px in the air, clean slide + rainbow behind, foam in front for 251–253), writing `ext/` and `mat/`; originals kept as `S/r2/keep/{ext,mat,pics}/###.jump.png`. `pics/229–253` regenerated (log `logs/p0.txt` empty = no error; also writes `stage/sj/###.jpg`). Viewed at high zoom: he sits, both pads visible in all pictures, joins well with 228 and 254. `jzoom.py out.jpg frames…` = zoom tool. Not yet repacked into `tube.mp4`, not yet looked at while steering/jumping there.

**Fix 1 (gold buttons) – IN PROGRESS:** `S/r2/plan.json` now has 32 buttons `[t,x,high,(way)]`; 16 new ones: left (x −108) 5.70, 5.90, 8.30, 8.50, 10.75, 10.95; right (106) 7.35, 7.55, 9.10, 9.30; high (245) 6.62, 6.80, 9.85, 10.03, 11.45, 11.63. `S/r2/ways.py` computes for buttons with 5.6<t<12.2 a 4th entry `[first_frame, [[x,y,k,lean] per picture …]]` (path on the bending/dropping slide; far points table T, bezier to his seat with the trail's direction). **Bug found in the drawn check `way.jpg`:** in `way()` the `if k<far+.03: continue` can skip pictures in the middle, so the list no longer lines up with picture numbers (pair 8.30/8.50 s shows wrongly big at pictures 182–186 and is missing at 190–206). Fix: on that condition reset `o=[]; first=None` (keep only the last unbroken run), use `t<12.1` as upper limit, run again and redraw. Otherwise the ways looked right (right pair on the outer wall in the first turn, high ones over his head in the drop, left ones after the splash).
Then **`Game/web/room.js` must use the ways**: constructor line 108 `this.buttons=(f.buttons||[]).map(([t,x,high])=>({…}))` → also take `way`; `place(b,t,cam)` → for `b.way` interpolate the list at picture (t*24−.5 − first) and return {x−cam*min(k,1.75), y, r:31*k, k, lean}; `each()`/`behind()` → only within the list, soft fade-in over its first ~4 pictures; `coin()`/`quad(...,turn)` → rotate by lean; in `front()` the `'gold'` burst (`bx=FAR_X-2+e.x-cam, by=FAR_Y+LINE_-34 or -high`) → use the button's real place at the pick for way buttons (push x,y with the fx in `meet()`); check that the BWROOM reader still finds the longer comment (~16 KB). Pick rule stays: `abs(this.x-b.x)<62 && (b.high? jump>40 : jump<78)`. Update `stage/plan-play.json` (the player's finger plan) so the recording collects them.

**Fix 2 (clean, sharp camera turn) – DESIGNED, not started:** Decision: use the owner's own whirlpool video's camera move as background (its own sharp pictures, 1-based 0153…~0200 in `S/t2/w/####.png`, 480×848; overview `S/t2/seq.jpg`), him (lying) cut out and never shown, my sitting figure in front. Because Room 1 now follows the whirlpool, the move must end exactly on **Room 1's first picture** (not Room 2's). Details:
 - In the owner's video the camera goes round his RIGHT side (scenery moves left; he faces right in the middle), i.e. model angle th from 0 to −180° (the old clip used 0 to +180°). Angle per picture from the wall's pan: dx/700 rad, total 180°; his place/size follow the video (scale 1 → ~.64, horizon ~330 → 304–320, distance 700 → 1094).
 - Original speed 24/s, ≈47–48 pictures ≈2 s (old: N=42 in `path.js`).
 - Per picture: cut him out (BiRefNet), fill (neighbour pictures + LaMa), sharpen (Real-ESRGAN), extend to x −48..528, y −104..1016 (sides from neighbouring pictures, top/bottom LaMa), keep foam/wake as natural; add contact shade; figure rendered by `S/turn/turn.js` (`one()` has `opt.bare` = no world, `window.shot(t,o)`, `state(t)`, `PATH` in `path.js`; `film.cjs folder scale steps part parts [frames]`; `model.py` CA d700 h282 hy330, CB d700/.64 h316/.64 hy320; button A on the hat vanishes at −50° on the right, button B wanders in from the left and ends at right; check the −x side textures).
 - End: dissolve during the last pan into Room 1's picture 0 with the same pan motion (whirlpool 1-based 199: tunnel end at x≈320,y≈331; 215: 244,304; Room 1 picture 0: tunnel end x≈94,y≈273, pink lamp left edge, arch to x≈316, porthole x≈445). End sprite/pose must be Room 1's picture 0 (he is bigger/lower there: feet at y≈689).
 - KlingAI mark and "AI" badge stay as they are in the whirlpool pictures ("Leave the KlingAI marks for now"); tell the user a whirlpool export without the logo would remove it.
 - Then refresh `Game/web/art/turn.mp4`, `S/cut/turn.webm`, `S/cut/mv/turn/0001.jpg…`.

**Room 1 – STARTED:** `S/r1/` = copies of all r2 tools with paths changed to r1; `r1/n/000–360.png` (361 pictures, 480×848, 24/s, 15.04 s; `Studio/originals/room1-rainbow-tunnel.mp4` is identical to the upload, sha 478a6b3c…). Sharpening runs in the background (3 processes started by me with nohup, `sr.py general up 1080 1 n`, pictures 0–330 → `r1/up/`, logs `r1/logs/sr0-2.txt`, at ~137 of 331 when last seen, ~10 s per picture per process, done ≈02:00 UTC). Overviews `r1/all.jpg`, `b1.jpg`, `b2.jpg`, `join.jpg`.
 - **Join measured:** Room 2 picture 0/1/2/3/4/5 = Room 1 picture ~317.5/318/319/320/321/322, same tempo. So Room 1 is used for pictures 0..~317 (13.2 s; prepare to ~326–330 for the overlap), then Room 2 0..360 (15.04 s): ride ≈28.3 s, clock about 0:32. Join by preloading both videos, starting Room 2 at the common picture and a 3–5 picture crossfade (picture and sound), carrying over steering, jump, score, clock. New file name e.g. `Game/web/art/tunnel.mp4`.
 - **Room 1 timeline:** 0–20 water splashing at both sides; curved river with golden rims and pink clouds until ~140 (tunnel end moves, so a far point per picture is needed; `clean.py` has VP fixed at 240,320); white V-wake without rainbow 0–~186; the video's gold buttons: A passes on the left 0–31 uncollected (idea: collectable by steering left: clean layer without it plus a "hide box" uniform), B passes left and bursts at 44–48 (left side), C bursts ~66–72, next ~94–99, ~113–117, ~118–123, ~127–132, sparkles to 140 (count these as the line that is always hit, like the giants); first rainbow ring passes ~182–186 with flash, big splash 188–200, from then rainbow trail; rings ~218–221, ~236–240, ~258–262, ~274–278, ~290–294; golden doorway seen from ~280, passed 318–322. Add small gold buttons left/right/high, "lots of gold buttons", mainly 140–318 and right/high before. Half-hidden buttons behind his hat must be completed or removed in the clean world.
 - He sits lower/larger there: feet y≈689 at picture 0, ~677 at 48, ~665 at 144, ~639 at 192, ~615 at 304; x 105–372 → the cut-out square must be moved: **HY=380 instead of 350** in r1's `rl.py`, `mat4.py`, `mat4p.py` (80,380,400,700).
 - Pipeline order: sr.py → mat4.py (BiRefNet lite, 4 per run) → pose2 → redo (`pnt/`) → mat4p → pose3 → trail.py/maps (geo.py: axis, apex, speed) → final `mat/` → pose4 (`seat.npy`,`lean.npy`) → ext/extv/extfix/strips (tall pictures) → clean/behind/foam… (`cw/###.png`, `_m.png`) → plan.json → pics.py → pack.py (`ROOM_VIDEO=… python3 -I pack.py stage/out.mp4|.webm`). Many tools have 361 pictures hard-coded (`range(361)`, `frames=361`).

**Test tools:** `S/home/taps.cjs WxH [top bottom]` (fixed: a second Tab if the first lands nowhere); `S/r2/stage/`: `stage.cjs`, `record.cjs folder first last` (48/s, 720×1560, four parts in parallel), `look.cjs out.jpg x jump frames…`, `sweep.cjs`, `rest.cjs`, `chain.cjs play|quick|skip|pause`, `real.cjs`, `after.cjs`, `old.cjs`, `go.cjs`, `begin.cjs`, `film.cjs`, `mix.cjs folder pictures sound.wav`, `plan-play.json` + `hands.js`; env `TUBE=$PWD/tube.new.mp4 STILLS=$PWD/sn MOVIE=S/cut/mv`. `record`, `chain`, `real` press the real buttons `#play`/`#quick`; `go` and `begin` still tap the old places and are not needed any more. `unpack.sh stage/x.mp4 stage/folder` makes stills.

**APK build** (~5 s): `cd /home/user/bubblewoof/Game; ANDROID_SDK_ROOT=/opt/android-sdk bash scripts/build-android.sh /tmp/claude-0/s/518830892029/scratchpad/apk/Bubble-Wash-Kingdom-test.apk`; the existing APK (01:16 UTC) is outdated. `KingdomActivity.java` has the file allowlist (add the new video name).

**Docs/tests still to update:** `Game/test/ride.cjs`, `Studio/tests/offline.cjs` (:66, :96, :129–130), `story.cjs:20`, `scene.cjs:36`, `start.cjs`, `Studio/package.py:47`, `Studio/checkpoint.py:59-60,118` (don't run it unadapted, it overwrites CONTINUE-HERE.md), `Studio/gallery.py:61`, `HANDOFF.md:3,18`, `START-HERE.md:20`, `Status.md:16,25,35`, `COMPACT.md:3`, `Progress.md:7`, `SHA256SUMS`, `Studio/video-copy/README.md`; `Game/Play.html` export (~55 MB+, GitHub warns >50 MB, decide); test `setup.sh` once.

## 4. Errors and Fixes (this stretch)
- `taps.cjs` first failed at "Tab order" (first Tab landed on nothing) and then on an undefined name → fixed in the test script; afterwards all passed.
- `sit.py` v1: leftovers of the old feet, wrong light (hat colour measured), feet off centre; v2: see-through seam band, pads too white, hard rainbow edges; v3: proper crossfade, per-picture middle from his arm tips, gentler light, clean slide matched to the picture's light, rainbow continued upward → good; small pink loop at 232 removed with a larger clean-up radius.
- `ways.py` misaligned list (see above) → still to fix.
- User feedback to remember: exact copies only, no own ideas; classy, not messy; always say clearly what exists and show it; "Fix only these 3 things" in the laundry room, keep the rest unchanged.

## 5. Problem Solving / Check Results
- Start screen: `taps.cjs` at 360×720, 390×844 (47/34), 430×932 (59/34): 55 checks each, all **passed**, no page errors (names/roles: main "Bubble Wash Kingdom", buttons Play and Quick play, switch Sound). Earlier: 0.56 % difference to the PNG, no bars/seams on 8 screen sizes, animation leaves face/text untouched, **pass**.
- Room 2 (before the 3 fixes): at rest 0.88 % mean difference to the video, sweeps at rest/left/right/jump viewed, recording 1,990 pictures without errors, **pass**. Pictures 229–253 now differ from the video on purpose (paws).
- Girl film 228/228 and whirlpool 153/153 pictures identical (earlier, still valid).
- Join of the rooms: matching pictures found (see above).
- Not run yet: Room 2 with new buttons/ways and new jump while steering; new camera move; everything of Room 1; chain/real tests with the new start screen; repo tests; APK; no real phone ever.


## 6. News since these notes were first written (newest last)

- `room.js` now has a `Journey`: several room files one after the other. `index.html` lists them as `<video class="room" data-file="NAME">`. The second
  file is opened only while the first one runs. A room's `info.next` = pictures until the next room takes over; the change-over is a 5-picture blend.
- Buttons can have a way of their own in the file: `[t, x, high, [first picture, [x*4, y*4, nearness*1000, lean*1000, radius*10, ...]]]`.
  `ways.py` makes them for Room 2's bends (5.6 to 12.1 s). `wayview.py` draws them into the pictures.
- `pack.py OUT 0 361 numbers` puts new numbers into a finished file without encoding again.
- `stage.cjs`: `ROOMS=tube` or `ROOMS=tunnel,tube` chooses the rooms, `TUBE=` and `TUNNEL=` the files this browser can open (`.webm`),
  `STILLS=tunnel=folder,tube=folder` the stills, `ROOM=tube` the room that `look`, `sweep` and `rest` count their pictures in.
- `r2/still.py folder first last` makes stills straight from `pics/`.
- Room 1 uses the frame `HY=380` for him (he sits lower there); tools in `room1/`, workshop folder `r1/`.


## 7. Room 1: how it is made (workshop folder `r1/`, 331 pictures, 0..317 are shown, the rest is for the change-over)

- `first.py` → `start0.png` = first tall picture (864×1680, x -48..528, y -104..1016, K=1.5).
- `matfix.py` → `mat/NNN.png` cut-outs; `pose5.py` → `seat.npy`, `lean_real.npy`; `lean.npy` is all zeros on purpose (the river stays level).
- `flow.py` = the rules of motion: distance below the horizon r=y-283 grows by `C[t]*r^1.42` per picture, bend `SX[t]*BD(r)`, walls `wall()`.
- `ringfit.py`, `ringfit2.py` → `ringc.npy` (circles of the rainbow rings: ring, picture, x, y, radius of the yellow line), `ringp.npy` (their colours).
  Rings pass him at 186-188, 219-221, 237-239, 260-261, 276-277, 292-294.
- `badge.py` → `badge.npy` (the still "AI" sign, so that it is not copied outward).
- `tall2.py first last folder start startpicture` → tall pictures. What lies outside the video is carried along from the picture before by the
  rules of motion; rings outside are drawn with their own circle; he and the rings are never carried along.
- `calm.py det a b` → `det/` ripples of the calm water; `world.py look out.jpg pictures...` shows video | without him | steered left | right |
  jump; `world.py save part parts [first last]` → `cw/NNN.png` (world without him and his wake) + `cw/NNN_m.png` (M = what moves with him, S = where
  water is). `views.sh out.jpg size pictures...` = the same for several pictures at once.
- The video's own floating gold buttons reach him at pictures (`ARR` in `calm.py`): B 45 (left), C 60, D 70, E 82.5, F 94, G 103.5, H 114, I 120.5,
  J 128.5, K 137.5. Each bursts into gold there in the video: the game counts them there. A passes on the left (31).
- Water speed at him, per picture and /303²: 2.4e-4 (pictures 45-165), 4.3e-4 to 6.3e-4 later (Room 2: 6.0e-4). The trail's delay in `room.js` needs it.

**Last touches on Room 1's pictures** (each keeps the pictures before it in its own folder, so it can be repeated):

- `fin3.py` (above and below the video while a ring flies past, `ext_f2/`), `topwool.py` (knitted wall above the video), `leftedge.py` (`ext_l/`), `bottomfix.py` (water below the
  video), `cornerfix.py run` (lower right corner of pictures 13-50, `ext_k/`), `ringfill.py` (clean world 186-201 behind him at the first ring, `cw_r/`).
- `ringedge.py run part parts`, then `ringedge.py clean`: the strips left and right of the video at the six rings (`ext_r/`, `cw_e/`). The ring goes on along its own circle
  (`ringc.npy`), mirrored at the video's border; wall, foam and water behind it come from LaMa. Seen only when he steers.
- Then `pics.py part parts [pictures]` → `pics/` and `stage/sj/`, `pack.py stage/tunnel.mp4 12 331` → copy to `Game/web/art/tunnel.mp4`, `packq.py` → `stage/quick.webm` for the browser tests.
- `pack.py stage/tunnel.mp4 12 331 numbers` only writes new numbers. Numbers for the picture's edge and the change-over: `fade=[30,42]` (the wave runs out softly beside the
  video in the first pictures), `grow=1.12` and `flow=[1.105,-.4]` (he and the arches change size in step with Room 2 at the golden doorway).

## 8. The camera's way round him (`cam/`)

The owner's whirlpool video goes on after 6.375 s with a camera move past the knitted wall; only its scenery is used, never him. `mat*.py` cut him out, `fill.py`, `border.py`, `wall.py`,
`topmove.py` make the scenery without him, `tall.py a|b` the tall pictures `ext/154..206`, `topwall.py` the clean wall above the video in them (see below), `plan.py 8` → `figplan.json`, `way.npy` (where he sits and how far he is turned),
`node fig.cjs figplan.json fig part 2` → `fig/` (he, sitting, drawn from his own textures), `comp.py part parts [pictures]` → `out/154..217.png`, `cmpend.py` compares the end with Room 1,
`sound.py turn.wav` (whirlpool sound going over into Room 1's), `pack.sh` → `Game/web/art/turn.mp4`, `cut/turn.webm`, `cut/mv/turn/*.jpg`.

**The wall above the video** (`topwall.py`, 22 Dec, 05:00 UTC): the owner's own pictures 114 to 117 show the wall 130 px higher up than the start of the turn. `reg.py` fits them onto
picture 154 (`reg.npz`, needs `up16/` = pictures 114-117 sharpened with `../r1/sr.py general up16 1080 3 folder 114 115 116 117`). `topwall.py pieces 154|168|180|190` makes four wide pieces of
wall (`wall/`): 154 real, the others = what other pictures of the turn show, and above that the same knitting goes on in its own rhythm (one stitch = 36.7 px, lamps of the arch every 96 px),
without stars, comet and windows. `topwall.py all part parts` puts them above the pictures `ext/` (as they were: `ext_t/`). Then `comp.py`, `still.py` (`art/sits.webp`, `art/wall.webp`), `pack.sh`.
`art/wall.webp` is the same wall for the time he sits in the water: the camera stands still there, `story.js wall()` draws it above the film from picture 118 on.

## 9. The game's code since the old rooms are out (22 Dec)

- `base.js` small helpers, `swipe.js` the finger (class `Drag`), `gl.js` only what the ending needs, `sound.js` jump, splash, buttons, ending, `ui.js` panels and buttons, `room.js` films as
  rooms (`Film`, `Journey`, `FilmRide`, `FilmPaint`, `filmHud`), `arrival.js` the ending, `story.js` opening films, `front.js` start screen, `app.js` screens.
- `FilmPaint.warm()` uses every way of painting once before the start; without it the phone stands still for half a second at the first room change.
- The stage for the ending binds `yarn` (0), `return` (1), `nest` (2).
- Time's up keeps the picture where the time ran out; Pause the exact place.

## 10. Recording and tests

- `stage/plan.py` → `plan-play.json` (one swipe for each row of buttons, from the numbers in the two room files). `record.cjs folder first last` in four parts:
  `STILLS=tunnel=r1/stage/sg,tube=r2/stage/sn MOVIE=cut/mv` where `sg/` and `sn/` are the pictures unpacked from the game's own mp4 files
  (`ffmpeg -i tunnel.mp4 -start_number 0 -q:v 2 sg/%03d.jpg`). `DRY=1` rehearses without pictures. 2620 pictures at 48 a second.
- `mix.cjs folder 2620 out.wav` needs `aud/NAME.wav` (sound of the five films: `ffmpeg -i NAME.mp4 -vn -ac 2 -ar 48000 aud/NAME.wav`).
- `ending.cjs out.png` = ending and start screen at fixed moments, for comparing two versions (`WEB=` other game folder). `panels.cjs`, `door.cjs`, `hitch.cjs warm`, `chain.cjs play|quick|skip|pause|rooms`.
- `again.cjs`: open videos through the ride's end, Play again, Pause → menu → Play, Time's up → Play again.
- `lazy.cjs none|busy|stuck|slow|one|fail|wait|lost|noturn|late`: difficult phones in real time (what each word means stands at its top). A weak phone that cannot hold two big films open: at the golden
  doorway the first film closes after at most a second, its last picture stays, the second one opens and goes on (`Journey.step`, `Film.held` in `room.js`).
- **The last pictures of Room 1's file must never be seen.** The door is picture 306 of the file (`next`). The file has 319, only for the change-over, and from 311 on the world without him is not finished
  (his splash is cut off there: one sees where he was). So: if the next room does not move yet, the picture and the clock stay at the door (`PAST`, `Film.still`, `Journey.time`), the change-over goes
  as fast as the new film runs however busy the phone is, and the old film stops at 310 (`Journey.cross`). `lazy.cjs` reads the number in every picture shown and says FAILED if one is over 310.
- `node Game/test/ride.cjs` (rules, 63 of 63 buttons can be reached at 24 to 120 Hz), `node Game/test/files.cjs`, `Game/test/FirstBytesTest.java` (command in `README.md`).

## 11. On the phone

- The web view takes the file's size from `stream.available()`, **skips to the beginning of the asked range itself** and reads until the stream ends (Chromium,
  `components/embedder_support/android/util/android_stream_reader_url_loader.cc` and `input_stream_reader.cc`). So `shouldInterceptRequest` answers 206 with
  `Content-Range`, but hands over the file from byte 0; `FirstBytes` only ends it after the part.
- Videos open at once: start screen 3, girl film 4, whirlpool 3, camera 2, ride 2 (`stage/again.cjs` prints it).
- **A simulated phone** (free, for checking the app in Android's real web view) is in `phone/`: `all.sh` does everything in one go. Its steps: `get.sh` (loads it, 2.5 GB), `start.sh`
  in the background, `first.sh` once, `look.sh` (a copy of the app that can be looked into, only for there), `ready.sh` after every start, `node ride.cjs 90 2 one` (plays Quick play, takes
  pictures), `see.cjs 'BW.app.mode'`, `bytes.cjs` (do all parts of the films arrive right?). No KVM here, so it is slow: Android needs 5 to 12 minutes to start, the game about 2.
  It is also shaky: its processor makes mistakes, even small commands inside it crash now and then. A crash there says little about the game.
- What makes it work there (all in the scripts): the watchdog's time limit is raised (else Android restarts itself), services that crash without end are switched off (Bluetooth, media storage …),
  the app comes by `adb push` and `pm install` (a direct `adb install` breaks off). The simulated processor miscalculates a checksum in the web view's own engine (V8
  `Snapshot::VerifyChecksum`), so no web page would open: a copy of the web view that steps over this one test is laid over the original.
- **The whole ride runs there from start to end** with `start.sh swangle` (22 Dec, 07:57 UTC: camera turn, Room 1, golden doorway, Room 2, "Home safe!"), about ten times slower than real.
  With `swiftshader`, the other drawing program, the whole emulator stops as soon as the big film is drawn (exit 139, five times out of five). That is no fault of the game.
- The pictures `ride.cjs` takes through the web view's debugging door only show the upper sheet (clock, buttons, panels). What the phone really shows: `adb exec-out screencap -p`, which `ride.cjs` uses
  as soon as the first ones are empty. When the phone's own windows take the screen the game goes to Pause, as it should; `ride.cjs 60 1 one on` goes on with the same ride.
- **A pale veil over the picture and dark boxes behind the panels there are the simulated phone's fault, not the game's.** Its pretended graphics chip fails with the soft shadows of the panels (what stands
  there is 63,63,63,63, the filler of untouched graphics memory). Checked with `phone/gpu.cjs`: the same browser version 113 on this computer, also drawing in the graphics process like Android, and
  the newest version draw every screen right with the graphics path. It goes away there once somebody has read the canvas back (then the processor draws it).

## 12. The three new worlds: one film, `ride.mp4` (23 Dec). Sections 3, 7 and the two-room parts of 10 are about the old rooms (kept in `Studio/old-rooms/`)

**What happens when** (30 pictures a second, 563 pictures = 18.77 s; the approved video is the measure, picture for picture):

| pictures | what |
| --- | --- |
| 0..126 | rainbow world. 87 the blue light turns on far away, 119 it races, 127 the ring of blue light sweeps over him (burst of stars, `magic`) |
| 127..201 | blue world, one ring of light bulbs |
| 202..308 | the smash, not steered (`hold`): 202 he is led to the middle, 215 coins, 231 boost, 248 leap, 255 hit, 258 it bursts, slow motion until 275, 288 through the steel ring, 308 back at his place |
| 308..521 | purple world: calm, 382.. the drum spins (from there ride picture k = film picture k - 201.61) |
| 522..562 | the round door, led to the middle, then the ending |

**One packed picture** (1920x1088): main 1272x864 (turned by 90 degrees) at 0,0; low 576x176 at 8,880; top 576x112 at 600,880; clean (without him) 520x646 at 1288,8; him (his cover) 405x418 at 1288,662; mask 144x179 at 1704,662 (what belongs to his wave); slide 144x179 at 1704,849 (where water is);
the picture's number at 1704..1888 x 1040..1056: 10 bits + parity. Coordinates everywhere: the approved picture 480x848; the big sheet shows x -48..528, y -104..1016.

**The numbers** (`nw/g/info.py` -> `info.json`, in the film's comment): `buttons` [second, x, height, way in the distance]; `pose` for each picture: his place, direction of the water, far point, speed of the water; `hold` [from, in the middle at, free at]; `giants` the big coin burst of the smash; `wake` where his old wave ends behind him;
`splash` [from picture, red, green, blue]: colour of the water he throws up (the splash pictures come from turquoise water, in the pink river they must be cream); `marks` 1 = the game draws KLING's two marks fixed on the glass (they were taken out of the film, else they would move when he steers). Only numbers changed? `nw/g/remux.sh`, 5 seconds.

**Learnt here:**
- A straight edge between the film and what is drawn on beyond it shows as a line across the water. Let the edge run along the cheapest way through the ripples (`edge2.py`), change the colours over a wide way, never fill with a mirror image (V shapes).
- What is behind him in the film (the round door with its 16 bulbs) must be drawn from its geometry (`doortrack.py`, `doorfix.py`), filled-in water runs along and smears it.
- Two films that run a moment apart show him double while they change over: `story.js apart()` measures it, `app.js` then changes over in .05 s instead of .16 s.
- `chain.cjs` reads the glass from outside and sometimes meets an emptied buffer ("darkest 4"); `dark.cjs` reads directly after the drawing: nothing darker than 103 of 255 in the whole ride.
- Tests of 23 Dec, 10:49 UTC, all good: `Game/test/ride.cjs`, `files.cjs`, `FirstBytesTest`, `chain.cjs play|quick|skip|pause|all`, `lazy.cjs none|stuck|slow|busy|lost|noturn|late`, `dark.cjs`. Clock and film never more than .024 s apart.

**Recording** (2 minutes for 45.2 s, 60 pictures a second): `export RIDE=nw/g/quick.webm STILLS=ride=nw/pk STILL=png MOVIE=cut/mv` (without the workshop's `pk/`: `STILLS=ride=nw/sn`, no `STILL`), four times `node r2/stage/record.cjs nw/rec/play FROM TO` side by side (0 1290, 1290 1760, 1760 2230, 2230 2712),
then `AUD=r2/stage/aud node r2/stage/mix.cjs nw/rec/play 2712 nw/rec/play.wav`, contact sheets with `nw/g/recsheet.py`.

**Free helpers used, with their sources:** ISNet cut-out (npm `@imgly/background-removal-node`, `nw/build.sh` fetches it), LaMa fill-in (if huggingface is not reachable: `https://registry.npmjs.org/@fytbob/ai-models/-/ai-models-1.0.0.tgz`, in it `package/models/lama_inpaint.onnx`,
sha256 ef3973c7704d46ffebf247b4d985ecb9d562c01cfeb1517e1d2df22f3d77475e), Real-ESRGAN general for sharpening (`models/general`), OpenVINO (`pip install --target pl_ov openvino`, then rename every folder with `telemetry` in its name to `_telemetry_off...`, so that it reports nothing).

**The app without dl.google.com:** some sessions may not load Google's Android tools (error 403). `get-tools-ubuntu.sh` takes them from Ubuntu, Google's storage and Maven Central; the app 1.4 was built that way (59.8 MB; its Java part is the one of 1.3, not a line changed).
