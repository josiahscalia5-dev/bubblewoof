# The long 3D ride (23 Dec 2026). NOT in the game: the owner does not like it

After the owner's plan of 23 Dec (`Studio/originals/the-owners-plan-23-dec.txt`) the ride was built as real 3D (WebGL2), looking like the film `new-film-rainbow-to-blue-drop.mp4`.
The owner stopped it at 12:26 UTC, saw eight pictures and an 11-second clip of World 1, and said: "No, I don't like it. Can you bring back the original I had before this new one?"
So the game went back to app 1.4 (commit `b3c9e1d`), file for file. Here lies what was built, only as a store: `web/` holds the changed and new files of `Game/web/`, the tools are in `Studio/video-copy/ride3d/`.
World 1 could be played from start to end, Worlds 2 and 3 were only rough. The rules (`ride.js`, `course.js`: jumps, star hoops, currents, stars, retry of one world) and the glass (`hud.js`: choice of worlds, best scores) may be useful again when a new KLING film becomes a longer level.
