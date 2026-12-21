# Bubble Wash Kingdom

Ride with Pip through **Wash, Rinse, Spin and Done**. Steer through knitted tunnels, jump over foam, follow the golden buttons and land in the laundry basket.

[Download the offline game](https://github.com/josiahscalia5-dev/bubblewoof/raw/refs/heads/main/Downloads/Bubble-Wash-Kingdom.zip) · [Editable source ZIP](https://github.com/josiahscalia5-dev/bubblewoof/raw/refs/heads/main/Downloads/Bubble-Wash-Continue.zip) · [Project handoff](HANDOFF.md) · [Build and recording progress](CONTINUE-HERE.md) · [Checks and device support](Status.md)

Extract the game ZIP and open **Play.html** in a WebGL 2 browser. Choose **Play** for the story or **Quick play** for the ride. Drag sideways to steer and swipe up to jump. The clean route takes one minute, including the ending.

After extracting the full repository, open **Start.html** to play or watch the four HD recordings. Open **SCREENS.html** for the gallery. Select any screenshot to enlarge it. Swipe or use the arrow keys to move through the story.

[![Twelve moments from the four rooms and the basket ending](Previews/Ride.png)](Screens)

[Download the full repository](https://github.com/josiahscalia5-dev/bubblewoof/archive/refs/heads/main.zip) · [Browse the screen gallery on GitHub](Screens)

## Project files

- [Game source](Game/web) and [self-contained browser build](Game/Play.html)
- [Screenshots](Screens), [offline gallery](SCREENS.html) and [room design notes](Progress.md)
- [Android source](Game/app/src) and [native bridge](Game/native)
- [Recording and test tools](Studio/tests) and [replay timeline](Studio/work/Rooms/events.jsonl)

Check a full checkout with `python3 Studio/tests/verify-project.py --full`. The source checkpoint uses SHA256SUMS for verification. Full-resolution screen captures, videos and the downloadable game are stored separately from that checkpoint. Signing credentials, personal discussions and temporary render files are excluded.

## Gameplay recordings

[Wash](Clips/01%20Wash.mp4) · [Rinse](Clips/02%20Rinse.mp4) · [Spin](Clips/03%20Spin.mp4) · [Done](Clips/04%20Done.mp4) · [Full-HD](Videos/Full-HD.mp4)

The room clips are 15 seconds each, recorded from the game at 720 × 1280 with stereo sound using scripted touch controls.
