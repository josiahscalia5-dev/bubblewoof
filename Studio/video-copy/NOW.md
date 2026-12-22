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

## WHERE I AM RIGHT NOW (22 Dec, 14:10 UTC): four things are open at the same time. The tools are all in this folder

**A. Strips above and below the girl's video (point 5 below), painted by the free film painter `vace/`** (Wan2.1-VACE-1.3B + Self-Forcing, both Apache-2.0; runs on the processor, about 6 minutes for 41 pictures).
   - Why: the opening films are 480x848, the owner's phone is taller; the parts above and below were a blurred mirror image. New: `landing.mp4` and `whirlpool.mp4` become 720x1680 pictures (film x 0..480, y -104..1016).
     `Game/web/story.js frame()` can already show such tall films (`TALL`), not tested yet.
   - Start the painter: `cd vace; bash install.sh; nohup ../sd/env/bin/python -I serve.py 4 > serve.log 2>&1 &`, then `python3 -I chain.py top` and `python3 -I chain.py low` (they go on where they stopped, write
     `strip/top/NNNN.png` 480x104, `strip/low/NNNN.png` 480x168 and check sheets `strip/<side><first>.jpg`; pictures 1..228 = girl, 229..398 = whirlpool.mp4 1..170). install.sh still lacks the download of
     `lora/self_forcing_dmd.pt` (from `gdhe17/Self-Forcing/checkpoints/` on Hugging Face, 5.7 GB).
   - Afterwards: pictures 1..40 get the still strips of `sd/` (`t/top.png`, `bot.png`), sharpen the strips (`bridge/wide.py sharp()`), join with `open/up/NNNN.png` (720x1272) with a soft seam, pack like `open/pack.sh`.
**B. Room 1's gold buttons and outer edges**: all buttons that fly in the hidden background are whole and sharp again (`room1/btnfit.py`, `world.py`, `pics.py`, done for pictures 12..141). The outer edges (seen when he steers far to one side)
   are repaired with the film painter by `edge/edge.py` (`job L|R`, `look`, `join`, `see`): left edge pictures 33..53 (glass tube, golden cloud) DONE and joined into `r1/ext` and `r1/cw`; right edge pictures 81..128 (big lamp arch that melted) is being painted.
   The painter works in groups of four pictures (first picture alone, then a+1..a+4 ...): known and unknown pictures must not meet inside a group, or the group comes out washed. Then: `cd r1; python3 -I pics.py 0 1 33 34 .. 128` (part parts pictures) and
   `ROOM_VIDEO=<repo>/Studio/originals/room1-rainbow-tunnel.mp4 python3 -I pack.py stage/tunnel.mp4 12 331`, copy to `Game/web/art/tunnel.mp4`; `packq.py stage/quick.webm 12 331`.
**C. The small gold buttons of the ride**: new crisp round button in `Game/web/art/bits.webp` (tools `coin/`), and `room.js` lets them fly past solid and all the way out of the picture (`along`, `place`, `each`, `live`, `front`, `TOUCH`). Done, looked at, `Game/test/ride.cjs` and `files.cjs` pass (score 143).
**D. Laundry room** (`gold/gold.py`): works on the finished film picture by picture. IMPORTANT: it starts from the film as it was before (`gold/tube.first.mp4` = `git show 294b188:Game/web/art/tube.mp4`), never from a film it already made.
   DONE and looked at: crisp gold on the three big buttons (`giants.npy`), all rings strong warm gold (`warm`, `plain` + `plain.npy`, thin ring `thinp.npz`), faint standing lines out of the water (`still.py` makes `still.npy`),
   brown glassy shapes beside him replaced by calm water (`blob()` + `blobs.py`, `lamp.npy`). Open: the bottom of the picture just after he swam over the big button (pictures 125..139, `low.py`, painted by the film painter),
   single pictures with a hard sandy patch at the bottom (100, 160, 196, 331, 345), the strip above the video where a ring leaves the picture (36, 51, 114, 129, 159, 168, 174, 207, 243, 315, 357: small, short).
   Look: `phone.py` (as on the phone), `foot.py` (bottom), `head.py` (top), `big.py` (before/after); make: `python3 -I gold.py make new.mp4`, copy to `Game/web/art/tube.mp4`.
**After that**: all tests (`Game/test/files.cjs`, `ride.cjs`, `stage/chain|lazy|again|ear`), new app (`Game/scripts/build-android.sh`), new recording, send both, renew `Studio/for-chatgpt`, `NOTES.md`.

## The points one by one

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
**Second recording from the owner's phone (12:18 UTC, with the new app; it shows private things at its end: never into this repository). The owner's words:**

> I do think there's a couple things, like the very beginning of the girl, where I think the screen, it just looks like the video's not fully fitting into my phone. It looks like some of it's cut off in the
> very beginning with the girl. [...] at 0.20 where it changes into the real game. But see how the world and then the video 0.20 where he first lands into the new world and he's about to go through the new
> world with the actual game besides from the video. I want to make it somehow where we can fix that at 0.20 about and make it where he lands into the new world from the video, but then when he starts
> swimming through the real world, the real game, somehow make it where the real game and the video doesn't look like it's cut off. And make it connected where it looks clean. And same for the rest of the
> game, if there's any issues that I just mentioned right now.

4. [x] **0:20 = the second half of the camera turn: done (12:58 UTC), picture sent to the owner.** Before, Room 1's world was laid over the film's world with a soft upright edge: it looked like a wipe. Now there is one
      wide picture of the place (film's wall and window | a painted piece | Room 1's first picture, without his wake), and the camera swings over it as over one real place; his wake grows behind him while he starts
      to swim; the water goes slowly from turquoise to the game's blue; the drawn him bends into the real him without a double outline. `turn.mp4` has 72 pictures now (3.0 s, before 64). Tools: `bridge/` (order:
      `canvas.py`, `paint1.py`, `calm0.py`, `wall2.py`, `cam/topwall.py all i 3`, `cam/comp.py i 4 154..180`, `sign.py`, `wide.py 1`, `way2.py` + `cam/fig.cjs`, `swing.py i 4`, `cam/sound.py turn.wav`, `cam/pack.sh`).
5. [ ] **The girl's video fills the whole phone** (in work now): all opening pictures (228 girl + 170 `whirlpool.mp4`) are sharpened like the rooms (`open/up.py` -> `open/up/`, 398 done), and above and below them comes real scenery
      instead of the blurred mirror image. Content untouched. What the camera shows a moment earlier or later goes there (camera's way: `open/cam.py` -> `open/cam.npz`), only the rest is painted with the free painter (`sd/`,
      dreamshaper-8-inpainting + LCM, licence CreativeML OpenRAIL-M: results may be used in a paid app). The new films are to be 864x1680 like `turn.mp4`; then `story.js frame()` shows them without `runOn` and `wall`.
**Next message of the owner (12:26 UTC), word for word:**

> And also make sure that the entire game, you know, the yellow coins when the pink character tries to go by them or whatever, the yellow coins. Make sure the yellow coins look okay, not blurry, and make sure
> it looks 100%. No glitches or it doesn't look messy. [...] Like I said, I don't want to ruin the game. I just want to make it where maybe there's like something that tries to stop the pink character, or
> maybe there's like an enemy or something that, you know, users obviously playing the pink character and throughout the game, maybe they have to be careful and watch very closely through the whole game where
> the pink character swimming through. [...] something might make it where it might cause the pink character to lose the game and then users have to start over the level.

7. [ ] **Gold buttons ("yellow coins") sharp**, clean and without glitches in the whole ride: when they come near, when he passes or takes them (`room.js` `coin()`, `front()`; the videos' own buttons too).
8. [ ] **Something he must watch out for** (enemy or obstacle) in both rooms, in the look of the owner's world; steer round it or jump over it; touching it loses the game: friendly panel, start the ride again.
      **WAIT FOR THE OWNER'S YES before building it.** Owner, 22 Dec, 13:08 UTC, word for word: "Well, first tell me what enemy or whatever that tries to stop the main character succeeding in the level.
      First tell me what you think it should be before doing it." "That main character, the pink character." My idea (the grumpy lint monster) and the picture I sent at 13:12 UTC: `Studio/enemy-idea/README.md`.
      Until the yes: go on with the other points.
      **Owner's answer, 22 Dec, 13:18 UTC: "I'm not sure about the enemy yet. I will let you know."** So it is ON HOLD: no enemy in the game, do not ask again and again, wait until the owner speaks of it.
      Must not ruin the game: nothing else changes.
**Third message (12:31 UTC), word for word, about pictures of the end of the laundry room (last 2 s of the ride):**

> make sure that that gold reins [= rings], you know, like where he's swimming through, make sure that the gold reins look, the color looks good. It looks like my approved video, and also just looks good in general.
> Make sure that it looks like a good color. Make sure it doesn't look like faded, the color, and just make sure everything looks, the entire game looks good. Where the main character swims, through. Make sure
> every little detail is very, very important to me. So make sure every little even small thing that doesn't look right to you, please fix it, so it doesn't look messy for my game.

9. [ ] **Gold rings of the laundry room** (and the lamp arches of Room 1): colour strong and warm as in the owner's approved video, not faded or brown when they come near and pass, also above and below the video.
10. [ ] **Go through the whole ride picture by picture at phone size** and repair every small thing that is not clean.
**Fourth message (12:44 UTC), word for word:** "Make sure you're saving everything every 5 minutes to my GitHub repository and for my other Claude account that has credits, just in case I run out of credits on
here. And when I say continue on my other Claude account [...] just automatically, from the word continue, automatically continue on where we exactly left off on here when I run out of credits."

6. [ ] Checked in the recording: golden doorway (Room 1 to Room 2) and the way into the ending look clean on the phone.
