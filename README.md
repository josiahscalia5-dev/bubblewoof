# Bubble Wash Kingdom

Help Pip get back to the laundry basket before Mia returns. Steer through bubbles, jump over foam and collect gold buttons on the ride through **Wash, Rinse, Spin and Done**.

[Browse all screens](Screens) · [Developer handoff](HANDOFF.md) · [Full project ZIP](https://github.com/josiahscalia5-dev/bubblewoof/archive/refs/heads/main.zip)

[![From the knitted Wash tunnel through the star door to the basket](Previews/Ride.png)](Screens)

## Downloads

| Download | What you get | Size |
| --- | --- | ---: |
| [Play, watch and edit](https://github.com/josiahscalia5-dev/bubblewoof/raw/refs/heads/main/Downloads/Bubble-Wash-Portable.zip) | The game, four smaller room videos and source. Open **Start.html**. | 31.4 MB |
| [Game only](https://github.com/josiahscalia5-dev/bubblewoof/raw/refs/heads/main/Downloads/Bubble-Wash-Kingdom.zip) | Extract and open **Play.html** in a WebGL 2 browser. | 7.3 MB |
| [Editable handoff](https://github.com/josiahscalia5-dev/bubblewoof/raw/refs/heads/main/Downloads/Bubble-Wash-Continue.zip) | Game source, artwork, build scripts and the complete replay log. | 8.0 MB |
| [One-minute ride](https://github.com/josiahscalia5-dev/bubblewoof/raw/refs/heads/main/Videos/Full.mp4) | 540 × 960 at 30 fps with uninterrupted stereo sound. | 16.0 MB |
| [One-minute ride in HD](https://github.com/josiahscalia5-dev/bubblewoof/raw/refs/heads/main/Videos/Full-HD.mp4) | 720 × 1280 at 60 fps with uninterrupted stereo sound. | 85.1 MB |

**15-second HD recordings** &nbsp; [Wash](https://github.com/josiahscalia5-dev/bubblewoof/raw/refs/heads/main/Clips/01%20Wash.mp4) · [Rinse](https://github.com/josiahscalia5-dev/bubblewoof/raw/refs/heads/main/Clips/02%20Rinse.mp4) · [Spin](https://github.com/josiahscalia5-dev/bubblewoof/raw/refs/heads/main/Clips/03%20Spin.mp4) · [Done](https://github.com/josiahscalia5-dev/bubblewoof/raw/refs/heads/main/Clips/04%20Done.mp4)

Each clip uses the actual game with repeatable touch input and stereo game sound. The recorded run scores 350 buttons and includes the basket lift.

## Play offline

Extract the ZIP first. Use **Play** to watch the opening or **Quick play** to start riding. Drag sideways to steer and swipe up to jump. On a keyboard, steer with the arrow keys, jump with Up or Space, pause with Esc and toggle sound with M.

In the full project, open **Start.html** to play or watch a room. Open **SCREENS.html** for the gallery. Choose a screenshot for a larger view, then swipe or use the arrow keys.

## Work on the game

- [Project handoff](HANDOFF.md) and [current design](Progress.md)
- [Build and recording instructions](CONTINUE-HERE.md) and [test results](Status.md)
- [Browser source](Game/web), [Android source](Game/app/src) and [native bridge](Game/native)
- [Capture tools](Studio/tests), [gameplay timeline](Studio/work/Rooms/events.jsonl) and [video checksums](Studio/recordings.json)

Run `python3 Studio/tests/verify-project.py --full` from a fresh checkout to verify the source, downloads and original video files. The public handoff includes the design decisions. Personal chats, signing credentials and temporary render frames stay outside the repository.

<details>
<summary>Recording and browser playback checks</summary>

The four HD clips match the 3,600 decoded frames of the HD movie. The four smaller clips match all 1,800 frames of the compact movie. Both sets keep the same order across all three room changes. The stereo tracks were checked against the game mix.

Each file then played through once and stopped on its own in offline Chromium 156 on the Linux build computer, after rendering had finished. The last column gives frames skipped by that browser during real-time playback. All encoded frames were present. Performance on a phone depends on the device and has not been measured here.

| Recording | Duration | FPS | Encoded frames | Browser skips |
| --- | ---: | ---: | ---: | ---: |
| Wash | 15 s | 60 | 900 | 9 |
| Rinse | 15 s | 60 | 900 | 5 |
| Spin | 15 s | 60 | 900 | 2 |
| Done | 15 s | 60 | 900 | 6 |
| Full ride, compact | 60 s | 30 | 1,800 | 7 |
| Full ride, HD | 60 s | 60 | 3,600 | 14 |

Use [the handoff](HANDOFF.md) for the build environment and [the checks](Status.md) for the story, controls and screen sizes. A typical playback check is `node Studio/tests/playback.cjs "Clips/01 Wash.mp4"`.

</details>
