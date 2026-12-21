"""Build a portable source ZIP. Run with Python 3.9 or newer."""
import sys
import zipfile
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOP = ["START-HERE.md", "HANDOFF.md", "Status.md", "Conversation.md", "SCREENS.html",
       "Studio/package.py", "Studio/checkpoint.py", "Studio/portable.py",
       "Studio/start.html.in", "Studio/gallery.py", "Studio/gallery.html.in", "Game/.gitignore"]
DIRS = ["Studio/guides", "Archived-story", "Design notes", "Screens", "Videos", "Game/app/src",
        "Game/web", "Game/native", "Game/scripts", "Game/test", "Studio/tests"]
EXCLUDE = {"private", "build", ".git", "node_modules", ".gradle", "work", "__pycache__", ".cache"}
SKIP = {".apk", ".aab", ".idsig", ".p12", ".jks", ".pass", ".key", ".pem", ".keystore",
        ".log", ".pyc", ".zip", ".local.html", ".env"}


def package(out, compact=False):
    if not (ROOT / "SCREENS.html").is_file() and (ROOT / "COMPACT.md").is_file():
        compact = True
    files = [ROOT / name for name in TOP]
    for optional in ("Progress.md", "Studio/Rooms.jpg", "Studio/recordings.json"):
        if (ROOT / optional).is_file():
            files.append(ROOT / optional)
    for folder in DIRS:
        files.extend(sorted((ROOT / folder).rglob("*")))
    if compact:
        files = [p for p in files if p.relative_to(ROOT).parts[0] not in {'SCREENS.html', 'Screens', 'Archived-story', 'Videos'}]
    members = {}
    for p in files:
        name = p.relative_to(ROOT)
        if p.is_dir() or EXCLUDE.intersection(name.parts):
            continue
        if any(p.name.lower().endswith(k) for k in SKIP) or p.name in {"local.properties", ".DS_Store"}:
            continue
        assert p.is_file() and not p.is_symlink() and p.resolve() == p
        members[name.as_posix()] = p
    assert "START-HERE.md" in members and "Game/web/art/landing.mp4" in members
    assert not out.exists(), f"Pick a new filename to preserve the previous transfer: {out}"
    out.parent.mkdir(exist_ok=True, parents=True)
    info = {}
    if compact:
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        info["COMPACT.md"] = (
            f"# Bubble Wash Kingdom · {stamp}\n\n"
            "Read START-HERE.md first. This snapshot can build both the Android and browser editions "
            "on its own. The separate gallery, archived art, reference videos, test signing key, "
            "exported builds and recorded gameplay are omitted to save space.\n"
        ).encode()
    info["SHA256SUMS"] = "".join(
        f"{sha256(p.read_bytes()).hexdigest()}  {name}\n" for name, p in members.items()
    ).encode()
    with zipfile.ZipFile(out, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=8) as z:
        for name, p in members.items():
            z.write(p, name)
        for name, data in info.items():
            z.writestr(name, data)
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None and set(z.namelist()) == set(members) | set(info)
        for name, p in members.items():
            assert z.read(name) == p.read_bytes()
        for name, data in info.items():
            assert z.read(name) == data
    print(f"Verified {len(members)+len(info)} files in {out} ({out.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    args = sys.argv[1:]
    compact = args[:1] == ["--compact"]
    if compact:
        args = args[1:]
    if len(args) != 1 or not args[0].lower().endswith(".zip"):
        raise SystemExit("Usage: python3 Studio/package.py [--compact] /path/to/new-backup.zip")
    package(Path(args[0]).resolve(), compact)
