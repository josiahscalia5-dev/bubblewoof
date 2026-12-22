# Tests of the earlier version

These programs tested and recorded the game with the four earlier rooms (Wash, Rinse, Spin, Done). Those rooms are no longer in the game, so the
programs do not fit it any more. They still work with the branch `main`.

The tests for the game as it is now:

- `node Game/test/ride.cjs`: the rules (steering, jumping, every button can be reached, clock, change from room to room, opening films, ending)
- `node Game/test/files.cjs`: every file the game asks for is there, nothing is left over, and the Android app lets all of them in
- `Studio/video-copy/stage/`: the real game in a browser, picture by picture and in real time (see `Studio/video-copy/README.md`)
