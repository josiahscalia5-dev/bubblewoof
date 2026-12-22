"""Zip the exported single-file browser game with a short control sheet."""
raise SystemExit("This tool belongs to the earlier version with four other rooms (branch main). The game as it is now: see README.md and Studio/video-copy/NOW.md.")
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parent.parent
html = (root / "Play.html").read_bytes()
out = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "Bubble-Wash-Kingdom.zip"
assert b"<script src=" not in html
assert html.count(b"data:video/mp4") == 1
assert b"drawLanding" in html and b"nest.webp" in html
instructions = """Welcome to Bubble Wash Kingdom!

Unzip the folder on your computer, then double-click Play.html. Use a recent browser with WebGL 2, such as Chrome or Edge. The game runs offline.

Choose Play to watch the washer and whirlpool movies, or Quick play to start on the water.

Help Pip get back to the basket before the 75-second dial runs out. Steer through rainbow rings to speed up, dodge the floating socks and jump over foam waves. Follow the gold buttons down the middle or try for bonus rows at the edges and in the air. Aim for the center of the heart in Bubble Cavern and the spiral in the glass tube. Follow the last row of buttons through the glowing star door to get Pip home.

Touch controls
Drag sideways to steer and swipe up to jump.

Keyboard controls
Left and right arrows to steer
Up arrow or Space to jump
Escape to pause or resume
M to toggle sound

Have fun!
"""
out.parent.mkdir(parents=True, exist_ok=True)
with ZipFile(out, "x", ZIP_DEFLATED, compresslevel=9) as archive:
    archive.writestr("Play.html", html)
    archive.writestr("How to play.txt", instructions)
with ZipFile(out) as archive:
    assert archive.testzip() is None
    assert archive.read("Play.html") == html
    assert archive.read("How to play.txt").decode() == instructions
print("Checked", out, out.stat().st_size, "bytes")
