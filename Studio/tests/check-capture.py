"""Verify saved frames, their event records, and the portable timeline."""
import argparse
import json
import struct
from collections import Counter
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1] / "work" / "Rooms"
NAMES = ("Wash", "Rinse", "Spin", "Done")
SCORES = (87, 194, 304, 350)
START = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + struct.pack(">II", 720, 1280)
END = b"\x00\x00\x00\x00IEND\xaeB`\x82"


def check(room):
    log = [json.loads(row) for row in (FOLDER / "events.jsonl").read_text().splitlines()]
    assert len(log) == 3600, "A complete replay timeline is required"
    for r in range(4):
        stage = log[r * 900:(r + 1) * 900]
        assert stage[-1]["score"] == SCORES[r]
        counts = Counter(e[1] for row in stage for e in row["events"])
        assert counts["button"] == (87, 107, 110, 46)[r]
        assert counts["boost"] == (2, 1, 8, 0)[r]
        assert not counts["bump"] and not counts["missRing"]
        if room and room != r + 1:
            continue
        for i, expected in enumerate(stage, start=r * 900):
            assert expected["stage"] == r and expected["frame"] == i
            assert expected["mode"] == ("play" if i < 3420 else "home")
            stem = FOLDER / f"{i:04d}"
            assert json.loads(stem.with_suffix(".json").read_bytes()) == expected, i
            with stem.with_suffix(".png").open("rb") as image:
                assert image.read(len(START)) == START, f"Wrong PNG size at {i}"
                image.seek(-len(END), 2)
                assert image.tell() > 10000 and image.read() == END, f"Truncated PNG at {i}"
        print(f"{NAMES[r]} passed with 900 image and event pairs, {counts['button']} pickups and {counts['boost']} boosts.")
    boundaries = {event[1]: row["frame"] for row in log for event in row["events"]
                  if event[1] in {"home", "freeze", "carry"}}
    assert boundaries == {"home": 3420, "freeze": 3465, "carry": 3533}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("room", nargs="?", type=int, choices=range(1, 5))
    check(parser.parse_args().room)
