# All three worlds inside the washing machine (idea of 23 Dec, NOT in the game yet)

**The owner's answer to the moving test (23 Dec, 00:35 UTC): "I don't really like part 1, and I like part 2 or World 2, but just so-so." So only new walls behind the old films are not enough. New scenery is being painted.**

The owner's order, word for word (23 Dec, 00:16 UTC): "But I want to make the 3 worlds better. Like, I want to make it where it looks like it's more worlds or more connected to the laundry machine. So when the pink character first goes inside the laundry machine, I want to make the 3
worlds looks like the scenery that would look like if the pink character inside the laundry machine."

**The idea:** the same steel drum with rows of holes, polished belts and round ribs is the wall of every world. World 1 = wash (violet light, neon stars shine on the steel, his blanket and foam along the sides), World 2 = rinse (the drum full of clear blue water), World 3 = spin
(the holes shine like stars), then the round golden door opens. Page: `inside-the-washing-machine.jpg` (sent 00:25 UTC), single pictures `world-1.jpg`, `world-2.jpg`.

**No new KLING film is needed for Worlds 1 and 2:** only the walls are new, everything else is the owner's own film, pixel for pixel. `tools/machine.py` draws the drum exactly for the camera of a picture (far point, focal length, height of the drum's middle, way driven, turn, colours `wash`, `rinse`,
`spin`). `tools/worlds.py` finds the walls by their colour (World 1: more blue than green and not bright = wool; lamps, neon, foam, gold and water stay out by themselves; World 2: the plain blue water between rings, socks and slide) and puts the drum there; lamps and neon shine on the steel.

## The moving test (started 23 Dec, 00:25 UTC)

- `tools/arches.py`: World 1, all pictures: the walls as a mask (as clean as a green screen, also in the splashes) and circles through the golden arches (582 good ones; straight part from picture 165 on: far point about 239,346, middle of the drum .33 radii over the eye; before that the tunnel
  bends and the drum has to bend with it: not built yet, the measured circles are in `arch.npy`).
- `tools/movie.py 1|2 part parts first last`: the owner's films with the turning drum. The way driven comes from the speeds measured earlier (`Studio/video-copy/room1/maps.npy`, `room/maps.npy`, column 0). The drum drives at .55 of the arches' speed (as if it were bigger than the arches), because
  its holes would otherwise seem to stand still or run backwards; for the same reason the very fine rings fade out at high speed. It turns slowly, World 1 one way, World 2 the other way.
- `tools/cutfilm.py out.mp4`: both pieces in one film, with the sound of the owner's films; pictures 166..310 of World 1, 40..188 of World 2.
- Measured: the new walls are calmer than the wool of the film (unrest 13.3 against 14.3 of 255).
- For the game itself the same has to be done on the tall pictures of the workshop (`setup.sh`, 864 x 1680), so that it also fits when he steers and jumps. Only after the owner's yes.
