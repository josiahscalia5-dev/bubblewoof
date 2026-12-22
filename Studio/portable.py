"""Combine a checked game, compact source and four small videos for transfer."""
raise SystemExit("This tool belongs to the earlier version with four other rooms (branch main). The game as it is now: see README.md and Studio/video-copy/NOW.md.")
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("Wash", "Rinse", "Spin", "Done")
CAP = 32 * 1024 * 1024


def combine(source, game, clips, out):
    with ZipFile(source) as z:
        assert z.testzip() is None
        entries = {key: z.read(key) for key in z.namelist()}
        assert len(entries) == len(z.namelist())
    manifest = entries.pop("SHA256SUMS").decode().splitlines()
    files = dict(line.split("  ", 1)[::-1] for line in manifest)
    assert set(files) == set(entries)
    for name, digest in files.items():
        assert sha256(entries[name]).hexdigest() == digest, name
        f = Path(name)
        assert not f.is_absolute() and ".." not in f.parts
        if name.startswith("Game/web/"):
            assert entries[name] == (ROOT / name).read_bytes(), name
    with ZipFile(game) as z:
        assert z.testzip() is None
        page = z.read("Play.html")
        assert page == (ROOT / "Game/Play.html").read_bytes()
        entries["Game/Play.html"] = page
        entries["Start.html"] = entries["Studio/start.html.in"]
        guide = z.read("How to play.txt").decode()
        entries["How to play.txt"] = guide.replace("double-click Play.html", "open Start.html to play or watch a room").encode()
    for i, name in enumerate(NAMES, 1):
        clip = clips / (name + ".mp4")
        assert clip.is_file() and not clip.is_symlink()
        entries[f"Clips/{i:02d} {name}.mp4"] = clip.read_bytes()
    about = """# Bubble Wash Kingdom · portable edition

- Extract the ZIP and open **Start.html**. Choose **Play game** or one of the four recordings. To open the game directly, use **Game/Play.html** in a browser with WebGL 2.
- To watch, open any video in **Clips**. Each one runs for 15 seconds at 540 × 960 and 30 fps with stereo sound. The filenames give the order.
- To edit, use **Game/web**. The complete event log and recording scripts are in **Studio**. The 720 × 1280 originals and the two continuous videos are separate downloads.

"""
    text = entries["CONTINUE-HERE.md"].decode().replace("# Bubble Wash Kingdom · ", "## Source snapshot · ", 1)
    text = text.replace(
        "The full repository also has the playable HTML, the screen gallery and verified recordings. The compact source download omits those exports. Temporary render frames and signing keys are excluded.",
        "This edition includes the playable HTML and four compact videos. The gallery and HD movies are available in the full project."
    )
    entries["CONTINUE-HERE.md"] = (about + text.replace(
        "The exported game, temporary images, rendered videos and signing keys are separate.",
        "This edition includes the playable HTML and four compact videos. Temporary frames and signing keys are excluded."
    )).encode()
    entries["SHA256SUMS"] = "".join(f"{sha256(data).hexdigest()}  {key}\n" for key, data in entries.items()).encode()
    assert not out.exists(), "Choose a new output file"
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name("." + out.name + ".part")
    with ZipFile(tmp, "w", ZIP_DEFLATED, compresslevel=9) as z:
        first = ["Start.html", "How to play.txt", "CONTINUE-HERE.md", "Game/Play.html"]
        for key in first + sorted(set(entries) - set(first)):
            method = ZIP_STORED if key.endswith(".mp4") else ZIP_DEFLATED
            z.writestr(key, entries[key], compress_type=method)
    with ZipFile(tmp) as z:
        assert z.testzip() is None and len(z.namelist()) == len(entries)
        assert all(z.read(k) == v for k, v in entries.items())
    assert tmp.stat().st_size < CAP, "Transfer is larger than 32 MiB"
    tmp.replace(out)
    print(f"Verified {len(entries)} files in {out} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    args = ArgumentParser(description=__doc__)
    for name in ("source", "game", "clips", "out"):
        args.add_argument(name, type=Path)
    combine(**vars(args.parse_args()))
