# All three worlds inside the washing machine (idea of 23 Dec, NOT in the game yet)

The owner's order, word for word (23 Dec, 00:16 UTC): "But I want to make the 3 worlds better. Like, I want to make it where it looks like it's more worlds or more connected to the laundry machine. So when the pink character first goes inside the laundry machine, I want to make the 3
worlds looks like the scenery that would look like if the pink character inside the laundry machine."

**The idea:** the same steel drum with rows of holes, polished belts and round ribs is the wall of every world. World 1 = wash (violet light, neon stars shine on the steel, his blanket and foam along the sides), World 2 = rinse (the drum full of clear blue water), World 3 = spin
(the holes shine like stars), then the round golden door opens. Page: `inside-the-washing-machine.jpg` (sent 00:25 UTC), single pictures `world-1.jpg`, `world-2.jpg`.

**No new KLING film is needed for Worlds 1 and 2:** only the walls are new, everything else is the owner's own film, pixel for pixel. `tools/machine.py` draws the drum exactly for the camera of a picture (far point, focal length, height of the drum's middle, way driven, turn, colours `wash`, `rinse`,
`spin`). `tools/worlds.py` finds the walls by their colour (World 1: more blue than green and not bright = wool; lamps, neon, foam, gold and water stay out by themselves; World 2: the plain blue water between rings, socks and slide) and puts the drum there; lamps and neon shine on the steel.
