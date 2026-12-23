# New worlds inside the washing machine: "one machine, three lights" (23 Dec, NOT in the game)

**What the owner wants** (all words: `Studio/video-copy/NOW.md`): KLING prompts for new worlds that look like the inside of the washing machine; "neat for all 3 worlds", "not messy", "friendly, not kiddish, but just very, happy, friendly, upbeat"; all connected with each other, with the machine and with the very
beginning of the game. World 1 with new walls behind the old film was a no, World 2 so-so. Nothing in `Game/` changes before the owner has said yes.

**The rule:** all three worlds are the same machine: the same silver drum with rows of holes, the same water path in the middle (the owner's own slide of World 2, only its colour changes), the same camera, the same round silver door between the worlds (the real ring out of the opening film), the same laundry from the
opening (purple blanket, blue and white checkered shirt, red and white sock). Only water and light change:

| | light | what happens |
| --- | --- | --- |
| World 1, wash | silver steel, turquoise water, white foam | between foam banks, under the giant sock |
| World 2, rinse | clear blue, soft beams of light through the holes | the laundry floats weightless under water |
| World 3, spin | bright violet, every hole a small warm light | rainbow ring, the laundry flies along the walls, then the door home: a cozy laundry room, the basket waits |

Prompts and pictures for KLING: `Studio/for-kling/new-world-*-prompt.txt`, `new-way-in-prompt.txt`, `new-picture-0..4.png` (picture 2 is the end of World 1 and the start of World 2, and so on; picture 0 is the owner's own swirl).

**The measure for every picture:** the last picture of the owner's opening film (picture 228 of `Game/web/art/landing.mp4`). `inside-the-machine-without-him.png` is that picture with him taken out by the free painter.

## How the pictures are made (free: FLUX.2 klein 4B, Apache-2.0, on the processor)

1. Set up as in `Studio/world-3-ideas/README.md` (`install.sh`, `get.sh`), and in addition the original painter file, because this processor counts four times faster with it:
   `https://huggingface.co/black-forest-labs/FLUX.2-klein-4B/resolve/main/transformer/diffusion_pytorch_model.safetensors` (7.75 GB) into `paint/models/klein/transformer/`.
2. `tools/words_fast.py prompts.json q/a.pt` (a few seconds per description), then `tools/painter.py q out` in the background: paints every job file it finds in `q/`, about 25 seconds per step for 432x768 with two reference pictures. Put the `.pt` file there before the job file. The two big models do not fit into memory
   together: stop the painter for a moment (`kill -STOP`, later `-CONT`) while the descriptions are made.
3. `tools/ringcut.py` cuts the door ring out of the opening film. `tools/hall.py` draws the drum exactly (with `machine.py` from `Studio/worlds-inside-the-machine/tools`), `tools/place.py wash,rinse,spin` adds the water path, the far door and him: that is picture 1 for the painter, picture 2 is a small sheet with the
   laundry of the opening film. The painter adds foam, laundry, light (`tools/prompts-one-machine.json`).
4. **What worked best: put the good parts together exactly, then let the painter only finish it** ("Turn image 1, a rough collage, into one finished picture. Keep the layout exactly"; job with `layout`, `keep` = him, `self` 1, `start` about .55 to .62, 480x848, three steps, two minutes). `tools/wash1.py` puts the painted foam, blanket, shirt
   and water into the exact drum and bends the sock into a gate; `tools/cut.py` cuts blanket, sock and shirt out once for all worlds; `tools/scenes.py w3|door2|door3|door4` builds World 3 and the pictures in front of the doors; `tools/far.py` shows the next world, very small, through the far door.
5. `tools/finish.py` makes 1080x1920 and puts his exact pixels and his rainbow on top. `tools/doorway.py` holds the door: outside the ring the world he is in, inside the next one; both have the same camera, so the water runs on through the door. `tools/up.py` makes a picture of the owner's own film sharp.
6. `tools/page.py page.json out.jpg` makes the page for the phone.

**Pitfalls:** words like "morning", "sunlight" or "night" make the painter put a real sky around the drum: write "inside the drum, no sky". Painted freely it adds odd things (a wooden door in the air, clothes hangers): that is why step 4 exists. It copies a layout literally, also flat pieces: use real painted foam and water, never drawn balls.
Dark blue plus contrast looks like a disco, not friendly: keep World 3 as bright as the others.

`tools/lay_a.py`, `lay_b.py`, `wake.py`: the first try (a landscape of giant laundry, `first-try-laundry-land.jpg`): very pretty, but fuller, and it does not match the other two worlds as well.

## His real toy in the owner's World 1 picture (23 Dec 2026)

`him.png` is the toy sitting, seen from behind, cut out of the owner's own film (1080x1920, see-through around him). In `tools/`: `himsharp.py` makes him as crisp as the new pictures, `sit2.py` takes the lying toy out of the river with LaMa (free, Apache-2.0, `bw/dl/m_lama` in the workshop, 10 seconds),
`sit3.py` puts him in and lays foam of the same picture around him. Result: `Studio/for-chatgpt/world-1-he-sits.png`. Run them in this order; the same three steps work for World 2 and World 3 (change the outline in `sit2.py` and the place `SC,CX,BOT` in `sit3.py`).
