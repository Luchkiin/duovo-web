"""Renders the link-preview images and the home-screen icon with headless Google Chrome.

    python3 build.py --release && python3 tools/share-images.py && python3 build.py --release

Run it when the headline, the example cards, the colours or the logo change. The headline, cards and logotype are
taken from the built pages in docs/, so the images match the site. The last build copies the result into docs/.

The invite cards (U11) are drawn here: the logotype, the headline and the icon for a list or a trip. The same
picture is shown for every invite, so it has no name and no code.

Output: assets/share/duovo-sv.png and duovo-en.png, invite-join-*.png and invite-trip-*.png (1200 x 630), assets/share/apple-touch-icon.png (180 x 180).
Chrome runs with an empty temporary profile and only opens files from this folder.
"""
import pathlib, re, struct, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = ROOT / "assets/share"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# What the app holds, in one line. Same order as the start page.
LINE = {"sv": "Listor för inköp, packning, resor och sysslor.",
        "en": "Lists for groceries, packing, trips and chores."}

CSS = """
html, body { width: 1200px; height: 630px; overflow: hidden; }
.share { position: relative; width: 1200px; height: 630px; }
.text { position: absolute; left: 72px; top: 72px; bottom: 72px; width: 530px; display: flex; flex-direction: column; }
.text .logo svg { width: 176px; }
.text h1 { margin-top: auto; font-size: 70px; }
.text p { margin: 24px 0 0; font-size: 28px; line-height: 1.4; color: var(--ink-2); text-wrap: balance; }
.share .cards { position: absolute; left: 646px; top: 52px; width: 500px; max-width: none; }
"""


def shoot(name, width, height, page):
    with tempfile.TemporaryDirectory() as tmp:
        src = pathlib.Path(tmp) / "page.html"
        src.write_text(page)
        target = OUT / name
        target.unlink(missing_ok=True)
        subprocess.run([CHROME, "--headless=new", f"--user-data-dir={tmp}/profile", "--no-first-run", "--disable-gpu",
                        "--hide-scrollbars", "--force-device-scale-factor=1", "--allow-file-access-from-files",
                        "--blink-settings=preferredColorScheme=1", "--virtual-time-budget=3000",
                        f"--window-size={width},{height}", f"--screenshot={target}", src.as_uri()],
                       check=True, capture_output=True, timeout=60)
    size = struct.unpack(">II", target.read_bytes()[16:24])
    if size != (width, height):
        sys.exit(f"{name}: got {size}, expected {(width, height)}")
    print(f"{target.relative_to(ROOT)}  {width} x {height}  {target.stat().st_size} B")


def one(pattern, text):
    return re.search(pattern, text, re.S).group(0)


OUT.mkdir(exist_ok=True)
for lang, path in (("sv", "index.html"), ("en", "en/index.html")):
    built = (DOCS / path).read_text()
    logo = one(r'<a class="logo".*?</a>', built)
    h1 = one(r"<h1 .*?</h1>", built)
    cards = one(r'<figure class="cards".*?</figure>', built)
    shoot(f"duovo-{lang}.png", 1200, 630, f"""<!doctype html><html lang="{lang}"><meta charset="utf-8">
<link rel="stylesheet" href="{(DOCS / 'assets/site.css').as_uri()}"><style>{CSS}</style>
<div class="share"><div class="text">{logo}{h1}<p>{LINE[lang]}</p></div>{cards}</div></html>""")

# The invite cards: one for lists and one for trips, in both languages (LK-5, LK-6).
INVITE_CSS = """
html, body { width: 1200px; height: 630px; overflow: hidden; }
.share { width: 1200px; height: 630px; padding: 72px; display: flex; flex-direction: column; }
.share .logo svg { width: 190px; }
.share h1 { margin-top: auto; font-size: 92px; max-width: 1000px; }
.share .tile { width: 112px; height: 112px; border-radius: 32px; margin-left: auto; }
.share .tile svg { width: 60px; height: 60px; }
.share .top { display: flex; align-items: center; }
"""
INVITE = {("join", "sv"): ("j/", 'Du är <span class="serif">inbjuden</span> till en delad lista'),
          ("join", "en"): ("en/j/", 'You\'re <span class="serif">invited</span> to a shared list'),
          ("trip", "sv"): ("r/", 'Du är <span class="serif">inbjuden</span> till en delad resa'),
          ("trip", "en"): ("en/r/", 'You\'re <span class="serif">invited</span> to a shared trip')}
for (key, lang), (path, headline) in INVITE.items():
    logo = one(r'<a class="logo".*?</a>', (DOCS / path / "index.html").read_text())
    name, tint = ("Share", "sage") if key == "join" else ("Itinerary", "sky")
    icon = (ROOT / f"source/icons/{name}.svg").read_text().replace('"black"', '"currentColor"')
    shoot(f"invite-{key}-{lang}.png", 1200, 630, f"""<!doctype html><html lang="{lang}"><meta charset="utf-8">
<link rel="stylesheet" href="{(DOCS / 'assets/site.css').as_uri()}"><style>{INVITE_CSS}</style>
<div class="share"><div class="top">{logo}<span class="tile tile--{tint}">{icon}</span></div><h1>{headline}</h1></div></html>""")

# iOS rounds the corners itself, so the icon fills the whole square: no rounded corners and no outline.
# The rings are the app's own icon layers; right below left, as in AppIcon.icon.
rings = "".join(one(r"<path.*?/>", (ROOT / f"source/logos/app-icon-ring-{side}.svg").read_text()) for side in ("left", "right"))
shoot("apple-touch-icon.png", 180, 180, f"""<!doctype html><style>body{{margin:0;background:#F4F1EB}}svg{{display:block}}</style>
<svg width="180" height="180" viewBox="0 0 1024 1024">{rings}</svg>""")
