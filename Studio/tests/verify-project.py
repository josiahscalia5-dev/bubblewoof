"""Check the project manifest and the original video files in a full checkout."""
import argparse
import json
from hashlib import sha256
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
ROOMS = ("Wash", "Rinse", "Spin", "Done")


def digest(path):
    h = sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def check_download(root, name, portable=False):
    file = root / "Downloads" / name
    if not file.is_file():
        return
    with ZipFile(file) as z:
        assert z.testzip() is None
        contents = z.namelist()
        assert len(contents) == len(set(contents))
        table = {}
        for line in z.read("SHA256SUMS").decode().splitlines():
            h, key = line.split("  ", 1)
            path = PurePosixPath(key)
            assert not path.is_absolute() and ".." not in path.parts and key not in table
            assert not {"private", ".git", "node_modules"}.intersection(path.parts)
            data = z.read(key)
            assert sha256(data).hexdigest() == h, key
            table[key] = h
            if portable and (key == "CONTINUE-HERE.md" or key.startswith("Clips/")):
                continue
            assert data == (root/key).read_bytes(), key
        assert set(contents) == set(table) | {"SHA256SUMS"}
        assert {"Conversation.md", "HANDOFF.md", "Game/web/index.html", "Studio/work/Rooms/events.jsonl"} <= set(table)
        if portable:
            assert {"Start.html", "Game/Play.html", "How to play.txt"} <= set(table)
            assert {k for k in table if k.startswith("Clips/")} == {f"Clips/{i:02} {r}.mp4" for i,r in enumerate(ROOMS,1)}
        print(f"Verified {name} against the checked-out source.")


def verify(root, full):
    root = root.resolve()
    table = {}
    for row in (root/"SHA256SUMS").read_text().splitlines():
        h, name = row.split("  ", 1)
        key = PurePosixPath(name)
        assert not key.is_absolute() and ".." not in key.parts and name not in table
        path = root/name
        assert path.resolve() == path and path.is_file(), name
        assert digest(path) == h, f"Checksum mismatch for {name}"
        table[name] = h
    assert {"Game/web/index.html", "Studio/work/Rooms/events.jsonl", "Studio/recordings.json", "HANDOFF.md"} <= set(table)
    records = [json.loads(s) for s in (root/"Studio/work/Rooms/events.jsonl").read_text().splitlines()]
    assert len(records) == 3600
    assert all(e["frame"] == i and e["stage"] == i//900 for i,e in enumerate(records))
    assert [e["score"] for e in records[899::900]] == [87,194,304,350]
    print(f"Verified {len(table)} file checksums and all 3,600 replay steps.")
    if not full:
        return
    info = json.loads((root/"Studio/recordings.json").read_text())
    verified = []
    paths = {name: root/f"Clips/{i:02} {name}.mp4" for i,name in enumerate(ROOMS, 1)}
    paths.update({name: root/f"Videos/{name}.mp4" for name in ("Full","Full-HD")})
    for name, movie in paths.items():
        if name not in info and not movie.exists():
            continue
        assert movie.resolve() == movie and movie.is_file(), name
        assert movie.stat().st_size == info[name]["bytes"] and digest(movie) == info[name]["sha256"], name
        verified.append(name)
    with ZipFile(root/"Downloads/Bubble-Wash-Kingdom.zip") as z:
        assert not z.testzip() and sorted(z.namelist()) == ["How to play.txt", "Play.html"]
        assert z.read("Play.html") == (root/"Game/Play.html").read_bytes()
    check_download(root, "Bubble-Wash-Continue.zip")
    check_download(root, "Bubble-Wash-Portable.zip", portable=True)
    print("Verified the browser download and full-resolution video registry.", ", ".join(verified))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=ROOT)
    parser.add_argument("--full", action="store_true", help="also verify downloads and video files in the full repository")
    verify(**vars(parser.parse_args()))
