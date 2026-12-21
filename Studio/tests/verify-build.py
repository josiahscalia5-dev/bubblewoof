"""Check an offline game and its Android package against the working source."""
import base64
import sys
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "Game/web"


class Gallery(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images, self.links = [], []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "img" and attributes.get("src"):
            self.images.append(attributes["src"])
        if tag == "a" and attributes.get("href"):
            self.links.append(attributes["href"])


def verify_app(apk):
    files = {p.relative_to(WEB).as_posix(): p.read_bytes() for p in WEB.rglob("*") if p.is_file()}
    with zipfile.ZipFile(apk) as app:
        assert app.testzip() is None
        names = {key[7:] for key in app.namelist() if key.startswith("assets/")}
        native = "mobile.js" in names
        extra = {"mobile.js", "textures.txt", "QuickJS-LICENSE.txt"} if native else set()
        assert names == set(files) | extra, names ^ (set(files) | extra)
        if native:
            bundle = app.read("assets/mobile.js")
            assert (ROOT / "Game/native/mobile.js").read_bytes() in bundle
            for name, data in files.items():
                if name.endswith(".js"):
                    assert data in bundle, name
            assert "QuickJS" in app.read("assets/QuickJS-LICENSE.txt").decode()
            assert sorted(app.read("assets/textures.txt").decode().splitlines()) == sorted(n for n in files if n.endswith(".webp"))
            for abi in ("arm64-v8a", "armeabi-v7a", "x86_64", "x86"):
                lib = app.read(f"lib/{abi}/libkingdom.so")
                assert lib[:4] == bytes([127]) + b"ELF" and b"KingdomActivity_nativeFrame" in lib
            print("Verified the Android script bundle, four native libraries and QuickJS license.")
        for name, data in files.items():
            assert app.read("assets/" + name) == data, name
        assert {"classes.dex", "AndroidManifest.xml", "resources.arsc"} <= set(app.namelist())
        assert not any(n.endswith((".p12", ".key", ".pass", ".jks", ".keystore")) for n in app.namelist())
    print(f"APK contains all {len(files)} source assets without modification.")

def verify_browser(html):
    files = {p.relative_to(WEB).as_posix(): p.read_bytes() for p in WEB.rglob("*") if p.is_file()}
    page = Path(html).read_text(encoding="utf8")
    assert "<script src=" not in page and "url(art/" not in page
    for name, data in files.items():
        if name.endswith((".ttf", ".mp4", ".webp")):
            assert base64.b64encode(data).decode() in page, name
        elif name.endswith((".js", ".txt")):
            chunks = data.decode("utf8").split("const media=name=>('art/'+name);")
            assert all(chunk in page for chunk in chunks), name
    print("Offline edition embeds the scripts, art, movie, typeface and license.")

    if (ROOT / "COMPACT.md").is_file() and not (ROOT / "SCREENS.html").exists():
        print("Compact transfer. The optional gallery is stored in the full archive.")
        return
    gallery = Gallery()
    gallery.feed((ROOT / "SCREENS.html").read_text(encoding="utf8"))
    # The gallery is built from the current screenshots. Compare the paths
    # directly so omissions and duplicates cannot hide behind a fixed count.
    shots = {p.relative_to(ROOT).as_posix() for p in (ROOT / "Screens").rglob("*.png")}
    shown = [unquote(src) for src in gallery.images]
    assert shots and len(shown) == len(shots) and set(shown) == shots, set(shown) ^ shots
    linked = {unquote(link) for link in gallery.links}
    assert shots <= linked
    for src in gallery.links + gallery.images:
        url = urlsplit(src)
        assert not url.netloc and not url.scheme, src
        p = (ROOT / unquote(url.path)).resolve()
        assert ROOT in p.parents and p.is_file(), src
    print(f"All {len(gallery.images)} current screenshots have working local links.")


def verify(apk, html):
    if apk != "--web-only":
        verify_app(apk)
    verify_browser(html)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 Studio/tests/verify-build.py <game.apk|--web-only> game.html")
    verify(*sys.argv[1:])
