# What should World 3 be? (ideas, NOT in the game)

The owner, 22 Dec, 22:56 UTC, word for word: "I'm just trying to figure out what the third world should be on the next one. I don't know what it should look like, and I'm having difficulty trying to figure out what it should be."

**Nothing of this is in the game. Build World 3 only after the owner has chosen and has sent the finished KLING video.**

| Picture | Idea | Score I gave |
| --- | --- | --- |
| `1-kingdom.png` | **The Kingdom of Lost Socks** (my pick) | 9.5 |
| `2-dryer.jpg` | The Golden Dryer | 8 |
| `3-meadow.jpg` | The Fresh Meadow | 7 |
| `Studio/guides/rinse.jpg` | The Bubble Cavern (the owner's older KLING video) | 7 |

`overview.jpg` shows World 1 and World 2 beside all of them.

## 1. The Kingdom of Lost Socks, and why it fits

- The game is called Bubble Wash **Kingdom**, and the first screen shows a castle on a cloud under a big moon. So far nobody ever gets there. World 3 is that place.
- Everybody knows that washing machines make socks disappear. In World 2 socks and shirts float past him. World 3 is where they all go. That is the "oh, this makes sense" moment.
- The flag on the castle is the red and white sock from the opening film (it goes into the washer together with him). In the ending it can lie in the girl's basket again: he brought it home.
- World 1 is a closed pink tunnel, World 2 is deep blue water. World 3 is wide open: night sky, moon, clouds of foam. That feels new, and the pink toy and the gold buttons stand out strongly on dark water.
- The warm golden gate leads on to the ending: through the gate, home into the basket.

How it could go on (three pieces of 5 seconds): **1.** through the golden ring onto the moonlit river, the castle ahead. **2.** through the golden gate into the great hall: knitted carpets, golden lamps, a big heart of gold buttons on the water.
**3.** a last slide toward warm golden light, straight into the ending. In play he could collect lost socks beside the gold buttons (only an idea).

What may be hard: KLING has to get from bright blue to night blue in 5 seconds without a cut. That is why the golden ring is the door, and why the end picture has him in exactly the same place and size as the start picture.

## 2. The Golden Dryer

After Wash and Rinse comes Dry: a warm golden world inside the dryer, clouds of cotton, towels flying like magic carpets, sunbeams through the holes of the drum. The logic is strong and the ending follows by itself (the girl opens the dryer).
Weak point: a dryer is dry. His splashes and his water ride belong to the game, and they would have to go or look wrong.

## 3. The Fresh Meadow

Fabric softener always smells of "spring meadow", so here it is: hills of green wool, felt flowers, clean sheets on the line. Very fresh and very different. Weak point: it looks younger and less precious than the other two worlds.

## 4. The Bubble Cavern

Pretty, and there was once a finished video of it. But it is turquoise water and foam again, so after World 2 it does not feel like a new place.

## For KLING (version 4.5 Preview, facts checked 22 Dec, 23:00 UTC on fal.ai, runware.ai and creaa.ai, not in the owner's own app)

- Start picture: `Studio/for-kling/world-3-start-picture.png` (the last picture of World 2). End picture: `1-kingdom.png` (the same file as `Studio/for-kling/world-3-kingdom-end-picture.png`). Prompt: `Studio/for-kling/world-3-kingdom-part-1-prompt-5-seconds.txt`.
- 5 seconds, 480p ("Draft Mode"). World 1, World 2 and the whirlpool film are 480x848 too. 480p costs a third of 1080p or less there. There is no 720p and no field for a negative prompt.
- KLING's own advice: start and end picture as alike as possible, otherwise it may cut. The toy, his rainbow and his wake are therefore the same pixels in both.

## How the pictures are made (free, tools in `tools/`)

FLUX.2 klein 4B (Apache-2.0: the pictures may be used in a paid app) on the processor, about 1 to 2 minutes per step. `install.sh`, `get.sh` (model, 12 GB), `words.py` (description to numbers), `paint.py` (first picture, with the owner's own pictures as reference),
`key.py` (cuts the toy out of the start picture), `lay.py` (rough layout with him in exactly his place), `lock.py` (makes one picture of it, the toy stays untouched), `up.py` (1080x1920), `put.py` (his original pixels on top), `flag.py` (the sock of
the opening film as a flag), `sheet.py` (overview). The painter and any other big model do not fit into 16 GB together: one after the other.
