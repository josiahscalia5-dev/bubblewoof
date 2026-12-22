"""Build a local screen gallery and an optional standalone review ZIP."""
raise SystemExit("This tool belongs to the earlier version with four other rooms (branch main). The game as it is now: see README.md and Studio/video-copy/NOW.md.")
from argparse import ArgumentParser
from hashlib import sha256
from html import escape
from pathlib import Path
from struct import unpack
from urllib.parse import quote
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

TEMPLATE = Path(__file__).with_name("gallery.html.in")
ART = ("Game/web/art/nunito.ttf", "Game/web/art/Nunito-LICENSE.txt", "Game/web/art/yarn.webp")
LABELS = {
    "opening": "Opening", "ride": "Four rooms", "ending": "Homecoming",
    "controls": "Controls", "hd": "HD stills", "sizes": "Screen sizes", "watch": "Play & watch",
}
STORY = [
    ("title", "Title screen"), ("intro", "In the laundry basket"), ("loading", "Loading the washer"),
    ("start-washer", "Mia starts the wash"), ("alone", "Inside the drum"), ("surprise", "Pip wakes up"),
    ("whirlpool", "Into the whirlpool"), ("smile", "Ready to ride"), ("orbit", "Camera handoff"),
]
RIDE = [
    (0, "Wash begins"), (899, "Leaving Wash"), (960, "Bubble Cavern"), (1120, "Rinse"),
    (1295, "Over the falls"), (1480, "Heart of buttons"), (1799, "Leaving Rinse"),
    (1800, "Spin begins"), (1960, "Inside the glass"), (2320, "Spiral of buttons"),
    (2699, "Leaving Spin"), (2700, "Done begins"), (2940, "The golden current"),
    (3150, "The star door"), (3370, "The final approach"), (3419, "Through the door"),
]
ENDING = [
    (3420, "Back in the laundry room"), (3458, "The drop"), (3465, "On the clean towels"),
    (3519, "Before Mia returns"), (3520, "Mia appears"), (3599, "The basket lift"),
]
CONTROLS = [
    ("touch-jump", "Swipe to jump"), ("edge-right", "Steering right"), ("pause", "Paused"),
    ("pause-muted", "Sound off"), ("retry", "Time’s up"),
]
HD = {240:"Wash tunnel", 292:"Foam jump", 540:"Wash boost", 1150:"Bubble Cavern",
      1480:"Heart of buttons", 2320:"Spiral of buttons", 2550:"Rainbow rings", 2980:"Golden approach",
      3300:"Star door", 3465:"Landing", 3520:"Mia returns", 3599:"Basket lift"}


def groups(root):
    shots = root / "Screens"
    available = {p.relative_to(shots).as_posix(): p for p in shots.rglob("*.png")}
    sections = {key: [] for key in LABELS}

    def add(group, stem, label, details=""):
        name = stem + ".png"
        if name not in available:
            return
        file = available.pop(name)
        assert not file.is_symlink() and file.resolve().is_relative_to(shots.resolve())
        with file.open("rb") as f:
            header = f.read(24)
        assert header[:8] == b"\x89PNG\r\n\x1a\n", file
        w, h = unpack(">II", header[16:24])
        note = details or f"{w} × {h} px"
        href = file.relative_to(root).as_posix()
        sections[group].append((href, label, note, w, h))

    for stem, label in STORY:
        add("opening", stem, label, {"surprise":"Film frame 227", "whirlpool":"Film frame 228"}.get(stem,""))
    for key, frames in (("ride", RIDE), ("ending", ENDING)):
        for n, label in frames:
            add(key, f"endtoend-{n}", label, f"{n / 60:.2f} s · frame {n}")
    add("ending", "home", "Final score")
    for stem, label in CONTROLS:
        add("controls", stem, label)
    for n, label in HD.items():
        room = ("Wash", "Rinse", "Spin", "Done")[n//900]
        add("hd", f"HD/{room}-{n:04}", label, f"{room} · {n / 60:.2f} s")
    for w, h in [(320,568),(360,800),(393,873),(412,915),(432,864),(768,1024),(915,412)]:
        for prefix, label in (("menu","Title"),("play","Ride")):
            add("sizes", f"{prefix}-{w}", f"{label} · {w} × {h}", "Browser viewport")
    add("watch","Start-screen","Play or watch")
    for w in (320,360,393,568,768,915,1280):
        for prefix, label in (("start","Start page"),("video","Room player")):
            add("watch", f"Player/{prefix}-{w}", f"{label} · {w} px")
    assert not available, f"Add titles for these screenshots: {sorted(available)}"
    return {key: rows for key, rows in sections.items() if rows}


def build(root, archive=None):
    root = root.resolve()
    sections = groups(root)
    assert sections, "The screen gallery requires a Screens folder with PNG files."
    filters, pages, assets = [], [], list(ART)
    for key, rows in sections.items():
        title = escape(LABELS[key])
        filters.append(f'<button aria-pressed="false" data-section="{key}">{title}</button>')
        pages.append(f'<section id="{key}"><h2>{title} <span>{len(rows)}</span></h2><div class="grid">')
        for path, label, note, w, h in rows:
            assets.append(path)
            style = "shot wide" if w > h else "shot"
            src = quote(path, safe="/")
            pages.append(
                f'<a class="{style}" href="{src}"><img loading="lazy" decoding="async" width="{w}" height="{h}" '
                f'src="{src}" alt="{escape(label)}"><b>{escape(label)}</b><small>{escape(note)}</small></a>'
            )
        pages.append("</div></section>")
    page = TEMPLATE.read_text().replace("<!--FILTERS-->", "".join(filters)).replace("<!--SECTIONS-->", "\n".join(pages))
    plain = page.replace("<!--PLAY-->", "")
    play = '<a class="cta" href="Game/Play.html">Play game</a>' if (root/"Game/Play.html").is_file() else ""
    (root/"SCREENS.html").write_text(page.replace("<!--PLAY-->", play))
    print("Indexed", sum(map(len,sections.values())), "screens in", len(sections), "sections.")
    if not archive:
        return
    archive = archive.resolve()
    assert not archive.exists(), "Use a new filename for this review."
    archive.parent.mkdir(parents=True,exist_ok=True)
    files = {"SCREENS.html":plain.encode()}
    for path in assets:
        f = root/path
        assert f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(root)
        files[path] = f.read_bytes()
    files["SHA256SUMS"] = "".join(f"{sha256(b).hexdigest()}  {key}\n" for key,b in files.items()).encode()
    temp = archive.with_suffix(".zip.part")
    with ZipFile(temp,"w") as z:
        for key, content in files.items():
            method = ZIP_STORED if key.endswith((".png",".webp")) else ZIP_DEFLATED
            z.writestr(key, content, compress_type=method)
    with ZipFile(temp) as z:
        assert not z.testzip() and len(z.namelist()) == len(files)
        assert all(z.read(k)==v for k,v in files.items())
    temp.replace(archive)
    print(f"Verified {len(files)} files in {archive} ({archive.stat().st_size:,} bytes).")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path,nargs="?",default=TEMPLATE.parents[1])
    parser.add_argument("--zip",dest="archive",type=Path)
    build(**vars(parser.parse_args()))
