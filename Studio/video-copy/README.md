# Video copy: the owner's videos as the game

The world of the ride is the owner's own footage. He, his trail, the splashes and the gold buttons are live layers on top.
At rest the game shows the video as it is; only when he is steered or jumps do the layers move apart.

## Swapping a video

| File in `Game/web/art/` | What it is | How to swap |
| --- | --- | --- |
| `landing.mp4` | girl with the laundry, washer | put in any H.264 video, any length. Nothing else to do |
| `whirlpool.mp4` | whirlpool, only while he sits | same; if the last picture changes, make `turn.mp4`, `sits.webp` and `wall.webp` new too |
| `turn.mp4` | the camera moves round him (2.7 s) | made by `cam/` from the owner's whirlpool video; ends on the first pictures of ROOM 1; `cam/still.py` makes the pictures that belong to it: `sits.webp` (its first picture) and `wall.webp` (the wall above the film while he sits in the water) |
| `tunnel.mp4` | ROOM 1, the rainbow tunnel | a new room video has to be prepared once (below); the game itself stays the same |
| `tube.mp4` | ROOM 2, the laundry tube | same as ROOM 1 |

An opening film is cut without re-saving a single picture:

    ffmpeg -i Studio/originals/whirlpool-full.mp4 -an -c:v copy -t 6.20 pictures.mp4      # exactly 153 pictures
    python3 cut/same.py …                                                                # proves that they are equal

A room file carries its own numbers (his seat, buttons, rings, clock) as a comment `BWROOM{…}BWROOM`. A video without them shows
"This video has not been prepared as a room yet."

## Preparing a room (`room1/` for the rainbow tunnel, `room/` for the laundry tube)

`setup.sh /work/folder` puts the tools and the pictures of the video in place on a new machine. Every picture is one file per step.

1. `sr.py` sharpens (`up/`), `rl.py frame()` mixes that with the untouched video and keeps the video's colours.
2. `mat4.py`, `mat4p.py` cut him out (`mat/`), `pose*.py`, `lean`, `seat.npy` measure where and how he sits.
3. `extv.py`, `extfix.py` make the picture taller for phones (`ext/`, 864×1680 = x −48…528, y −104…1016).
4. `clean.py`, `behind.py`, `foam.py`, `drop.py` make the world without him (`cw/`, x −48…528, y 300…1016).
5. `plan.json` holds the clock, the giant buttons, the rings and the small buttons.
6. `pack.py tunnel.mp4 12 331` (ROOM 1) and `pack.py tube.mp4` (ROOM 2) pack all layers side by side in one 1920×1088 video. `Game/web/room.js` knows the same layout.

## Checking (`stage/`)

`stage.cjs` opens the real game in a browser and steps it picture by picture. `rest.cjs`, `secs.cjs` compare with the video, `sweep.cjs`
steers through every picture, `chain.cjs`, `hitch.cjs` and `real.cjs` run in real time, `front.cjs` shows the first screen, `panels.cjs` Pause and Time's up,
`ending.cjs` the ending, `door.cjs` the golden doorway. `plan.py`, `record.cjs` and `mix.cjs` make the recording of someone playing.
The rules without a browser: `node Game/test/ride.cjs`. More about each step: `NOTES.md`, sections 7 to 10.

## Free tools used, all allowed for paid apps

Real-ESRGAN general v3 (BSD-3-Clause, in `models/`), BiRefNet lite and BiRefNet-matting (MIT, ONNX versions on Hugging Face, put as
`dl/m_lite/model.onnx` and `dl/m_matte/model.onnx`), LaMa (Apache-2.0, `lama_fp32.onnx` by Carve on Hugging Face, as `dl/m_lama/model.onnx`),
OpenCV (Apache-2.0), ONNX Runtime (MIT), FFmpeg. They run only while preparing. None of them is inside the app.
