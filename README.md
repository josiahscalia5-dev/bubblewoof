# Bubble Wash Kingdom

A phone game. The pink toy with the purple knitted hat falls into the washing machine, is whirled around and rides home on the water.
**The owner's own videos are the game**: every room is one of the owner's films, and the player really steers, jumps and collects in it.

Start screen → the girl and the washer → whirlpool → the camera swings behind him through a golden arch → **the rainbow world** → a ring of blue light races toward him and
sweeps over him: **the blue world** → he smashes through the golden swirl → **the purple world**, the drum spins faster and faster → the round door → home in the basket. Without gaps or cuts.

- Swipe left and right to steer, swipe up to jump. Keyboard: arrow keys, Up or Space to jump, Esc to pause, M for sound.
- 52 star coins left, right and up high, 10 more in the smash. The clock starts at 0:23, the ride takes about 19 seconds.

## Where things are

| Folder | What is in it |
| --- | --- |
| `Game/web/` | the game. `art/` holds one file per video, so each can be swapped on its own |
| `Game/app/`, `Game/scripts/build-android.sh` | the Android app around it |
| `Studio/originals/` | the owner's videos and the start screen picture, untouched |
| `Studio/video-copy/` | the workshop: how a video becomes a room. Start with `NOW.md`, then `README.md` and `NOTES.md` |
| `CONTINUE-HERE.md` | what the owner wants, word for word, and the rules |

## Play and build

```sh
python3 -m http.server 3000 --bind 127.0.0.1 --directory Game/web          # then open http://127.0.0.1:3000/
bash Studio/video-copy/get-sdk.sh                                          # free Android tools, once per computer (403? then get-tools-ubuntu.sh, it says how to go on)
cd Game && ANDROID_SDK_ROOT=/opt/android-sdk bash scripts/build-android.sh ../Bubble-Wash-Kingdom-test.apk
node Game/test/ride.cjs && node Game/test/files.cjs                        # the rules of the game, and whether all files are there
D=$(mktemp -d); javac -d $D Game/app/src/main/java/com/bubblewashkingdom/ride/FirstBytes.java Game/test/FirstBytesTest.java && java -cp $D com.bubblewashkingdom.ride.FirstBytesTest   # how the app hands out parts of a film
```

A new computer makes a new test key. The phone then has to remove the old test app before it takes the new one.

## Left over from an earlier version

An earlier version had four other rooms (Wash, Rinse, Spin, Done). It is on the branch `main` and is not worked on any more. On this branch these
still belong to it: `Start.html`, `SCREENS.html`, `Game/Play.html`, `Game/native`, the folders `Videos`, `Clips`, `Previews`, `Screens`, `Downloads`,
`Studio/tests`, the Python tools directly in `Studio`, and `SHA256SUMS`.
