# Video copy: the two Kling videos as a playable ride

The owner's final instruction (21 December): Room 1 is the knitted rainbow tunnel video and Room 2 is the
laundry tube video. The game must be an exact copy of both, but really playable. The world is the video's
own footage. He, his trail, the splashes and the gold buttons are live layers on top.

**Status: only three still moments of Room 2 exist (0.92 s, 2.46 s, 6.21 s). They wait for the owner's OK.
Nothing here is in the app yet.** Do not build the rest before that OK.

Order of the level: opening movie, Room 1, golden doorway, Room 2. The old bubble cavern and the slow gold
tunnel are dropped.

## How one moment is made
1. `sr.py` sharpens the frame. `lib.py` mixes that with the untouched frame and keeps the video's colours.
2. `matte.py` cuts him out.
3. `extend.py` makes the picture taller for phones. The extra strips come from the frames just before it.
4. `plate*.py` make the world without him, his trail or the splash. The clean stream comes from frames 133
   and 134, where he is in the air. `behind.py` takes out only him.
5. `layers.py` splits the frame into world, trail and him, then checks that they add up to the frame again
   (largest error 3 of 255).
6. `game/ride.js` draws the layers live: swipe sideways to steer, swipe up to jump.
7. `shot.cjs` takes pictures, `pair.py` compares them with the video, `boards.py` lays them out.

Set `BW_WORK` to a folder holding `pylib` (OpenCV), `dl/m_general`, `dl/m_matte`, `dl/m_lama` and `room2/n`
(every frame of the video as `000.png`…), and `BW_REPO` to this repository. Run the tools inside
`$BW_WORK/room2`. The frame numbers and rates used so far:

    extend.py 22 324 .0003 .00036 .0004 5
    extend.py 59 324 .00023 .00027 .00045 6
    extend.py 149 324 .0005 .0005 .0005 4

## Free tools used, all allowed for paid apps
- Real-ESRGAN general v3, BSD-3-Clause (sharpening)
- BiRefNet matting, MIT (cut-out)
- LaMa, Apache-2.0 (filling in water)
- OpenCV, Apache-2.0, and ONNX Runtime, MIT

These run only while preparing pictures. None of them ships in the app.

## Known gaps
- When he is steered off the middle, small flaws show in the water where the video had him.
- Only still moments so far: no motion, no collecting, no phone test.
- The videos carry a "KlingAI 4.5 Preview" mark and an "AI" badge. They are left in on purpose. Ask the owner
  for clean downloads, and have the commercial rights checked before publishing.
