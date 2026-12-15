"""Builds the site from one template per page, so Swedish and English stay in step.

    python3 build.py            draft of every page in preview/ (local only, never published; privacy and
                                support need drafts/pages.py, which is gitignored and never in the repo):
                                undecided parts are highlighted and a draft banner is shown
    python3 build.py --release  the pages in RELEASE_PAGES only, in docs/ (what GitHub Pages publishes),
                                plus 404.html and Apple's file for the invite links, without draft banner or links to unreleased pages; refuses to build while
                                any of those pages has an undecided part. Writes release-files.txt.
"""
import hashlib, html, json, pathlib, re, shutil, sys

# Paths relative to this file, so the build works wherever the folder lives.
ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "source"     # Figma exports copied from References/Figma (see source/README.md)
ASSETS = ROOT / "assets"  # CSS, fonts and email logos, copied into the built site
RELEASE = "--release" in sys.argv
OUT = ROOT / ("docs" if RELEASE else "preview")
MANIFEST = ROOT / "release-files.txt"
# Custom domain for GitHub Pages. --release writes it to docs/CNAME, so GitHub doesn't add its own commit
# (domain verified on the GitHub account 2026-10-30, see planning/Domankoppling.md).
DOMAIN = "duovo.app"

# Apple reads this file to know that the app may open the invite links (universal links). The team id in front of the bundle
# id is public in every app that uses links. Only the four invite addresses open the app; the rest stays in the browser.
APP_ID = "2849SY5GB5.com.duovo.Duovo"
AASA = ".well-known/apple-app-site-association"
# What a release contains of the invite links (U11). Each step is its own decision by Lucas:
#   "off"   nothing                                  (now)
#   "test"  Apple's file and the pages for lists     (the test that a real link opens the app and shows its card)
#   "live"  also the pages for trips                 (before an app with the links reaches anyone)
INVITE_STAGE = "test"
INVITE_PAGES = {"off": (), "test": ("join",), "live": ("join", "trip")}

# Support and privacy (L6). Each step needs Lucas's yes, since a push to main publishes it:
#   "off"      neither                                   (now)
#   "support"  the support page; it has no undecided parts, and its link to the privacy page is left out
#   "live"     both; needs the final privacy text in legal.py (decision 1.9: after duovo-prod and a tested account deletion)
LEGAL_STAGE = "support"
LEGAL_PAGES = {"off": (), "support": ("support",), "live": ("privacy", "support")}

# The pages in the public version.
RELEASE_PAGES = ("home",) + INVITE_PAGES[INVITE_STAGE] + LEGAL_PAGES[LEGAL_STAGE]
BUILT_PAGES = RELEASE_PAGES if RELEASE else ("home", "join", "trip", "privacy", "support")


def svg_current(path, cls=None):
    s = path.read_text()
    s = s.replace('"black"', '"currentColor"')
    s = re.sub(r'\s(width|height)="[^"]*"', "", s, count=2)
    attrs = ' aria-hidden="true" focusable="false"' + (f' class="{cls}"' if cls else "")
    return s.replace("<svg", "<svg" + attrs, 1).strip()


def icon(name):
    return svg_current(SRC / "icons" / f"{name}.svg")


LOGO = svg_current(SRC / "logos/logotype-large-light.svg")
SYMBOL = svg_current(SRC / "logos/symbol-small-light.svg", "symbol")
TICK = '<svg aria-hidden="true" focusable="false" viewBox="0 0 12 12"><path d="M2.5 6.5 L4.8 8.8 L9.5 3.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'

# Pages per language: key -> path below the site root. The language switch links each page to its counterpart.
PATHS = {
    "sv": {"home": "", "join": "j/", "trip": "r/", "privacy": "integritet/", "support": "support/"},
    "en": {"home": "en/", "join": "en/j/", "trip": "en/r/", "privacy": "en/privacy/", "support": "en/support/"},
}

UI = {
    "sv": dict(other_label="English", privacy="Integritet", support="Support",
               coming="Sidor om integritet och support kommer.",
               draft="Utkast – inte publicerat. Gula markeringar saknar beslut eller verifiering och ska åtgärdas före publicering.",
               launch="Anpassas till den version som lanseras", verify="Avsedd funktion – verifieras före publicering"),
    "en": dict(other_label="Svenska", privacy="Privacy", support="Support",
               coming="Pages on privacy and support are on their way.",
               draft="Draft – not published. Yellow highlights lack a decision or verification and must be resolved before publishing.",
               launch="Adjust to the version that is released", verify="Intended behaviour – verify before publishing"),
}

# Link previews (iMessage, WhatsApp, Slack …). The images are made by tools/share-images.py from the built start page.
SHARE_ALT = {
    "sv": "Duovo: Lite mer ordning i vardagen. Listor för inköp, packning, resor och sysslor.",
    "en": "Duovo: A little more order in everyday life. Lists for groceries, packing, trips and chores.",
}
LOCALE = {"sv": "sv_SE", "en": "en_GB"}

CONTACT = "hej@duovo.app"  # decided 2026-10-29; forwarding verified with a delivery test (planning/Kontaktadress.md)
CONTACT_LINK = f'<a href="mailto:{CONTACT}">{CONTACT}</a>'

# ── Start page ─────────────────────────────────────────────────────────────

HOME = {
    "sv": dict(
        title="Duovo – listor för vardagen",
        description="Duovo är en app med listor för inköp, packning, resor och sysslor. Appen är under utveckling.",
        status="Under utveckling",
        h1='Lite mer <span class="serif">ordning</span> i vardagen.',
        lede="Duovo samlar inköp, packning, resor och sysslor på ett ställe, för dig och dem du delar vardagen med. Lugnt, snabbt och utan tjafs.",
        note="Duovo finns inte att ladda ner ännu.",
        cards_label="Exempel på två listor i Duovo: en inköpslista där två av fem varor är klara och en packlista med uppsättningen Kläder.",
        g_title="Lördagshandling", g_sub="5 varor",
        g_items=[("Mjölk", True), ("Bröd", True), ("Kaffe", False), ("Bananer", False), ("Ägg", False)],
        g_progress="<strong>2</strong> av 5 klara",
        p_title="Stughelg", p_sub="3 saker", p_section="Kläder",
        p_items=[("Ylletröja", True), ("Regnjacka", False), ("Yllesockor", False)],
        p_added="Kläder tillagd", p_chips=["Hygien", "Utomhus", "Teknik"],
        f_heading='Fyra sorters listor, <span class="serif">gjorda</span> för vardagen.',
        features=[
            ("Grocery", "tile--sage", "Inköpslistor",
             "Skriv upp det som behövs och bocka av i butiken. Du ser hela tiden hur mycket som är kvar."),
            ("Packing", "tile--clay", "Packlistor",
             "Börja från färdiga uppsättningar för kläder, hygien, utomhus och teknik. Sakerna hamnar i sektioner, och där kan du lägga till, byta namn på och ta bort saker."),
            ("Itinerary", "tile--sky", "Resor",
             "Samla platser, boende och transport. Lägg sedan upp resan dag för dag."),
            ("Household supplies", "tile--rose", "Sysslor",
             "Välj hur ofta en syssla återkommer och vem som gör den, eller turas om. Du ser vad som är kvar i dag."),
            ("Share", "tile--ink", "Dela listan",
             "Bjud in med en kod, så skriver och bockar ni av i samma lista. Ändringarna synkas mellan era enheter."),
            ("Undo", "tile--ink", "Ångra direkt",
             "Byt namn på en sak eller ta bort den när du vill. Blev det fel? Tryck på Ångra så är den tillbaka."),
        ],
        s_heading='Duovo är under <span class="serif">utveckling.</span>',
        s_body="Appen provas i liten skala just nu. Det finns ingen nedladdning ännu, och den här sidan uppdateras när det finns något att prova.",
    ),
    "en": dict(
        title="Duovo – lists for everyday life",
        description="Duovo is an app with lists for groceries, packing, trips and chores. The app is in development.",
        status="In development",
        h1='A little more <span class="serif">order</span> in everyday life.',
        lede="Duovo keeps groceries, packing, trips and chores in one place, for you and the people you share everyday life with. Calm, fast, no clutter.",
        note="Duovo isn't available to download yet.",
        cards_label="Two example lists in Duovo: a grocery list with two of five items done, and a packing list with the Clothing set.",
        g_title="Saturday shop", g_sub="5 items",
        g_items=[("Milk", True), ("Bread", True), ("Coffee", False), ("Bananas", False), ("Eggs", False)],
        g_progress="<strong>2</strong> of 5 done",
        p_title="Cabin weekend", p_sub="3 items", p_section="Clothing",
        p_items=[("Wool sweater", True), ("Rain jacket", False), ("Wool socks", False)],
        p_added="Clothing added", p_chips=["Toiletries", "Outdoor", "Tech"],
        f_heading='Four kinds of lists, <span class="serif">made</span> for everyday life.',
        features=[
            ("Grocery", "tile--sage", "Grocery lists",
             "Write down what you need and tick it off in the shop. You always see how much is left."),
            ("Packing", "tile--clay", "Packing lists",
             "Start from ready-made sets for clothing, toiletries, outdoor and tech. Items land in sections, where you can add, rename and remove items."),
            ("Itinerary", "tile--sky", "Trips",
             "Gather places, stays and transport. Then plan the trip day by day."),
            ("Household supplies", "tile--rose", "Chores",
             "Choose how often a chore repeats and who does it, or take turns. You see what's left today."),
            ("Share", "tile--ink", "Share a list",
             "Invite people with a code, and write and tick off in the same list. Changes sync between your devices."),
            ("Undo", "tile--ink", "Undo right away",
             "Rename an item or delete it whenever you like. Made a mistake? Tap Undo and it's back."),
        ],
        s_heading='Duovo is in <span class="serif">development.</span>',
        s_body="The app is being tested on a small scale right now. There's no download yet, and this page will be updated when there's something to try.",
    ),
}

# ── Invite pages (U11) ─────────────────────────────────────────────────────
# `note` changes with the app's release (LK-19): now, during external TestFlight (text decided in that plan) and in the App Store.
# Same words as the app and its message (App/Duovo: Docs/Listor/Krav-Inbjudningslank-2026-12-14.md §4).

INVITE = {
    "sv": dict(
        title={"join": "Du är inbjuden till en delad lista", "trip": "Du är inbjuden till en delad resa"},
        description="Öppna inbjudan i Duovo.",
        h1='Du är <span class="serif">inbjuden</span>',
        lede={"join": "Någon vill dela en lista med dig i Duovo, en app för gemensamma listor.",
              "trip": "Någon vill dela en resa med dig i Duovo, en app för gemensamma listor."},
        code_label="Inbjudningskod", copy="Kopiera kod", copied="Kopierad",
        missing="Koden finns i meddelandet du fick.",
        how="Har du redan Duovo?",
        steps=["Öppna Duovo och gå till Profil.", "Tryck på ”Gå med i lista”.", "Skriv koden."],
        note="Duovo finns inte att ladda ner ännu."),
    "en": dict(
        title={"join": "You're invited to a shared list", "trip": "You're invited to a shared trip"},
        description="Open the invite in Duovo.",
        h1='You\'re <span class="serif">invited</span>',
        lede={"join": "Someone wants to share a list with you in Duovo, an app for shared lists.",
              "trip": "Someone wants to share a trip with you in Duovo, an app for shared lists."},
        code_label="Invite code", copy="Copy code", copied="Copied",
        missing="The code is in the message you got.",
        how="Already have Duovo?",
        steps=["Open Duovo and go to Profile.", "Tap “Join a list”.", "Enter the code."],
        note="Duovo isn't available to download yet."),
}

# Reads the code after "#" (the app's rules: 31 characters, spaces and hyphens don't count), shows it and keeps it when the
# language changes. Nothing is stored or sent. Without a valid code, or without JavaScript, the page shows the steps only.
INVITE_SCRIPT = """
  (function () {
    var card = document.getElementById("invite-code"), boxes = document.getElementById("invite-boxes"),
        missing = document.getElementById("invite-missing"), copy = document.getElementById("invite-copy"),
        label = copy.querySelector("span"), status = document.getElementById("invite-status"), shown = "", timer;
    function read() {
      var raw = location.hash.slice(1);
      try { raw = decodeURIComponent(raw); } catch (e) { raw = ""; }
      var code = raw.length <= 32 ? raw.replace(/[\\s-]/g, "").toUpperCase() : "";
      return /^[2-9A-HJKMNP-Z]{6}$/.test(code) ? code.slice(0, 3) + "-" + code.slice(3) : "";
    }
    function show() {
      shown = read();
      card.hidden = !shown;
      missing.hidden = !!shown;
      boxes.textContent = "";
      boxes.setAttribute("aria-label", shown.split("").join(" "));
      boxes.setAttribute("role", "img");
      shown.split("-").forEach(function (part, index) {
        if (index) { boxes.appendChild(document.createElement("span")).className = "code-dash"; }
        var half = boxes.appendChild(document.createElement("span"));
        half.className = "code-half";
        part.split("").forEach(function (character) {
          var box = half.appendChild(document.createElement("span"));
          box.className = "code-box";
          box.textContent = character;
        });
      });
      document.querySelectorAll("a.lang").forEach(function (a) { a.href = a.href.split("#")[0] + (shown ? "#" + shown : ""); });
    }
    copy.addEventListener("click", function () {
      navigator.clipboard.writeText(shown).then(function () {
        label.textContent = status.textContent = COPIED;
        clearTimeout(timer);
        timer = setTimeout(function () { label.textContent = COPY; status.textContent = ""; }, 3000);
      }, function () {
        var range = document.createRange();
        range.selectNodeContents(boxes);
        getSelection().removeAllRanges();
        getSelection().addRange(range);
      });
    });
    addEventListener("hashchange", show);
    show();
  })();
  """

# ── Privacy and support texts ──────────────────────────────────────────────
# Finished texts live in legal.py (in the repository). The privacy text stays in drafts/pages.py, which is excluded in
# .gitignore, until it is final. Drafts build it when the file exists; --release only ever reads legal.py.
import legal

def load_drafts():
    path = ROOT / "drafts" / "pages.py"
    if not path.exists():
        return None
    import importlib.util
    spec = importlib.util.spec_from_file_location("duovo_drafts", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DRAFTS = None if RELEASE else load_drafts()
PRIVACY_TEXT = legal.PRIVACY or (DRAFTS.PRIVACY if DRAFTS else None)
if "privacy" in BUILT_PAGES and PRIVACY_TEXT is None:
    if RELEASE:
        print("Not built: LEGAL_STAGE is live, but the privacy text isn't in legal.py yet")
        sys.exit(1)
    BUILT_PAGES = tuple(k for k in BUILT_PAGES if k != "privacy")
    print("drafts/pages.py not found: building without the privacy page")


# ── Rendering ──────────────────────────────────────────────────────────────

TODO = re.compile(r"\[\[(.+?)\]\]")
PASSAGE = re.compile(r"\{\{(launch|verify)\|(.+?)\}\}", re.S)
undecided = []


def todo(text, where):
    lang = where[:2]
    text = text.replace("{contact}", CONTACT_LINK)

    def mark(m):
        undecided.append(f"{where}: {m.group(1)}")
        return f'<mark class="todo">{html.escape(m.group(1))}</mark>'

    def passage(m):
        kind, inner = m.group(1), m.group(2)
        plain = re.sub(r"<[^>]+>|\[\[|\]\]", "", inner)
        undecided.append(f"{where}: ({kind}) {plain[:60]}…")
        return (f'<span class="cond"><span class="cond-label">{UI[lang][kind]}:</span> '
                f"{TODO.sub(mark, inner)}</span>")

    return TODO.sub(mark, PASSAGE.sub(passage, text))


def rel(lang, key):
    """Relative prefix from a page back to the site root."""
    return "../" * PATHS[lang][key].count("/")


def link(from_lang, from_key, to_lang, to_key):
    return rel(from_lang, from_key) + PATHS[to_lang][to_key] or "./"


def layout(lang, key, title, description, body, share=None, share_alt=None, head="", script=""):
    other = "en" if lang == "sv" else "sv"
    root = rel(lang, key)
    u = UI[lang]
    banner = "" if RELEASE else f'<div class="draft-banner" role="note">{u["draft"]}</div>\n  '
    switch = link(lang, key, other, key)
    share, share_alt = share or f"duovo-{lang}", share_alt or SHARE_ALT[lang]
    nav = lambda k, label: (f'<a href="{link(lang, key, lang, k)}"' + (' aria-current="page"' if k == key else "") + f">{label}</a>")
    # Link only to pages this build contains; otherwise say they are on their way.
    if "support" in BUILT_PAGES:
        footer_middle = (f'<nav class="footer-nav" aria-label="Duovo">' + (nav("privacy", u["privacy"]) if "privacy" in BUILT_PAGES else "")
                         + f'{nav("support", u["support"])}</nav>')
    else:
        footer_middle = f'<p>{u["coming"]}</p>'
    return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta name="theme-color" content="#F4F1EB" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#13120E" media="(prefers-color-scheme: dark)">
  <link rel="alternate" hreflang="sv" href="https://duovo.app/{PATHS['sv'][key]}">
  <link rel="alternate" hreflang="en" href="https://duovo.app/{PATHS['en'][key]}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Duovo">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="https://{DOMAIN}/{PATHS[lang][key]}">
  <meta property="og:locale" content="{LOCALE[lang]}">
  <meta property="og:locale:alternate" content="{LOCALE[other]}">
  <meta property="og:image" content="https://{DOMAIN}/assets/share/{share}.png">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{share_alt}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="{root}assets/img/icon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="{root}assets/share/apple-touch-icon.png">
  <link rel="preload" href="{root}assets/fonts/Onest-Variable.ttf" as="font" type="font/ttf" crossorigin>
  <link rel="stylesheet" href="{root}assets/site.css">{head}
</head>
<body>
  {banner}<header class="site-header">
    <div class="wrap">
      <a class="logo" href="{link(lang, key, lang, 'home')}" aria-label="Duovo">{LOGO}</a>
      <a class="lang" href="{switch}" hreflang="{other}" lang="{other}">{u['other_label']}</a>
    </div>
  </header>

  <main>
{body}
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <div class="footer-brand">{SYMBOL}<p>© 2026 Duovo</p></div>
      {footer_middle}
      <a class="lang" href="{switch}" hreflang="{other}" lang="{other}">{u['other_label']}</a>
    </div>
  </footer>{script}
</body>
</html>
"""


def items(rows):
    out = []
    for name, done in rows:
        cls = ' class="is-done"' if done else ""
        tick = TICK if done else ""
        out.append(f'<li{cls}><span class="box">{tick}</span><span class="label">{name}</span></li>')
    return "\n              ".join(out)


def home(lang):
    t = HOME[lang]
    feats = "\n".join(
        f"""        <li class="feature">
          <span class="tile {cls}">{icon(ic)}</span>
          <h3>{h}</h3>
          <p>{p}</p>
        </li>""" for ic, cls, h, p in t["features"])
    chips = "\n              ".join(f'<span class="chip">{icon("Plus")}{c}</span>' for c in t["p_chips"])
    body = f"""    <section class="hero" aria-labelledby="hero-title">
      <div class="wrap">
        <div>
          <p class="status">{t['status']}</p>
          <h1 id="hero-title">{t['h1']}</h1>
          <p class="lede">{t['lede']}</p>
          <p class="note">{t['note']}</p>
        </div>

        <figure class="cards" role="img" aria-label="{t['cards_label']}">
          <div class="card card--grocery" aria-hidden="true">
            <div class="card-head">
              <span class="tile tile--sage">{icon('Grocery')}</span>
              <div><div class="card-title">{t['g_title']}</div><div class="card-sub">{t['g_sub']}</div></div>
            </div>
            <ul class="items">
              {items(t['g_items'])}
            </ul>
            <div class="progress">
              <div class="progress-bar"><span style="width: 40%"></span></div>
              <div class="progress-text">{t['g_progress']}</div>
            </div>
          </div>
          <div class="card card--packing" aria-hidden="true">
            <div class="card-head">
              <span class="tile tile--clay">{icon('Packing')}</span>
              <div><div class="card-title">{t['p_title']}</div><div class="card-sub">{t['p_sub']}</div></div>
            </div>
            <div class="section-label">{t['p_section']}</div>
            <ul class="items">
              {items(t['p_items'])}
            </ul>
            <div class="chips">
              <span class="chip chip--added">{icon('Check')}{t['p_added']}</span>
              {chips}
            </div>
          </div>
        </figure>
      </div>
    </section>

    <section class="features" aria-labelledby="features-title">
      <div class="wrap">
        <h2 id="features-title">{t['f_heading']}</h2>
        <ul class="feature-grid">
{feats}
        </ul>
      </div>
    </section>

    <section class="status-block" aria-labelledby="status-title">
      <div class="wrap">
        <div class="status-card">
          <h2 id="status-title">{t['s_heading']}</h2>
          <p>{t['s_body']}</p>
        </div>
      </div>
    </section>"""
    return layout(lang, "home", t["title"], t["description"], body)


def invite(lang, key):
    """The page behind an invite link (U11, LK-17-LK-21), for whoever opens it without the app. The code is after the "#",
    which the browser never sends, so this is a plain page: it can't know whether the code is valid or the list's name."""
    t = INVITE[lang]
    steps = "\n".join(f"          <li>{s}</li>" for s in t["steps"])
    body = f"""    <section class="invite" aria-labelledby="invite-title">
      <div class="wrap">
        <h1 id="invite-title">{t['h1']}</h1>
        <p class="lede">{t['lede'][key]}</p>
        <p class="note">{t['note']}</p>

        <div class="invite-card{' invite-card--trip' if key == "trip" else ''}" id="invite-code" hidden>
          <h2 class="section-label">{t['code_label']}</h2>
          <p class="code-boxes" id="invite-boxes"></p>
          <button class="button" id="invite-copy" type="button">{icon('Copy')}<span>{t['copy']}</span></button>
          <p class="visually-hidden" id="invite-status" role="status"></p>
        </div>
        <p class="invite-missing" id="invite-missing">{t['missing']}</p>

        <h2 class="invite-how">{t['how']}</h2>
        <ol class="invite-steps" role="list">
{steps}
        </ol>
      </div>
    </section>"""
    return layout(lang, key, t["title"][key], t["description"], body, share=f"invite-{key}-{lang}", share_alt=t["title"][key],
                  head='\n  <meta name="robots" content="noindex">\n  <meta name="referrer" content="no-referrer">',
                  script="\n  <script>" + INVITE_SCRIPT.replace("COPIED", json.dumps(t["copied"])).replace("COPY", json.dumps(t["copy"])) + "</script>")


def privacy(lang):
    t = PRIVACY_TEXT[lang]
    where = f"{lang}/privacy"
    secs = "\n".join(
        f"""        <section>
          <h2>{h}</h2>
          {todo(b, where)}
        </section>""" for h, b in t["sections"])
    body = f"""    <article class="prose">
      <div class="wrap">
        <h1>{t['h1']}</h1>
        <p class="lede">{t['lede']}</p>
{secs}
        <p class="updated">{todo(t['updated'], where)}</p>
      </div>
    </article>"""
    return layout(lang, "privacy", t["title"], t["description"], body)


def support(lang):
    t = legal.SUPPORT[lang]
    where = f"{lang}/support"
    privacy_link = link(lang, "support", lang, "privacy")
    # The sentence that links to the privacy page is left out while that page isn't built.
    more = lambda m: (" " + m.format(privacy=privacy_link)) if m and "privacy" in BUILT_PAGES else ""
    faq = "\n".join(
        f"""          <div class="faq-item">
            <h3>{q}</h3>
            <p>{a}{more(m)}</p>
          </div>""" for q, a, m in t["faq"])
    body = f"""    <article class="prose">
      <div class="wrap">
        <h1>{t['h1']}</h1>
        <p class="lede">{t['lede']}</p>
        <section class="contact-card">
          <h2>{t['contact_heading']}</h2>
          <p>{todo(t['contact'], where)}</p>
        </section>
        <section>
          <h2>{t['faq_heading']}</h2>
{faq}
        </section>
      </div>
    </article>"""
    return layout(lang, "support", t["title"], t["description"], body)


def favicon():
    """The rings from the app icon without its plate, filling the square: Google shows the icon small inside a white
    circle of its own, so a plate and its margins leave the rings unreadable. White left ring on dark browser tabs."""
    left, right = re.findall(r"<path.*?/>", (SRC / "logos/app-icon-small-light.svg").read_text())
    return f"""<svg width="96" height="96" viewBox="11.5 11.5 25 25" fill="none" xmlns="http://www.w3.org/2000/svg">
<style>.ink {{ stroke: #000000 }} @media (prefers-color-scheme: dark) {{ .ink {{ stroke: #FFFFFF }} }}</style>
{left.replace('stroke="black"', 'class="ink" stroke="black"')}
{right}
</svg>
"""


def not_found():
    """GitHub Pages shows /404.html for any missing address, at any depth, so every path here starts at the site root.
    One page for both languages: GitHub can't pick one by address."""
    return f"""<!doctype html>
<html lang="sv">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Sidan finns inte – Duovo</title>
  <meta name="robots" content="noindex">
  <meta name="theme-color" content="#F4F1EB" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#13120E" media="(prefers-color-scheme: dark)">
  <link rel="icon" href="/assets/img/icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/assets/site.css">
</head>
<body>
  <header class="site-header">
    <div class="wrap">
      <a class="logo" href="/" aria-label="Duovo">{LOGO}</a>
    </div>
  </header>

  <main class="not-found">
    <div class="wrap">
      <h1>Sidan finns <span class="serif">inte.</span></h1>
      <p class="lede">Adressen kan vara fel, eller så har sidan flyttat.</p>
      <p><a class="lang" href="/">Till startsidan</a></p>
      <div class="not-found-other" lang="en">
        <p>This page doesn't exist. The address may be wrong, or the page has moved.</p>
        <p><a class="lang" href="/en/">Go to the start page</a></p>
      </div>
    </div>
  </main>
</body>
</html>
"""


RENDER = {"home": home, "join": lambda lang: invite(lang, "join"), "trip": lambda lang: invite(lang, "trip"), "privacy": privacy, "support": support}
pages = {}
for lang in ("sv", "en"):
    for key in BUILT_PAGES:
        pages[PATHS[lang][key]] = RENDER[key](lang)

if RELEASE and undecided:
    print("Not built: undecided parts remain in release pages:\n  " + "\n  ".join(undecided))
    sys.exit(1)

# Start from an empty output folder so nothing from an earlier build is left behind.
# docs/ keeps only .nojekyll; the release build writes CNAME itself.
KEEP = {".nojekyll"}
OUT.mkdir(exist_ok=True)
for item in OUT.iterdir():
    if item.name in KEEP:
        continue
    shutil.rmtree(item) if item.is_dir() else item.unlink()

for path, text in pages.items():
    target = OUT / path / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text)
if RELEASE:
    (OUT / "404.html").write_text(not_found())
# Made by every build that has an invite page, since the output folder is emptied first. The "#" part is the code, so a link without one also opens.
if "join" in BUILT_PAGES:
    (OUT / AASA).parent.mkdir(exist_ok=True)
    (OUT / AASA).write_text(json.dumps({"applinks": {"details": [{"appIDs": [APP_ID], "components": [
        {"/": "/" + PATHS[lang][key]} for lang in ("sv", "en") for key in ("join", "trip")]
        + [{"/": "/" + PATHS[lang][key].rstrip("/")} for lang in ("sv", "en") for key in ("join", "trip")]}]}}, indent=2) + "\n")
# The cards of invite pages this build leaves out stay out too: nothing of them is published before its own decision.
left_out = [f"invite-{key}-*" for key in ("join", "trip") if key not in BUILT_PAGES]
shutil.copytree(ASSETS, OUT / "assets", ignore=shutil.ignore_patterns(".DS_Store", *left_out))
(OUT / "assets/img").mkdir(exist_ok=True)
(OUT / "assets/img/icon.svg").write_text(favicon())

if RELEASE:
    (OUT / "CNAME").write_text(DOMAIN + "\n")
    # For search engines: every page they may index, each with its other language. Invite pages carry noindex and stay out.
    indexed = [k for k in BUILT_PAGES if k not in ("join", "trip")]
    alt = lambda k: "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="https://{DOMAIN}/{PATHS[l][k]}"/>' for l in ("sv", "en"))
    urls = "".join(f"\n  <url>\n    <loc>https://{DOMAIN}/{PATHS[lang][k]}</loc>{alt(k)}\n  </url>" for k in indexed for lang in ("sv", "en"))
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                                     f'xmlns:xhtml="http://www.w3.org/1999/xhtml">{urls}\n</urlset>\n')
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: https://{DOMAIN}/sitemap.xml\n")
    files = sorted(p for p in OUT.rglob("*") if p.is_file())
    lines = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.stat().st_size:>7}  {p.relative_to(OUT)}" for p in files]
    MANIFEST.write_text("# Files in docs/ that GitHub Pages would publish (sha256, bytes, path). Written by build.py --release.\n"
                        + "\n".join(lines) + "\n")
    print(f"Release: {len(pages)} pages, {len(files)} files in docs/, listed in {MANIFEST.name}")
else:
    print(f"Draft: {len(pages)} pages in preview/ (local only), {len(undecided)} undecided parts")
