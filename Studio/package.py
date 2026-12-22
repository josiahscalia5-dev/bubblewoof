"""Package a complete checkout or only its editable source with Python 3.9+."""
raise SystemExit("This tool belongs to the earlier version with four other rooms (branch main). The game as it is now: see README.md and Studio/video-copy/NOW.md.")
import subprocess
import sys
import zipfile
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "START-HERE.md", "HANDOFF.md", "Status.md", "Conversation.md", "Progress.md",
    "CONTINUE-HERE.md", "SCREENS.html", "Studio/package.py", "Studio/checkpoint.py",
    "Studio/portable.py", "Studio/start.html.in", "Studio/gallery.py", "Studio/gallery.html.in",
    "Studio/work/Rooms/events.jsonl", "Studio/Rooms.jpg", "Studio/recordings.json", "Game/.gitignore",
]
OPTIONAL = [
    ".gitignore", ".gitattributes", "README.md", "COMPACT.md", "Start.html", "How to play.txt", "Game/Play.html",
    "Downloads/Bubble-Wash-Kingdom.zip", "Downloads/Bubble-Wash-Continue.zip",
    "Downloads/Bubble-Wash-Portable.zip",
]
DIRS = [
    "Studio/guides", "Archived-story", "Design notes", "Screens", "Videos", "Clips", "Previews",
    "Game/app/src", "Game/web", "Game/native", "Game/scripts", "Game/test", "Studio/tests",
]
EXCLUDE = {"private", "build", ".git", "node_modules", ".gradle", "work", "__pycache__", ".cache"}
SKIP = (".apk", ".aab", ".idsig", ".p12", ".jks", ".pass", ".key", ".pem", ".keystore",
        ".log", ".pyc", ".zip", ".local.html", ".env", ".part", ".part.mp4")
STORED = (".png", ".webp", ".jpg", ".mp4", ".zip")


def package(out, compact=False):
    assert not out.exists(), f"Pick a new filename to preserve the previous transfer: {out}"
    out.parent.mkdir(exist_ok=True, parents=True)
    if compact or not (ROOT / "SCREENS.html").is_file():
        # Keep the same timeline, manifest and handoff in both compact workflows.
        subprocess.run([sys.executable, str(ROOT / "Studio/checkpoint.py"), str(out)], check=True)
        return
    members = {name: ROOT/name for name in REQUIRED}
    members.update({name: ROOT/name for name in OPTIONAL if (ROOT/name).is_file()})
    for folder in DIRS:
        for p in sorted((ROOT / folder).rglob("*")):
            name = p.relative_to(ROOT)
            if p.is_dir() or EXCLUDE.intersection(name.parts):
                continue
            if p.name.lower().endswith(SKIP) or p.name in {"local.properties", ".DS_Store"} or p.name.startswith(".env."):
                continue
            members[name.as_posix()] = p
    assert "Game/web/art/landing.mp4" in members
    assert "Start.html" not in members or all(
        f"Clips/{i:02} {name}.mp4" in members for i,name in enumerate(("Wash","Rinse","Spin","Done"),1)
    )
    manifest = []
    for name,p in members.items():
        assert p.is_file() and not p.is_symlink() and p.resolve()==p and p!=out, name
        manifest.append(f"{sha256(p.read_bytes()).hexdigest()}  {name}\n")
    hashes = "".join(manifest).encode()
    tmp = out.with_name("." + out.name + ".part")
    with zipfile.ZipFile(tmp, "w") as z:
        for name,p in members.items():
            stored = name.lower().endswith(STORED)
            z.write(p, name, compress_type=zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED)
        z.writestr("SHA256SUMS", hashes, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(tmp) as z:
        assert z.testzip() is None and set(z.namelist()) == set(members) | {"SHA256SUMS"}
        assert len(z.namelist())==len(members)+1 and z.read("SHA256SUMS")==hashes
        for name, p in members.items():
            assert z.read(name) == p.read_bytes(), name
    tmp.replace(out)
    print(f"Verified {len(members)+1} files in {out} ({out.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    args = sys.argv[1:]
    compact = args[:1] == ["--compact"]
    if compact:
        args = args[1:]
    if len(args) != 1 or not args[0].lower().endswith(".zip"):
        raise SystemExit("Usage: python3 Studio/package.py [--compact] /path/to/new-backup.zip")
    package(Path(args[0]).resolve(), compact)
