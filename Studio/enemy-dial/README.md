# The machine is the enemy: Cycle Dial and Lint Trap (ideas, NOT in the game)

Pictures sent to the owner on 22 Dec, 18:17 to 18:27 UTC. **Nothing of this is in the game. Build it only after the owner says yes.**

- `1-cycle-dial.jpg`: the dial in the real game screen, the red pin on RINSE, almost at SPIN.
- `2-spin.jpg`: the pin is on SPIN, he is thrown back into the owner's own whirlpool film, coins and socks fly away.
- `3-lint-trap.jpg`: the dial is on DRY, the wall of fluff slides shut across the golden door, home shines through the last gap.

## The owner's words (22 Dec, 17:56 UTC), word for word

> I want an enemy for my game, Bubble Wash Kingdom. It's my laundry machine game: a pink character slides through the inside of a laundry machine into another world. You and Codex haven't been able to get the
> enemy right so far, and I'm getting frustrated.
>
> What I want:
> - Something that tries to stop the pink character from passing the level, or ends the level.
> - It has to make sense with my story and the game I have now, inside a laundry machine.
> - It should be really cool and stand out perfectly in my game: creative, luxurious, fun and goofy, but also very intelligent and unique, including how it comes into the game.
> - It doesn't have to be a monster or even a character. It could be something made of water, or something connected to the game's world.
> - When someone is playing, I want them to think: "Oh my god, this makes sense. That's very cool."
>
> Ideas so far:
> 1. Count Sockula, a posh sock villain riding an iron. No. It doesn't have to be a monster or a sock.
> 2. The Drain. Somebody pulls the plug and a huge whirlpool chases him down the slide, sucking up the water behind him. Coins and warm air puffs keep him ahead. If it catches him, he goes down the plughole and
>    the level ends. This is the kind of thing I mean, but it has to connect to the laundry machine.
> 3. The Cycle Dial. The machine itself is the enemy. A big glowing dial at the top of the screen ticks through Wash, Rinse, Spin, Dry. If it hits Spin while he's still in the tunnel, the whole drum whirls and
>    flings him off the slide, and the level ends. Coins and puffs speed him up. In the dryer, the danger is the Lint Trap: a giant fluffy wall of lint that slides shut behind the exit door, so he has to race
>    through before it closes. I haven't decided on this one yet.
>
> First, show me images of the Cycle Dial and the Lint Trap. I understand the idea in words, but I need to see it visually.

And at 18:16 UTC: "Can you show me maybe the enemies so I can see what they will look like?"

## What I told the owner

Dial 8 out of 10 (makes sense at once, but a clock alone is not scary), Lint Trap 9 out of 10 (funny, unusual, one sees it coming), my pick: both together, the machine itself is the enemy and the Lint Trap is its
last trick. How it could come in: he slides through a golden lamp ring, the ring lifts off, flies up and clicks into place as the dial. In the real game the dial would be smaller most of the time and only grow when it
ticks. The golden door in picture 3 is the one from the start of the laundry room, borrowed to show the idea; the real one would be at the very end.

## How the pictures are made (all free, tools in `Studio/video-copy/enemy/`)

Blender as a python module (`bpy`, runs without a graphics card) in its own small python: `python3 -m venv bl/env`, `bl/env/bin/pip install bpy scipy` (Blender 5.3).
`kit.py` helpers, `face.py` + `dial.py` the dial (needle in degrees, 0 = right, 90 = up), `socks.py`, `lint.py` the wall of fluff (165,000 hairs; second number = how far it is shut), `layers.cjs` + `cut.py` take a moment
of the real game apart (world, rainbow, toy), `hud.cjs` the counter, `post.py` light and tone, `one.py`, `two.py`, `three.py` put the pictures together. About one minute per dial, two per wall.
The dial: mint green like the girl's machine with its four small blue lights, golden rims and lamps like the tunnel rings, a purple knitted cord like his hat, the knob is a golden button sewn on with pink wool, the
needle is a dressmaker's pin with a red glass head.
