# New worlds inside the washing machine: "one machine, three lights" (23 Dec, NOT in the game)

**What the owner wants** (all words: `Studio/video-copy/NOW.md`): KLING prompts for new worlds that look like the inside of the washing machine; "neat for all 3 worlds", "not messy", "friendly, not kiddish, but just very, happy, friendly, upbeat"; all connected with each other, with the machine and with the very
beginning of the game. World 1 with new walls behind the old film was a no, World 2 so-so. Nothing in `Game/` changes before the owner has said yes.

**The rule:** all three worlds are the same machine: the same silver drum with rows of holes, the same water path in the middle (the owner's own slide of World 2, only its colour changes), the same camera, the same round silver door between the worlds (the real ring out of the opening film), the same laundry from the
opening (purple blanket, blue and white checkered shirt, red and white sock). Only water and light change:

| | light | what happens |
| --- | --- | --- |
| World 1, wash | bright morning, turquoise and white foam | between foam banks, under the giant sock |
| World 2, rinse | clear blue, sunbeams through the holes | the laundry floats weightless under water |
| World 3, spin | happy night, the holes shine like stars | rainbow ring, the laundry flies along the walls, then the door home: the girl's room, her basket waits |

Prompts and pictures for KLING: `Studio/for-kling/new-world-*-prompt.txt`, `new-picture-1..4.png` (picture 2 is the end of World 1 and the start of World 2, and so on).

**The measure for every picture:** the last picture of the owner's opening film (picture 228 of `Game/web/art/landing.mp4`). `inside-the-machine-without-him.png` is that picture with him taken out by the free painter.

## How the pictures are made (free: FLUX.2 klein 4B, Apache-2.0, on the processor)

1. Set up as in `Studio/world-3-ideas/README.md` (`install.sh`, `get.sh`), and in addition the original painter file, because this processor counts four times faster with it:
   `https://huggingface.co/black-forest-labs/FLUX.2-klein-4B/resolve/main/transformer/diffusion_pytorch_model.safetensors` (7.75 GB) into `paint/models/klein/transformer/`.
2. `tools/words_fast.py prompts.json q/a.pt` (a few seconds per description), then `tools/painter.py q out` in the background: paints every job file it finds in `q/`, about 25 seconds per step for 432x768 with two reference pictures. Put the `.pt` file there before the job file. The two big models do not fit into memory
   together: stop the painter for a moment (`kill -STOP`, later `-CONT`) while the descriptions are made.
3. `tools/ringcut.py` cuts the door ring out of the opening film. `tools/hall.py` draws the drum exactly (with `machine.py` from `Studio/worlds-inside-the-machine/tools`), `tools/place.py wash,rinse,spin` adds the water path, the far door and him: that is picture 1 for the painter, picture 2 is a small sheet with the
   laundry of the opening film. The painter adds foam, laundry, light (`tools/prompts-one-machine.json`).
4. `tools/finish.py` makes 1080x1920 and puts his exact pixels and his rainbow on top. `tools/doorway.py here.png there.png out.png` builds the picture right in front of the door: outside the ring the world he is in, inside the next one; both have the same camera, so the water runs on through the door.
5. `tools/page.py page.json out.jpg` makes the page for the phone.

`tools/lay_a.py`, `lay_b.py`, `wake.py`: the first try (a landscape of giant laundry, `first-try-laundry-land.jpg`): very pretty, but fuller, and it does not match the other two worlds as well.
