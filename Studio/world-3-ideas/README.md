# What should World 3 be? (ideas, NOT in the game)

## The way the owner went (23 Dec, 00:00 UTC): World 3 is THE DRUM

The owner's measure, word for word: "I want something that the three worlds connect together beautifully and goes with the laundry machine when the pink character gets thrown in laundry machine in the very begginging of my game". Then, after seeing the page
`you-already-made-this.jpg` (the owner's own older KLING films inside the drum and of the golden door): "Can I have the prompt for kling to make this".

- **The story:** one wash. He goes in through the round door; World 1 = wash (wool, foam), World 2 = rinse (clear water, socks), World 3 = spin (the drum, its lights are like stars), then the round door opens and he comes home. `one-wash-one-adventure.jpg`
- **What ties the worlds together:** the round door (golden arch, golden ring, golden door), the rainbow ring and trail, the stars (the girl's lamp, neon stars, the star on the door), wool and laundry (his blanket, the knitted walls, the socks), same toy, seat and camera. `what-the-worlds-share.jpg`
- **For KLING, two videos of 5 seconds (480p):** `how-to-make-world-3.jpg` shows which picture goes where.
  Video 1 = first half: `Studio/for-kling/world-3-start-picture.png` -> `world-3-drum-video-1-end-picture.png`, prompt `world-3-drum-video-1-prompt.txt`.
  Video 2 = second half: `world-3-drum-video-1-end-picture.png` -> `world-3-drum-video-2-end-picture.png`, prompt `world-3-drum-video-2-prompt.txt`.
- **Words:** the owner was confused by "end picture" ("Is that the end of level 3 or world 3? I'm confused."). Say "first half" and "second half of World 3", "starts here" and "ends here". Level and world are the same thing.
- **Tools** (all in `tools/`): `tiles.py` (single pictures out of the small sheets in `Studio/guides`, four times larger), `layspin.py` + `lock.py` with `jobs4.json` / `prompts4.json` (the drum), `tidydrum.py`, `laundry.py` (blanket and sock of the opening film),
  `laydoor.py` + `jobs5.json` (the door), `tidydoor.py` (takes out the lilac lumps the painter invents in the water, water blue at the sides and golden in the middle), `putat.py in out .4715 .7305 .5005 1` (his exact pixels in exactly the place of the start picture), `journey.py` (the pages, `page-*.json`; put the two finished pictures in for `W3SPIN` and `W3DOOR`).

The three ideas below came before that. The castle is not used now; the Kingdom of Lost Socks stays a possible idea for later.

# The three ideas from before

The owner, 22 Dec, 22:56 UTC, word for word: "I'm just trying to figure out what the third world should be on the next one. I don't know what it should look like, and I'm having difficulty trying to figure out what it should be."

**Nothing of this is in the game. Build World 3 only after the owner has chosen and has sent the finished KLING video.**

| Picture | Idea | Score I gave |
| --- | --- | --- |
| `1-kingdom.jpg` | **The Kingdom of Lost Socks** (my pick) | 9.5 |
| `2-dryer.jpg` | The Golden Dryer | 8.5 |
| `3-meadow.jpg` | The Fresh Meadow | 7 |
| `Studio/guides/rinse.jpg` | The Bubble Cavern (the owner's older KLING video) | 7 |

`overview.jpg` shows World 1, World 2 and the first screen above the three new ideas. `first-rough-look.jpg` was the very first try (sent at 23:15 UTC). The versions of picture 1 and of the overview that the owner got at 23:25 UTC still had two doors
on top of each other; here the upper door is a big golden window, so there is one gate, and the gold buttons on the river are the real ones from World 1.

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
Weak point: a dryer is dry. His splashes and his water ride belong to the game, and they would have to go or look wrong. It would make a very good World 4, right before the ending.

## 3. The Fresh Meadow

Fabric softener always smells of "spring meadow", so here it is: hills of green wool, felt flowers, clean sheets on the line. Very fresh and very different. Weak point: it looks younger and less precious than the other two worlds.

## 4. The Bubble Cavern

Pretty, and there was once a finished video of it. But it is turquoise water and foam again, so after World 2 it does not feel like a new place.

## For KLING (version 4.5 Preview, facts checked 22 Dec, 23:00 UTC on fal.ai, runware.ai and creaa.ai, not in the owner's own app)

- Start picture: `Studio/for-kling/world-3-start-picture.png` (the last picture of World 2). End picture: `Studio/for-kling/world-3-kingdom-end-picture.png` (the kingdom, with him exactly
  where World 2 ends; not the same picture as `1-kingdom.jpg`, where he sits lower so that one sees more of the sky). Prompt: `Studio/for-kling/world-3-kingdom-part-1-prompt-5-seconds.txt`.
- 5 seconds, 480p ("Draft Mode"). World 1, World 2 and the whirlpool film are 480x848 too. 480p costs a third of 1080p or less there. There is no 720p and no field for a negative prompt.
- KLING's own advice: start and end picture as alike as possible, otherwise it may cut. The toy and his rainbow are therefore the same pixels in both (measured: rainbow difference 0, toy 0.26 of 255 on average, only at his edges), his white wake has the same shape.

## How the pictures are made (free, tools in `tools/`)

FLUX.2 klein 4B (Apache-2.0: the pictures may be used in a paid app) on the processor, about 1 to 2 minutes per step. The painter and any other big model do not fit into 16 GB together: one after the other.
All paths in the tools point to the scratch folder of the session that made them. In a new session first: `sed -i "s#/tmp/claude-0/s/248242175845/scratchpad#<your scratch folder>#g" tools/*`

1. `install.sh`, `get.sh` (model, 12 GB), `words.py` (description to numbers, `prompts1.json` and `prompts2.json`), `paint.py` (the picture, with the owner's own pictures as reference), `up.py` (to 1080x1920).
2. The painter's own toy is never used. `key.py` cuts the owner's toy out of the start picture (`him.png`), `put.py` / `putat.py` put him and his rainbow on top. `flag.py` cuts the sock of the opening film (`flag.png`), `button.py` a gold button
   of World 1 (`button.png`).
3. `fixcastle.py` makes the upper door a window and swaps the painted coins for the real buttons (result: `kingdom-painted.jpg`, the kingdom without his exact pixels).
4. The end picture for KLING: `endpic.py kingdom-painted.jpg end.png 159 538 206 128`. The idea picture: `putat.py kingdom-painted.jpg out.png .5625 .8055 .5028 1.03 538 206 128`. Overview: `sheet.py sheet.json overview.jpg`.
5. `fixmeadow.py`, `crop.py`: small repairs of ideas 2 and 3. `lay.py` + `lock.py` (a rough layout that the painter has to follow) were tried and not used: the picture followed the rough layout too closely and got hard edges.
