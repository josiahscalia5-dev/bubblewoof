# Really new scenery for World 1 and World 2, inside the washing machine (23 Dec, NOT in the game)

**Why:** the owner, 23 Dec, 00:16 UTC: "I want to make the 3 worlds looks like the scenery that would look like if the pink character inside the laundry machine." After the test with new walls behind the old films, 00:35 UTC: "I don't really like part 1, and I like part 2 or
World 2, but just so-so." So World 1 gets really new scenery, World 2 a better one. Nothing in `Game/` changes before the owner has said yes.

**The measure:** the last picture of the owner's own opening film (picture 228 of `Game/web/art/landing.mp4`): silver drum with rows of small holes and golden reflections, glowing turquoise water, white soap foam, clear bubbles, his purple blanket, the blue and white checkered shirt,
the red and white sock, the round glass door. `inside-the-machine-without-him.png` is that picture with him taken out by the free painter: it is the reference for every new picture.

**Three looks for World 1**, one for World 2:

| | Look | In one sentence |
| --- | --- | --- |
| 1 | The Big Wash | a fast turquoise river through the giant silver drum, foam, his blanket and the shirt on the banks, the round glass door far ahead |
| 2 | Laundry Mountains | he is tiny, the laundry is as big as mountains, the drum is the sky and every hole is a sunbeam |
| 3 | Foam Kingdom | towers of soap foam, bubbles as big as houses, waterfalls out of the holes of the drum |
| World 2 | Rinse | the same drum full of clear blue water, sunbeams, floating laundry, a slide to the round glass door |

**Next:** the owner picks a number → for that look KLING prompts (5 seconds each, 480p) with start and end picture, him in exactly the same place and size in both.

## How the pictures are made (free: FLUX.2 klein 4B, Apache-2.0, on the processor)

1. Set up as in `Studio/world-3-ideas/README.md` (`install.sh`, `get.sh`), and in addition the original painter file, because this processor counts four times faster with it:
   `https://huggingface.co/black-forest-labs/FLUX.2-klein-4B/resolve/main/transformer/diffusion_pytorch_model.safetensors` (7.75 GB) into `paint/models/klein/transformer/`.
2. `tools/words_fast.py prompts.json q/a.pt` (3 seconds per description), then `tools/painter.py q out`: paints every job file it finds in `q/`, about 75 seconds per picture of 432x768 with two small reference pictures (`tools/refs.py`).
3. His exact pixels go on top (`putat.py` / `put.py` in `Studio/world-3-ideas/tools`). `tools/page.py page.json out.jpg` makes the page for the phone.
