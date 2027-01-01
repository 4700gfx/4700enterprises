import re
"""Build the 4700 Enterprises site.

  python3 src/build.py            (palette defaults to chrome)
  python3 src/build.py holo       (or cinematic)

Writes:
  dist/      the real multi-page static site (upload this folder to any static host)
  preview/   one self-contained page with every page inside, for review in Claude

Content: content.py. Styles: site.css + palettes.css. Behavior: site.js.
Tokens: ../4700-enterprises-logo/approved/tokens.css (design system v3).
"""
import html, json, os, pathlib, re, shutil, sys, zipfile

SRC = pathlib.Path(__file__).resolve().parent
ROOT = SRC.parent
sys.path.insert(0, str(SRC))
import content as C  # noqa: E402

FORM_ENDPOINT = "https://formspree.io/f/mkgjnbnr"  # Formspree form for the signup, contact and project forms (given by Shekelton Dec 27)
CHECKOUT_LIVE = os.environ.get("CHECKOUT_LIVE") == "1"  # set in Vercel once Stripe and Printful keys are in (see CHECKOUT.md)
TIER_KEYS = ["basic", "premium", "unlimited"]  # same order as the licenses; api/_lib/catalog.js uses these

PALETTE = next((a for a in sys.argv[1:] if not a.startswith("--")), "chrome")
LOGO_DIR = ROOT.parent / "4700-enterprises-logo" / "approved"
TOKENS = ((SRC / "tokens.css") if (SRC / "tokens.css").exists() else (LOGO_DIR / "tokens.css")).read_text()
CSS = (SRC / "palettes.css").read_text() + "\n" + (SRC / "site.css").read_text() + "\n" + (SRC / "refine.css").read_text()
JS = (SRC / "site.js").read_text() + "\n" + (SRC / "refine.js").read_text()
FONTS = "https://fonts.googleapis.com/css2?family=Saira:ital,wdth,wght@1,125,900&family=Montserrat:wght@300;400;500;600;700&family=Geist+Mono:wght@400;500&display=swap"
e = html.escape
NUM = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten"}
_ART = {a["slug"] for a in C.ARTISTS}
# albums and singles by the recording artists, 2024 to 2026 (the home and about page stat)
ARTIST_RELEASES = sum(1 for r in C.RELEASES if r["a"] and r["a"][0] in _ART and r["k"] in ("Album", "Single") and 2024 <= r["y"] <= 2026)

PAGES = [
    ("home", "4700 Enterprises: independent music from South Florida since 2017",
     "4700 Enterprises is an independent label and media company from South Florida, home to Baloww, Biig Geech and Nayla Sky, a beat store, creative services and AI tools for artists."),
    ("roster", "The roster | 4700 Enterprises", "Three artists, six producers, one sound. Meet Baloww, Biig Geech, Nayla Sky and the producers behind 4700 Enterprises."),
    ("releases", "Releases | 4700 Enterprises", "Ten years of records from the 4700 family, from Flacodopolis Vol. 1 to Earth Tones."),
    ("beats", "Beat store | 4700 Enterprises", "Beats and sample packs from the 4700 producers. Leases from $29.99, exclusives from $499."),
    ("policies", "Policies | 4700 Enterprises", "Delivery, refunds, merch returns, privacy and payment terms for the 4700 Enterprises store."),
    ("merch", "Merch | 4700 Enterprises", "Hoodies, tees and long sleeves from the 4700 Enterprises store."),
    ("services", "Services | 4700 Enterprises", "Studio engineering, marketing, creative brokering, project management and artist management for independent artists."),
    ("about", "Ten years of 4700 | 4700 Enterprises", "The 10-year story of 4700 Enterprises, from two producers in Miami in 2017 to a media company in 2027."),
    ("contact", "Contact | 4700 Enterprises", "Get in touch with 4700 Enterprises for projects, beat store help and press."),
    ("press", "Press kit | 4700 Enterprises", "Press kit for 4700 Enterprises: descriptions, fact sheet, founder bios and logo files."),
]


PHOTO_CACHE = {}


class Mode:
    def __init__(self, preview):
        self.preview = preview

    def link(self, page, anchor=""):
        if self.preview:
            return "#" + page + ("--" + anchor if anchor else "")
        if page == "roster" and anchor in C.PEOPLE:
            return "/" + anchor  # every artist and producer has a page of their own
        base = "/" if page == "home" else "/" + page
        return base + ("#" + anchor if anchor else "")

    def photo_src(self, name):
        if self.preview:
            import base64
            if name not in PHOTO_CACHE:
                raw = (SRC / "photos" / C.PHOTO_FILES.get(name, name + ".jpg")).read_bytes()
                if name.startswith("cover-"):
                    # the one-file preview carries small covers; dist keeps the full ones
                    import io
                    from PIL import Image
                    buf = io.BytesIO()
                    Image.open(io.BytesIO(raw)).convert("RGB").resize((220, 220), Image.LANCZOS).save(buf, "JPEG", quality=72)
                    raw = buf.getvalue()
                PHOTO_CACHE[name] = "data:image/jpeg;base64," + base64.b64encode(raw).decode()
            return PHOTO_CACHE[name]
        return "assets/photos/" + C.PHOTO_FILES.get(name, name + ".jpg")

    def audio_attr(self, code):
        a = BEAT_AUDIO.get(code)
        return f' data-audio="assets/beats/{code}{a.suffix.lower()}"' if a and not self.preview else ""

    def logo(self, cls="logo", kind="mark"):
        return f'<span class="{cls} lg-{kind}" role="img" aria-label="4700 Enterprises"></span>'


# Beat catalog: beats/beats.csv (one row per beat) plus beats/previews/<code>.mp3.
# Until a live row exists, the store shows the sample rows from content.py.
BEAT_DIR = ROOT / "beats"
BEAT_AUDIO = {}


def load_beats():
    import csv
    f = BEAT_DIR / "beats.csv"
    rows = []
    if f.exists():
        for r in csv.DictReader(f.open(newline="", encoding="utf-8")):
            if (r.get("status") or "").strip().lower() != "live":
                continue
            code = r["code"].strip()
            try:
                bpm = int(float(r["bpm"]))
            except (TypeError, ValueError):
                bpm = 0
            rows.append(((code, r["title"].strip(), r["producer"].strip(), bpm, r["key"].strip(), r["genre"].strip(), (r.get("length") or "").strip()),
                         (r.get("featured") or "").strip().lower() in ("yes", "y", "true", "1")))
            for ext in (".mp3", ".m4a", ".wav"):
                a = BEAT_DIR / "previews" / (code + ext)
                if a.exists():
                    BEAT_AUDIO[code] = a
                    break
    # beats added in the CMS (content/beats/, read by src/cms_content.py)
    have = {b[0] for b, ft in rows}
    for b, ft, audio in getattr(C, "CMS_BEATS", []):
        if b[0] in have:
            continue
        rows.append((b, ft))
        if audio:
            BEAT_AUDIO[b[0]] = audio
    if not rows:
        return list(C.SAMPLE_BEATS), C.SAMPLE_BEATS[1], True
    feat = next((b for b, ft in rows if ft), rows[0][0])
    return [b for b, ft in rows], feat, False


BEATS, FEATURED_BEAT, BEATS_ARE_SAMPLES = load_beats()


def btn(label, href, alt=False, sm=False):
    cls = "btn" + (" alt" if alt else "") + (" sm" if sm else "")
    return f'<a class="{cls}" href="{e(href)}"><span class="roll" data-t="{e(label)}">{e(label)}</span></a>'


def ext(label, url, alt=False, sm=False):
    cls = "btn" + (" alt" if alt else "") + (" sm" if sm else "")
    if url:
        return f'<a class="{cls}" href="{e(url)}" target="_blank" rel="noopener"><span class="roll" data-t="{e(label)}">{e(label)}</span></a>'
    return ""  # no link yet: leave the button out rather than show one that does nothing


def ph(tag, title="", cls=""):
    t = f'<span class="ph-title">{e(title)}</span>' if title else ""
    return f'<div class="ph {cls}" role="img" aria-label="{e(tag)}">{t}<span class="mini"></span><span class="ph-tag">{e(tag)}</span></div>'


def sec(num, label, title, lead="", tag="h2"):
    ld = f'<p class="lead">{e(lead)}</p>' if lead else ""
    return f'<div class="sec rv"><span class="num" aria-hidden="true">{num}</span><p class="label"><i></i>{num} · {e(label)}</p><{tag} class="h1">{e(title)}</{tag}>{ld}</div>'


def wave(n=36, seed=7):
    hs, x = [], seed
    for i in range(n):
        x = (x * 9301 + 49297) % 233280
        hs.append(25 + x % 75)
    return '<span class="wave" aria-hidden="true">' + "".join(f'<i style="--h:{h};--i:{i}"></i>' for i, h in enumerate(hs)) + "</span>"


CD_N = [0]


def cd_svg():
    """The CD from the logo, drawn as a tilted disc. Colors follow the palette (--d1..--d5)."""
    CD_N[0] += 1
    return _CD.replace("@", str(CD_N[0]))


_CD = '''<div class="cd" aria-hidden="true"><svg viewBox="-300 -300 600 600">
<defs>
  <linearGradient id="rim@" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--d1)"/><stop offset=".3" style="stop-color:var(--d2)"/><stop offset=".55" style="stop-color:var(--d3)"/><stop offset=".8" style="stop-color:var(--d4)"/><stop offset="1" style="stop-color:var(--d5)"/></linearGradient>
  <radialGradient id="body@" r=".5"><stop offset="0" stop-color="#111113"/><stop offset=".7" stop-color="#050506"/><stop offset="1" stop-color="#1c1c1f"/></radialGradient>
  <linearGradient id="wedge@" x1="0" y1="0" x2="1" y2="0"><stop offset="0" style="stop-color:var(--d2)" stop-opacity="0"/><stop offset=".5" style="stop-color:var(--d3)" stop-opacity=".9"/><stop offset="1" style="stop-color:var(--d4)" stop-opacity="0"/></linearGradient>
</defs>
<g transform="rotate(-40) scale(1 .36)">
  <circle r="270" fill="url(#body@)" stroke="url(#rim@)" stroke-width="7"/>
  <circle r="258" fill="none" stroke="url(#rim@)" stroke-width="1.5" opacity=".7"/>
  <g class="spin">
    <path d="M0 0 L250 -80 A263 263 0 0 1 262 40 Z" fill="url(#wedge@)" opacity=".85"/>
    <path d="M0 0 L-250 80 A263 263 0 0 1 -262 -40 Z" fill="url(#wedge@)" opacity=".85"/>
    <path d="M0 0 L60 250 A263 263 0 0 1 -40 258 Z" fill="url(#wedge@)" opacity=".35"/>
  </g>
  <circle r="200" fill="none" stroke="#fff" stroke-opacity=".06" stroke-width="40"/>
  <circle r="92" fill="#0a0a0b" stroke="url(#rim@)" stroke-width="3"/>
  <circle r="74" fill="none" stroke="url(#rim@)" stroke-width="2" opacity=".8"/>
  <circle r="54" fill="#000" stroke="#c2c2c6" stroke-width="2"/>
  <circle r="34" fill="#000" stroke="url(#rim@)" stroke-width="4"/>
</g>
<g transform="translate(150 -150)"><path class="twinkle" d="M0 -70 L9 -9 L70 0 L9 9 L0 70 L-9 9 L-70 0 L-9 -9 Z" fill="#fff"/></g>
<g transform="translate(-175 150)" opacity=".7"><path class="twinkle" style="animation-delay:-1.4s" d="M0 -26 L4 -4 L26 0 L4 4 L0 26 L-4 4 L-26 0 L-4 -4 Z" fill="#fff"/></g>
</svg></div>'''


def photo(m, name, alt, cls="", tag="", tagr="", cap=None):
    t = (f'<span class="tag">{e(tag)}</span>' if tag else "") + (f'<span class="tag r">{e(tagr)}</span>' if tagr else "")
    c = f'<figcaption class="cap"><b>{e(cap[0])}</b><span>{e(cap[1])}</span></figcaption>' if cap else ""
    bw = name in C.BW_PHOTOS
    return f'<figure class="photo {cls}{" bw" if bw else ""}" style="margin:0"><img src="{m.photo_src(name)}" alt="{e(alt)}" loading="lazy" decoding="async">{'<span class="tint" aria-hidden="true"></span>' if bw else ""}{t}{c}</figure>'


def cover(m, r):
    n = C.COVERS.get(r["t"])
    return photo(m, n, r["t"] + " cover") if n else ph("Cover to add", r["t"])


def rel_card(m, r, extra_cls=""):
    text = " ".join([r["t"], r["c"], str(r["y"]), r["k"]]).lower()
    kind = "album" if r["k"].startswith("Album") else "ep" if r["k"].startswith("EP") else "single" if r["k"] == "Single" else "other"
    sp = C.SPOTIFY_ALBUM.get(r["t"])
    am = C.APPLE_ALBUM.get(r["t"]) or C.APPLE_ARTIST.get(r["a"][0])  # the album when known, else the artist page
    # only real destinations: a missing link is left out instead of showing a dead control
    lk = lambda n, u: f'<a href="{e(u)}" target="_blank" rel="noopener" aria-label="{e(r["t"])} on {n} (opens in a new tab)">{n}</a>' if u else ""
    links = '<span class="links">' + lk("Spotify", sp) + lk("Apple Music", am) + "</span>"
    return f'''<article class="rel {extra_cls}" tabindex="0" data-item data-tags="{" ".join(r["a"])}" data-kind="{kind}" data-year="{r["y"]}" data-text="{e(text)}"><div class="cover">{cover(m, r)}</div><h3>{e(r["t"])}</h3><p class="meta">{e(r["c"])} · {r["y"]} · {e(r["k"])}</p>{links}</article>'''


def count_for(slug):
    return sum(1 for r in C.RELEASES if slug in r["a"])


def person_photo(m, slug, name, cls=""):
    if slug in C.ARTIST_PHOTOS:
        return photo(m, C.ARTIST_PHOTOS[slug][0], name, cls)
    if slug in C.PRODUCER_PHOTOS:
        return photo(m, C.PRODUCER_PHOTOS[slug], name, cls)
    return ph("Photo to add: " + name, cls=cls)


def signup(m, line, sid):
    return f'''
<section class="band grain su" aria-labelledby="su-{sid}">
  <div class="wrap signup">
    <div class="rv"><p class="label"><i></i>Newsletter</p><h2 class="display shine" id="su-{sid}" style="font-size:var(--fs-display-l);margin-top:12px">Hear it first</h2><p class="lead" style="margin-top:14px">{e(line)}</p>
      <ul class="su-perks"><li>New releases the day they drop</li><li>Beat drops and lease deals</li><li>Merch restocks and label news</li></ul></div>
    <div class="rv su-side" style="--d:2">
      <div class="su-covers" aria-hidden="true">{"".join(f'<img src="{m.photo_src(C.COVERS[r["t"]])}" alt="" loading="lazy" decoding="async" style="--k:{k}">' for k, r in enumerate([r for r in C.RELEASES if r["t"] in C.COVERS][:5]))}</div>
      <form data-form="signup" novalidate>
        <label class="vh" for="su-email-{sid}">Email address</label>
        <input type="email" id="su-email-{sid}" name="email" placeholder="Email address" autocomplete="email" required>
        <button class="btn" type="submit"><span class="roll" data-t="Sign up">Sign up</span></button>
      </form>
      <p class="done" role="status">You’re on the list. Welcome to the 4700 family.<small></small></p>
    </div>
  </div>
</section>'''


def htl():
    return '<div class="htl rv" tabindex="0" role="region" aria-label="Timeline, 2017 to 2027">' + "".join(f'<div><b>{e(y)}</b><span class="lbl">{e(t)}</span><p>{e(d)}</p></div>' for y, t, d in C.TIMELINE) + "</div>"


def cta_band(m):
    """Work with us: copy, the five services as tags, the Start a project bar and a photo pair with the disc behind."""
    tags = "".join(f'<li><span>0{k + 1}</span>{e(n)}</li>' for k, (n, d) in enumerate(C.SERVICES))
    p1, p2 = "baloww-outside", "geech-garden"
    def fig(n, cap, cls):
        bw = n in C.BW_PHOTOS
        return (f'<figure class="cta2-ph {cls}{" bw" if bw else ""}"><img src="{m.photo_src(n)}" alt="" loading="lazy" decoding="async">'
                f'{'<span class="tint" aria-hidden="true"></span>' if bw else ""}<figcaption>{e(cap)}</figcaption></figure>')
    return f'''<section class="band grain cta2" aria-labelledby="cta2-h"><div class="wrap cta2-in">
  <div class="cta2-copy rv">
    <p class="label"><i></i>Work with us</p>
    <h2 class="display chrome" id="cta2-h">Got a record? Let’s build the rollout.</h2>
    <p class="lead">Our producers and engineers work with artists outside the roster too. Bring the song, and we’ll handle the studio, the plan and the push.</p>
    <ul class="cta2-tags">{tags}</ul>
    {go_bar("Start a project", m.link("services", "start"))}
    <p class="cta2-note">Every project gets its own quote. We reply within 1 to 3 business days.</p>
  </div>
  <div class="cta2-art rv" style="--d:2" aria-hidden="true">
    <div class="cta2-disc">{cd_svg()}</div>
    {fig(p1, "Baloww", "a")}{fig(p2, "Biig Geech", "b")}
  </div>
</div></section>'''


def press_band(m):
    """Press kit teaser: what's inside as four tiles, three numbers, and the way in."""
    tiles = [("01", "Bios", "Label, artists and producers"), ("02", "Fact sheet", "Dates, roster and releases"), ("03", "Logo files", "Chrome, white and black"), ("04", "Press photos", "Artists and the team")]
    t = "".join(f'<a class="pk-tile rv" style="--d:{k}" href="{m.link("press")}"><span class="pk-n">{n}</span><b>{e(a)}</b><span>{e(b)}</span><span class="pk-go" aria-hidden="true">↗</span></a>' for k, (n, a, b) in enumerate(tiles))
    nums = [("10", "Years independent"), (str(len(C.COVERS)), "Releases in the catalog"), (str(len(C.ARTISTS) + len(C.PRODUCERS)), "Artists and producers")]
    st = "".join(f'<div><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in nums)
    return f'''<section class="band pk" aria-labelledby="s8"><div class="wrap">
  <div class="pk-head rv"><div><p class="label"><i></i>08 · Press kit</p><h2 class="h1" id="s8">Telling the 4700 story?</h2></div>
  <p class="lead">Bios, the fact sheet, logos and press photos, ready to download. For interviews, email <span class="mail">{e(C.EMAIL)}</span>.</p></div>
  <div class="pk-grid">{t}</div>
  <div class="pk-foot rv"><div class="pk-nums">{st}</div>{btn("Open the press kit", m.link("press"))}</div>
</div></section>'''



ARROW = '<svg viewBox="0 0 24 24"><path d="M5 12h13M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def go_bar(label, href, cls=""):
    """The wide slanted chrome bar with the black arrow end."""
    return (f'<a class="cta-go {cls}" href="{e(href)}"><span class="cta-go-t"><span class="roll" data-t="{e(label)}">{e(label)}</span></span>'
            f'<span class="cta-go-a" aria-hidden="true">{ARROW}</span></a>')


NEXT_ORDER = ["roster", "releases", "beats", "merch", "services", "about", "press", "contact"]
NEXT_INFO = {
    "roster": ("The roster", "Meet the artists and producers", lambda: C.ARTIST_PHOTOS["baloww"][0]),
    "releases": ("Releases", "Ten years of records", lambda: C.COVERS.get("Earth Tones")),
    "beats": ("Beat store", "Leases from $29.99", lambda: C.PRODUCER_PHOTOS["blackmon-don"]),
    "merch": ("Merch", "Printed when you order", lambda: "merch-crew-black"),
    "services": ("Services", "Work with the 4700 team", lambda: C.GROUP_PHOTO),
    "about": ("Our story", "2017 to 2027", lambda: C.GROUP_PHOTO),
    "press": ("Press kit", "Bios, facts and logos", lambda: C.ARTIST_PHOTOS["biig-geech"][0]),
    "contact": ("Contact", "Projects, beats and press", lambda: C.ARTIST_PHOTOS["biig-geech"][1]),
}


def next_band(m, pid):
    """A large link to the next page, so every page ends somewhere to go."""
    if pid not in NEXT_ORDER:
        nxt = "roster"
    else:
        nxt = NEXT_ORDER[(NEXT_ORDER.index(pid) + 1) % len(NEXT_ORDER)]
    t, sub, pic = NEXT_INFO[nxt]
    n = pic()
    bw = n in C.BW_PHOTOS
    img = (f'<span class="nx-ph{" bw" if bw else ""}"><img src="{m.photo_src(n)}" alt="" loading="lazy" decoding="async">'
           f'{"<span class=tint aria-hidden=true></span>" if bw else ""}</span>') if n else ""
    return f'''<section class="nx" aria-label="Next page"><a class="wrap nx-in" href="{m.link(nxt)}">
  <span class="nx-l"><span class="label"><i></i>Up next</span><span class="nx-t chrome">{e(t)}</span><span class="nx-s">{e(sub)}</span></span>
  {img}<span class="nx-a" aria-hidden="true">{ARROW}</span>
</a></section>'''


def how_buy():
    st = [("Pick a beat", "Press play on any row and find the one that fits your song."),
          ("Pick a license", "Basic, Premium, Unlimited or Exclusive. Each one lists what it covers."),
          ("Get your files", "Your download links come by email right after checkout.")]
    return '<ol class="hb">' + "".join(f'<li class="rv" style="--d:{k}"><span class="hb-n">0{k + 1}</span><b>{e(a)}</b><p>{e(b)}</p></li>' for k, (a, b) in enumerate(st)) + "</ol>"


def lic_table():
    names = [n for n, p, d, x in C.LICENSES]
    prices = [p for n, p, d, x in C.LICENSES]
    rows = [("File", ["MP3", "WAV", "WAV and track outs", "WAV and track outs"]),
            ("Streams", ["Up to 25,000", "Up to 100,000", "Unlimited", "Unlimited"]),
            ("Music videos", ["1", "1", "Unlimited", "Unlimited"]),
            ("Paid live shows", ["No", "Yes", "Yes", "Yes"]),
            ("Beat stays on the store", ["Yes", "Yes", "Yes", "No, it’s yours alone"])]
    head = "".join(f'<th scope="col"{" class=pick" if i == 1 else ""}><span>{e(n)}</span><b>{e(p)}</b></th>' for i, (n, p) in enumerate(zip(names, prices)))
    body = "".join("<tr><th scope=\"row\">" + e(r) + "</th>" + "".join(f'<td{" class=pick" if i == 1 else ""}{" data-no" if v == "No" else ""}>{e(v)}</td>' for i, v in enumerate(vals)) + "</tr>" for r, vals in rows)
    return f'<div class="cmp-wrap rv" tabindex="0" role="region" aria-label="License comparison"><table class="cmp"><caption class="vh">What each license covers</caption><thead><tr><td></td>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def bundle_band(m):
    return f'''<section class="band bundle" aria-labelledby="bd-h"><div class="wrap bd-in">
  <div class="bd-cards rv" aria-hidden="true"><span>Lease</span><span>Lease</span><span class="free">Free</span></div>
  <div class="bd-copy rv" style="--d:1"><p class="label"><i></i>Bundle deal</p><h2 class="display chrome" id="bd-h">Buy two leases, get a third free.</h2>
  <p class="lead">Mix any lease types. The free one is the lowest priced of the three, and it comes off at checkout. Exclusives aren’t part of the deal.</p>
  {go_bar("Browse the beats", m.link("beats", "bt-h"))}</div>
</div></section>'''


def producer_strip(m):
    people = [(s, n) for s, n, r, b in C.PRODUCERS]
    cards = "".join(f'<a class="pst rv" style="--d:{i % 6}" href="{m.link("roster", s)}">{person_photo(m, s, n)}<b>{e(n)}</b><span>{count_for(s)} release{"s" if count_for(s) != 1 else ""}</span></a>' for i, (s, n) in enumerate(people))
    return f'<div class="pstrip">{cards}</div>'


def custom_band(m):
    return f'''<section class="band grain custom" aria-labelledby="cu-h"><div class="wrap cu-in">
  <div class="rv"><p class="label"><i></i>Exclusives</p><h2 class="display chrome" id="cu-h">Want a beat nobody else can use?</h2>
  <p class="lead">Buy any beat outright and it comes off the store for good, with track outs included. Exclusives start at $499. Tell us which beat, and we’ll reply with a price.</p></div>
  <div class="rv cu-go" style="--d:2">{go_bar("Make an offer", m.link("contact", "form"))}<p class="cta2-note">We reply within 1 to 3 business days.</p></div>
</div></section>'''


def merch_steps():
    st = [("Order", "Pick your piece, color and size, then check out."),
          ("Printed for you", "Each piece is printed when you order it, so nothing sits on a shelf."),
          ("Shipped to your door", "Shipping is worked out at checkout, based on where it’s going.")]
    return '<ol class="hb mz">' + "".join(f'<li class="rv" style="--d:{k}"><span class="hb-n">0{k + 1}</span><b>{e(a)}</b><p>{e(b)}</p></li>' for k, (a, b) in enumerate(st)) + "</ol>"


def merch_colors():
    seen = []
    for p in C.MERCH:
        for c in p[4]:
            if c not in seen:
                seen.append(c)
    sw = "".join(f'<li class="rv" style="--d:{k % 8}"><i style="background:{COLOR_HEX[c]}"></i><b>{e(c)}</b><span>{", ".join(e(p[2]) for p in C.MERCH if c in p[4])}</span></li>' for k, c in enumerate(seen))
    return len(seen), f'<ul class="mz-colors">{sw}</ul>'


def contact_quick(m):
    q = [("Want to work with us?", "Studio, marketing, management and more. Start with the project form.", "Start a project", m.link("services", "start")),
         ("Help with a beat order?", "Email us with your order number. Most answers are in the beat store FAQ.", "Read the FAQ", m.link("beats", "fq-h")),
         ("Writing about 4700?", "Bios, the fact sheet, logos and press photos are ready to download.", "Open the press kit", m.link("press"))]
    return '<div class="qa">' + "".join(f'<a class="qa-c rv" style="--d:{k}" href="{h}"><span class="hb-n">0{k + 1}</span><b>{e(t)}</b><p>{e(d)}</p><span class="qa-go">{e(l)} <span aria-hidden="true">→</span></span></a>' for k, (t, d, l, h) in enumerate(q)) + "</div>"


# ---------- pages ----------

def hx_panels(m, panels, cls=""):
    """Full-screen expanding image panels. Each panel: (photo, title, small line, href)."""
    out = ""
    for i, (ph_name, t, s, href) in enumerate(panels):
        on = " on" if i == 0 else ""
        tag = "a" if href else "div"
        hr = f' href="{e(href)}"' if href else ""
        bw = " bw" if ph_name in C.BW_PHOTOS else ""
        out += (f'<{tag} class="hx-p{on}{bw}" data-panel{hr} style="--i:{i}" aria-label="{e(t)}, {e(s)}">'
                f'<img src="{m.photo_src(ph_name)}" alt="" loading="{"eager" if i < 2 else "lazy"}"{' fetchpriority="high"' if i == 0 else ""} decoding="async">'
                f'{'<span class="tint" aria-hidden="true"></span>' if bw else ""}'
                f'<span class="hx-cap"><small>{i + 1:02d} · {e(s)}</small><b>{e(t)}</b></span></{tag}>')
    return f'<div class="hx-panels {cls}" data-panels>{out}</div>'


def cover_wall(m):
    """Three rows of release covers that drift in opposite directions behind the Releases title."""
    names = [C.COVERS[r["t"]] for r in C.RELEASES if r["t"] in C.COVERS]
    rows = [names[0::3], names[1::3], names[2::3]]
    out = ""
    for k, row in enumerate(rows):
        imgs = "".join(f'<img src="{m.photo_src(n)}" alt="" loading="lazy" decoding="async">' for n in row[:14])
        out += f'<div class="cw-row" style="--k:{k}"><div class="cw-track">{imgs}{imgs}</div></div>'
    return f'<div class="cw" aria-hidden="true">{out}</div>'


def hx_lines(text):
    """Split a headline on | into lines that reveal one after another."""
    return "".join(f'<span class="ln" style="--l:{i}"><span>{e(t)}</span></span>' for i, t in enumerate(text.split("|")))


def hx_foot(m, extra=""):
    return f'''<div class="hx-foot"><div class="wrap">{soc_icons("soc hx-soc")}<div class="hx-dots" data-hx-dots></div>{extra}<p class="scrollcue" aria-hidden="true">Scroll</p></div></div>'''


def page_hero(m, title_lines, hook, lead, panels=None, wall=False, short=False):
    media = cover_wall(m) if wall else (hx_panels(m, panels) if panels else f'<div class="hx-ghost">{cd_svg()}</div>')
    hk = f'<p class="hx-hook" data-scramble>{e(hook)}</p>' if hook else ""
    return f'''
<section class="hx hx-page{" hx-short" if short or not (panels or wall) else ""}{" hx-wall" if wall else ""}" data-hx>
  {media}
  <div class="hx-shade" aria-hidden="true"></div>
  <div class="wrap hx-in">
    <h1 class="hx-t" data-lines>{hx_lines(title_lines)}</h1>
    {hk}
    <p class="lead hx-lead" data-words>{e(lead)}</p>
    <nav class="jump" aria-label="On this page" data-jump></nav>
  </div>
  {hx_foot(m) if (panels or wall) else ""}
</section>'''


def home_hero(m):
    P = C.ARTIST_PHOTOS
    panels = [
        (P["biig-geech"][0], "Biig Geech", "Recording artist", m.link("roster", "biig-geech")),
        (P["baloww"][0], "Baloww", "Recording artist", m.link("roster", "baloww")),
        (C.GROUP_PHOTO, "The 4700 family", "Since 2017", m.link("about")),
        (C.PRODUCER_PHOTOS["blackmon-don"], "Blackmon Don", "Producer · cofounder", m.link("roster", "blackmon-don")),
        (C.PRODUCER_PHOTOS["suppa"], "Suppa", "Producer · cofounder", m.link("roster", "suppa")),
    ]
    h = C.HERO
    np = (f'<a class="np8" href="{e(C.SPOTIFY_ALBUM["Earth Tones"])}" target="_blank" rel="noopener">'
          f'<img src="{m.photo_src(C.COVERS["Earth Tones"])}" alt=""><span><small>Out now</small><b>Earth Tones</b>Biig Geech</span>'
          f'<svg class="np8-d" aria-hidden="true"><use href="#i-disc"/></svg></a>')
    return f'''
<section class="hx hx-home" data-hx aria-label="4700 Enterprises">
  {hx_panels(m, panels)}
  <div class="hx-shade" aria-hidden="true"></div>
  <div class="wrap hx-in">
    <h1 class="hx-t" data-lines>{hx_lines(h["title"])}</h1>
    <div class="hx-sub">
      <p class="rotator" aria-live="off">{e(h["rot_lead"])} <span class="rot" data-rot="{e("|".join(C.ROTATE))}"><b>{e(C.ROTATE[0])}</b></span></p>
      <p class="lead hx-lead" data-words>{e(h["lead"])}</p>
      <div class="btns hx-btns">{btn("Hear the music", m.link("releases"))}{btn("Shop beats", m.link("beats"), alt=True)}</div>
    </div>
  </div>
  {hx_foot(m, np)}
</section>'''


def page_home(m):
    titles = [r["t"] for r in C.RELEASES if r["k"] in ("Album", "Single") and r["y"] >= 2025][:14]
    marq = "".join(f"<span>{e(t)}</span>" for t in titles * 2)
    latest = "".join(rel_card(m, r) for r in C.RELEASES[:12])
    duo = "".join(f'''<a href="{m.link("roster", a["slug"])}" class="rv" style="--d:{i}">{photo(m, C.ARTIST_PHOTOS[a["slug"]][0], a["name"], tag=f"A-0{i + 1}", tagr=f"With 4700 since {a['since']}" if a.get("since") else "", cap=(a["name"], "Recording artist"))}<span class="arrow" aria-hidden="true"></span></a>''' for i, a in enumerate(C.ARTISTS))
    rows = "".join(f'''<a class="row rv" style="--d:{i}" href="{m.link("roster", s)}">{person_photo(m, s, n)}<div><b>{e(n)}</b><span class="r2">{e(r.split(" · ")[0])}</span></div><span class="r3">{count_for(s)} releases<br>{e(r.split(" · ")[1])}</span><span class="arrow" aria-hidden="true"></span></a>''' for i, (s, n, r, b) in enumerate(C.PRODUCERS))
    acc = "".join(f'''<details class="rv"><summary><span><small>0{i + 1}</small>{e(n)}</span></summary><div class="inner"><div><p>{e(d)}</p><div class="tags">{"".join(f"<span>{e(t)}</span>" for t in C.SERVICE_TAGS[n])}</div></div>{btn("Start a project", m.link("services", "start"), alt=True, sm=True)}</div></details>''' for i, (n, d) in enumerate(C.SERVICES))
    wwd_ph = ["group", "f-suppa", "baloww-outside", "geech-garden"]
    cards = "".join(f'''<article class="stk" style="--i:{i}" data-stk><div class="stk-in"><div class="stk-body"><span class="stk-ix">0{i + 1} / 04</span><h3 class="stk-k">{e(t)}</h3><p>{e(d)}</p>{btn(b, m.link(*l), alt=(i % 2 == 1))}</div><figure class="stk-fig{" bw" if wwd_ph[i] in C.BW_PHOTOS else ""}"><img src="{m.photo_src(wwd_ph[i])}" alt="" loading="lazy" decoding="async">{'<span class="tint" aria-hidden="true"></span>' if wwd_ph[i] in C.BW_PHOTOS else ""}</figure><span class="stk-n" aria-hidden="true">0{i + 1}</span></div></article>''' for i, (t, d, b, l) in enumerate(C.WHAT_WE_DO))
    plist = "".join(f'<div><span>{e(n)}<small>{e(d.split(".")[0])}</small></span><b>{e(p)}</b></div>' for n, p, d, x in C.LICENSES)
    code, t, pr, bpm, k, g, ln = FEATURED_BEAT
    a1, a2 = C.ARTIST_PHOTOS["biig-geech"][0], C.ARTIST_PHOTOS["baloww"][0]
    return f'''
{home_hero(m)}
<div class="marquee" aria-label="Recent releases"><div class="track">{marq}</div></div>
<section class="band" aria-label="4700 in numbers"><div class="wrap">
  <div class="stats-strip rv">
    <div><b data-count="10">10</b><span>Years independent</span></div>
    <div><b data-count="{len(C.ARTISTS)}">{len(C.ARTISTS)}</b><span>Recording artists</span></div>
    <div><b data-count="{len(C.PRODUCERS)}">{len(C.PRODUCERS)}</b><span>Producers</span></div>
    <div><b data-count="{ARTIST_RELEASES}">{ARTIST_RELEASES}</b><span>Albums and singles from the artists, 2024 to 2026</span></div>
  </div>
</div></section>
<section class="band lanes-band" aria-labelledby="ln-h" data-rail-label="Start here">
  <div class="wrap">
    {sec("00", "Start here", "Pick your lane").replace('class="h1"', 'class="h1" id="ln-h"')}
    <div class="lanes rv">
      <div class="lane-tabs" role="tablist" aria-label="Who are you?">{"".join(f'<button type="button" role="tab" id="ln-{k}" aria-controls="lp-{k}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}" data-lane="{k}"><small>0{i + 1}</small>{e(t)}</button>' for i, (k, t, h, d, cta) in enumerate(C.LANES))}</div>
      <div class="lane-panels">{"".join(f'<div class="lane-p" role="tabpanel" id="lp-{k}" aria-labelledby="ln-{k}"{"" if i == 0 else " hidden"}><h3 class="display chrome">{e(h)}</h3><p class="lead">{e(d)}</p><div class="btns">{"".join(btn(lbl, m.link(*l), alt=j > 0) for j, (lbl, l) in enumerate(cta))}</div></div>' for i, (k, t, h, d, cta) in enumerate(C.LANES))}</div>
    </div>
  </div>
</section>
<section class="band" aria-labelledby="s1" style="padding-top:0" data-rail-label="Ten years">
  <div class="wrap statement">
    <div class="media rv">{photo(m, C.GROUP_PHOTO, "The 4700 family together", tag="The 4700 family")}<div class="circle"><img src="{m.photo_src(a2)}" alt=""></div></div>
    <div class="rv" style="--d:2">
      <p class="label"><i></i>01 · Ten years</p>
      <h2 class="display chrome" id="s1" style="font-size:clamp(40px,7vw,96px);margin:12px 0 18px">2017 to 2027</h2>
      <p class="lead">Two producers from Miami with a simple idea: sign, develop and release independent talent the right way. Ten years later, with eight albums and forty one singles from our artists in the last three years alone, that idea is bigger than a label.</p>
      <div class="btns">{btn("Read our story", m.link("about"))}</div>
    </div>
  </div>
  <div class="wrap"><ol class="why">{"".join(f'<li class="why-i" style="--d:{i}"><span class="n">0{i + 1}</span><div><h3>{e(t)}</h3><p>{e(d)}</p></div></li>' for i, (t, d) in enumerate(C.WHY))}</ol></div>
</section>
<section class="band grain" aria-labelledby="s1b" data-rail-label="What we do">
  <div class="wrap">
    {sec("02", "What we do", C.HOME_COPY["wwd"][0], C.HOME_COPY["wwd"][1])}
    <div class="stk-wrap" data-stack>{cards}</div>
  </div>
</section>
<section class="band grain" aria-labelledby="s2" data-rail-label="Releases">
  <div class="wrap">
    {sec("03", "Releases", "New album: Earth Tones")}
    <div class="feature">
      <div class="rv">{photo(m, C.COVERS["Earth Tones"], "Earth Tones cover", tag="Album · 2026")}</div>
      <div class="rv" style="--d:2">
        <p class="label"><i></i>New album · Biig Geech · October 2026</p>
        <h3 class="display chrome" style="font-size:var(--fs-display-l);margin:12px 0 18px">Earth Tones</h3>
        <p class="lead">Biig Geech is back with a full album. Earth Tones is more than 10 years of craft, grounded, warm and built to ride with from the first track to the last. This is the one to play loud.</p>
        <p class="mute">Out now everywhere you stream.</p>
        <div class="btns">{ext("Stream Earth Tones", C.SPOTIFY_ALBUM["Earth Tones"])}{ext("Follow Biig Geech", "https://www.instagram.com/geechietaughtme_/", alt=True)}</div>
      </div>
    </div>
    <div class="car-wrap rv">
      <div class="car-ctl"><p class="label" id="latest"><i></i>Latest releases</p><div class="pn"><button type="button" data-prev aria-label="Previous releases">←</button><button type="button" data-next aria-label="Next releases">→</button></div></div>
      <div class="car" tabindex="0" aria-labelledby="latest">{latest}</div>
      <div class="car-ctl"><span class="dots" aria-hidden="true"></span>{btn("Browse all releases", m.link("releases"), alt=True, sm=True)}</div>
    </div>
  </div>
</section>
<section class="band" aria-labelledby="s3" data-rail-label="Roster">
  <div class="wrap">
    {sec("04", "Roster", f"{NUM[len(C.ARTISTS)]} artists. {NUM[len(C.PRODUCERS)]} producers.", C.HOME_COPY["roster"])}
    <div class="duo">{duo}</div>
    <p class="label" style="margin:var(--s-8) 0 14px"><i></i>The producers</p>
    <div class="rows">{rows}</div>
  </div>
</section>
<section class="band grain" aria-labelledby="s4" data-rail-label="Beats">
  <div class="wrap">
    {sec("05", "Beat store", C.HOME_COPY["beats_t"], "Beats and sample packs from the producers behind ten years of 4700 records. Pick a beat, pick a license, and start writing tonight.")}
    <div class="store-teaser">
      <div class="rv" data-filterable><div class="beats">{beat_rows(m, BEATS[:4])}</div>{"<p class=\"small mute\" style=\"margin-top:12px\">Sample beats. The real catalog and audio go in once they’re ready.</p>" if BEATS_ARE_SAMPLES else ""}</div>
      <div class="rv" style="--d:2"><div class="price-list">{plist}</div><p class="deal">Buy any two leases, get a third free.</p><div class="btns">{btn("Visit the beat store", m.link("beats"))}</div></div>
    </div>
  </div>
</section>
<section class="band" aria-labelledby="mz-h" data-rail-label="Merch">
  <div class="wrap">
    <div class="drop rv">
      <div class="drop-copy"><p class="label"><i></i>Merch · Store open</p><h2 class="display chrome" id="mz-h">Wear 4700</h2>
        <p class="lead">{e(C.HOME_COPY["merch_lead"])}</p>
        <div class="btns">{btn("Shop merch", m.link("merch"))}</div></div>
      <div class="drop-art">{merch_svg("hoodie", "Black")}<span class="tag">4700 Enterprises Hoodie</span></div>
    </div>
  </div>
</section>
<section class="band" aria-labelledby="s5" data-rail-label="Services">
  <div class="wrap">
    {sec("06", "Services", C.HOME_COPY["services_t"], "Studio engineering, marketing, creative brokering, project management and artist management for artists and brands. Every project gets its own quote.")}
    <div class="acc">{acc}</div>
  </div>
</section>
<section class="band grain" aria-labelledby="s6" data-rail-label="Timeline">
  <div class="wrap">
    {sec("07", "Timeline", C.HOME_COPY["timeline_t"])}
    {htl()}
    <div class="btns">{btn("Read our story", m.link("about"), alt=True)}</div>
  </div>
</section>
{cta_band(m)}
{press_band(m)}
{signup(m, "New music, beat drops and news from 4700, straight to your inbox. No spam.", "home")}'''.replace('<h2 class="h1">New album: Earth Tones', '<h2 class="h1" id="s2">New album: Earth Tones').replace(f'<h2 class="h1">{NUM[len(C.ARTISTS)]} artists', f'<h2 class="h1" id="s3">{NUM[len(C.ARTISTS)]} artists').replace(f'<h2 class="h1">{C.HOME_COPY["beats_t"]}', f'<h2 class="h1" id="s4">{C.HOME_COPY["beats_t"]}').replace(f'<h2 class="h1">{C.HOME_COPY["services_t"]}', f'<h2 class="h1" id="s5">{C.HOME_COPY["services_t"]}').replace(f'<h2 class="h1">{C.HOME_COPY["timeline_t"]}', f'<h2 class="h1" id="s6">{C.HOME_COPY["timeline_t"]}').replace(f'<h2 class="h1">{C.HOME_COPY["wwd"][0]}', f'<h2 class="h1" id="s1b">{C.HOME_COPY["wwd"][0]}')


HOOK_BY_LABEL = {"Policies": "policies", "Roster": "roster", "Releases": "releases", "Beat store": "beats", "Merch": "merch", "Services": "services", "About": "about", "Contact": "contact", "Press": "press"}


def phead(m, label, title, lead):
    hook = C.HOOKS.get(HOOK_BY_LABEL.get(label, ""), "")
    cfg = PAGE_HERO.get(label, {})
    panels = [(ph_, t_, s_, m.link(*l_) if l_ else "") for ph_, t_, s_, l_ in cfg.get("panels", [])]
    return page_hero(m, cfg.get("title", title), hook, lead, panels=panels or None, wall=cfg.get("wall", False))


_AP, _PP = C.ARTIST_PHOTOS, C.PRODUCER_PHOTOS
PAGE_HERO = {
    "Roster": {"title": "The|roster", "panels": [
        (_AP["baloww"][0], "Baloww", "Recording artist", ("roster", "baloww")),
        (_AP["biig-geech"][0], "Biig Geech", "Recording artist", ("roster", "biig-geech")),
        *([(_AP["nayla-sky"][0], "Nayla Sky", "Recording artist", ("roster", "nayla-sky"))] if "nayla-sky" in _AP else []),
        (_PP["blackmon-don"], "Blackmon Don", "Producer", ("roster", "blackmon-don")),
        (_PP["suppa"], "Suppa", "Producer", ("roster", "suppa")),
        (_PP["flaco-royale"], "Flaco Royale", "Producer", ("roster", "flaco-royale")),
        (_PP["timothy-branch"], "Timothy Branch", "Producer", ("roster", "timothy-branch")),
        (_PP["cj-ali"], "CJ Ali", "Producer", ("roster", "cj-ali"))]},
    "Releases": {"title": "Every|release", "wall": True},
    "Beat store": {"title": "The beat|store", "panels": [
        (_PP["blackmon-don"], "Blackmon Don", "Producer", ("roster", "blackmon-don")),
        (_PP["suppa"], "Suppa", "Producer", ("roster", "suppa")),
        (_PP["flaco-royale"], "Flaco Royale", "Producer", ("roster", "flaco-royale")),
        (_PP["timothy-branch"], "Timothy Branch", "Producer", ("roster", "timothy-branch")),
        (_PP["cj-ali"], "CJ Ali", "Producer", ("roster", "cj-ali"))]},
    "Merch": {"title": "Wear|the label", "panels": [
        ("merch-crew-black", "Crew shirt", "From $27.50", ("merch", "")),
        ("merch-longsleeve-black", "Long sleeve", "From $25", ("merch", "")),
        (C.GROUP_PHOTO, "The 4700 family", "Printed when you order", ("merch", ""))]},
    "Services": {"title": "Work with|4700", "panels": [
        (C.GROUP_PHOTO, "The team", "Ten years of records", ("about", "")),
        (_PP["blackmon-don"], "Blackmon Don", "Engineer · producer", ("roster", "blackmon-don")),
        (_PP["suppa"], "Suppa", "Manager · producer", ("roster", "suppa"))]},
    "About": {"title": "Ten years|of 4700", "panels": [
        (C.GROUP_PHOTO, "The 4700 family", "Since 2017", None),
        (_PP["blackmon-don"], "Blackmon Don", "Cofounder", ("roster", "blackmon-don")),
        (_PP["suppa"], "Suppa", "Cofounder", ("roster", "suppa")),
        (_AP["baloww"][1], "Baloww", "Signed 2023", ("roster", "baloww")),
        (_AP["biig-geech"][1], "Biig Geech", "Signed 2023", ("roster", "biig-geech"))]},
    "Contact": {"title": "Get in|touch", "panels": [
        (_AP["baloww"][1], "Baloww", "Booking and features", ("contact", "form")),
        (C.GROUP_PHOTO, "The label", "Projects and press", ("contact", "form")),
        (_AP["biig-geech"][1], "Biig Geech", "Booking and features", ("contact", "form"))]},
    "Press": {"title": "Press|kit", "panels": [
        (_AP["baloww"][0], "Baloww", "Press photo", ("roster", "baloww")),
        (C.GROUP_PHOTO, "4700 Enterprises", "Press photo", None),
        (_AP["biig-geech"][0], "Biig Geech", "Press photo", ("roster", "biig-geech"))]},
    "Policies": {"title": "Store|policies"},
    "404": {"title": "Page not|found"},
}


def page_roster(m):
    arts = ""
    for k, a in enumerate(C.ARTISTS):
        main, side = C.ARTIST_PHOTOS[a["slug"]]
        bio = "".join(f"<p>{e(p)}</p>" for p in a["bio"])
        bts = "".join(ext(l, u, alt=i > 0) for i, (l, u) in enumerate(a["buttons"]))
        city, since = a.get("based_in", ""), a.get("since", "")
        al, si = a["stats"][0][0], a["stats"][1][0]
        span = a["stats"][2][0] if len(a["stats"]) > 2 else ""
        sp = f", {span}" if span else ""
        disc = "".join(rel_card(m, r) for r in [r for r in C.RELEASES if r["a"][0] == a["slug"] and r["k"] in ("Album", "Single")][:4])
        arts += f'''
<article class="artist{" flip" if k % 2 else ""}" id="{a["slug"]}">
  <div class="rv">{photo(m, main, a["name"], "main", tag=f"A-0{k + 1}", tagr=f"With 4700 since {since}" if since else "")}{photo(m, side, a["name"] + (", candid" if side != main else ""), "side")}</div>
  <div class="rv" style="--d:2"><p class="label"><i></i>Recording artist{" · " + e(city) if city else ""}</p><h2 class="display chrome" style="font-size:var(--fs-display-l);margin:12px 0 0">{e(a["name"])}</h2>
  <dl class="kv"><div><dt>Albums{sp}</dt><dd data-count="{al}">{al}</dd></div><div><dt>Singles{sp}</dt><dd data-count="{si}">{si}</dd></div>{f'<div><dt>With 4700 since</dt><dd>{e(since)}</dd></div>' if since else ""}{f'<div><dt>Based in</dt><dd>{e(city)}</dd></div>' if city else ""}</dl>
  {bio}<div class="btns">{btn("Full page and press kit", m.link("roster", a["slug"]))}{bts}</div>
  <p class="label" style="margin-top:32px"><i></i>Latest from {e(a["name"])}</p><div class="disc-row">{disc}</div></div>
</article>'''
    prods = "".join(f'''<article class="card spot producer rv" style="--d:{i % 3}" id="{s}">{person_photo(m, s, n, "sq")}<p class="label">{e(r)}</p><h3 class="h2">{e(n)}</h3><p class="small mute">{e(b)}</p><span class="badge">{count_for(s)} releases on the site</span>{ext("Spotify", C.SPOTIFY_ARTIST.get(s, ""), alt=True, sm=True)}</article>''' for i, (s, n, r, b) in enumerate(C.PRODUCERS))
    return phead(m, "Roster", "The roster", f"{NUM[len(C.ARTISTS)]} artists, {NUM[len(C.PRODUCERS)].lower()} producers, one sound. Every 4700 record goes through the same process from the booth to release day, so the music comes out warm, clear and hard hitting every time.") + f'''
<div class="wrap" style="padding-top:28px"><div class="chips" role="group" aria-label="Show"><button type="button" class="chip" data-rfilter="all" aria-pressed="true">All {len(C.ARTISTS) + len(C.PRODUCERS)}</button><button type="button" class="chip" data-rfilter="artists" aria-pressed="false">Artists {len(C.ARTISTS)}</button><button type="button" class="chip" data-rfilter="producers" aria-pressed="false">Producers {len(C.PRODUCERS)}</button></div></div>
<section class="band rgroup" data-group="artists" aria-label="Artists" style="padding-top:24px"><div class="wrap">
  {sec("01", "Artists", "The artists")}
  {arts}
</div></section>
<section class="band grain rgroup" data-group="producers" aria-labelledby="pr"><div class="wrap">
  {sec("02", "Producers", "The producers behind the 4700 sound", "Every one of them is still part of the team, making records for the roster, for outside artists and for the beat store.").replace('class="h1"', 'class="h1" id="pr"')}
  <div class="grid g3">{prods}</div>
</div></section>
{cta_band(m)}
{next_band(m, "roster")}'''



# ---------------------------------------------------------------- member pages
# Every artist and producer gets a page of their own at /<slug>, with players,
# their full discography, who they make records with, and a press kit PDF.
PRESS_KITS = SRC / "assets" / "press-kits"  # made by src/press_kits.py, one PDF per member


def member(slug):
    """Everything the member page and the press kit show for one person."""
    a = next((x for x in C.ARTISTS if x["slug"] == slug), None)
    rels = [r for r in C.RELEASES if slug in r["a"]]
    if a:
        role, city, since = "Recording artist", a.get("based_in", ""), a.get("since", "")
        bio, buttons = list(a["bio"]), list(a["buttons"])
        photos = list(dict.fromkeys(C.ARTIST_PHOTOS.get(slug, ())))
        stats = a["stats"]
        name, kind = a["name"], "artist"
    else:
        s, name, r, b = next(p for p in C.PRODUCERS if p[0] == slug)
        role, _, city = r.partition(" · ")
        since, bio, kind, stats = "", [b] if b else [], "producer", []
        photos = [C.PRODUCER_PHOTOS[slug]] if slug in C.PRODUCER_PHOTOS else []
        buttons = [("Listen on Spotify", C.SPOTIFY_ARTIST.get(slug, "")), ("Apple Music", C.APPLE_ARTIST.get(slug, ""))]
    buttons = [(l, u) for l, u in buttons if u]
    feat_t = C.FEATURED.get(slug)
    feat = next((r for r in rels if r["t"] == feat_t), None) or next((r for r in rels if r["k"].startswith(("Album", "EP")) and C.SPOTIFY_ALBUM.get(r["t"])), None) or (rels[0] if rels else None)
    albums = sum(1 for r in rels if r["k"].startswith("Album"))
    eps = sum(1 for r in rels if r["k"].startswith("EP"))
    singles = sum(1 for r in rels if r["k"] == "Single")
    years = sorted({r["y"] for r in rels})
    with_ = {}
    for r in rels:
        for o in r["a"]:
            if o != slug and o in C.PEOPLE:
                with_[o] = with_.get(o, 0) + 1
    return {"slug": slug, "name": name, "kind": kind, "role": role, "city": city, "since": since, "bio": bio,
            "buttons": buttons, "photos": photos, "stats": stats, "releases": rels, "featured": feat,
            "albums": albums, "eps": eps, "singles": singles, "years": years,
            "with": sorted(with_.items(), key=lambda x: -x[1]),
            "spotify": C.SPOTIFY_ARTIST.get(slug, ""), "apple": C.APPLE_ARTIST.get(slug, "")}


def member_pages():
    out = []
    for s in member_order():
        p = member(s)
        what = "recording artist" if p["kind"] == "artist" else p["role"].split(",")[0].lower()
        desc = f"{p['name']}, {what} with 4700 Enterprises. Listen on Spotify and Apple Music, see every release and download the press kit."
        out.append((s, f"{p['name']} | 4700 Enterprises", desc))
    return out


def member_order():
    return [a["slug"] for a in C.ARTISTS] + [p[0] for p in C.PRODUCERS]


def _sp_id(url, kind):
    m_ = re.search(rf"open\.spotify\.com/{kind}/([A-Za-z0-9]+)", url or "")
    return m_.group(1) if m_ else ""


def _am_id(url):
    m_ = re.search(r"music\.apple\.com/([a-z]{2})/album/(?:[^/?#]+/)?(\d+)", url or "")
    return (m_.group(1), m_.group(2)) if m_ else None


def player(kind, src, title, height):
    """A lazy streaming player. Spotify and Apple Music both offer these embeds for albums."""
    if kind == "apple":
        attrs = 'allow="autoplay *; encrypted-media *; fullscreen *; clipboard-write" sandbox="allow-forms allow-popups allow-same-origin allow-scripts allow-storage-access-by-user-activation allow-top-navigation-by-user-activation"'
    else:
        attrs = 'allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture"'
    return f'<div class="mp-embed {kind}" style="--h:{height}px"><iframe src="{e(src)}" title="{e(title)}" loading="lazy" {attrs}></iframe></div>'


def kit_name(slug):
    return f"4700-enterprises-press-kit-{slug}.pdf"


def years_text(years):
    if not years:
        return ""
    return str(years[0]) if years[0] == years[-1] else f"{years[0]} to {years[-1]}"


def count_text(p):
    parts = [(p["albums"], "album"), (p["eps"], "EP"), (p["singles"], "single")]
    parts = [f"{n} {w}{'s' if n != 1 else ''}" for n, w in parts if n]
    return ", ".join(parts[:-1]) + (" and " if len(parts) > 1 else "") + parts[-1] if parts else ""


def page_member(m, slug):
    p = member(slug)
    name, rels, feat = p["name"], p["releases"], p["featured"]
    covers = [C.COVERS[r["t"]] for r in rels if r["t"] in C.COVERS]
    panels = [(ph_, name, p["role"].split(",")[0], "") for ph_ in p["photos"]]
    for r in rels:
        if len(panels) >= 4:
            break
        if r["t"] in C.COVERS and C.COVERS[r["t"]] not in p["photos"]:
            panels.append((C.COVERS[r["t"]], r["t"], f'{r["k"].split(",")[0]} · {r["y"]}', ""))
    n_rel = len(rels)
    lead = f"{len(rels)} release{'s' if n_rel != 1 else ''} with 4700" + (f", {years_text(p['years'])}" if p["years"] else "") + ". Press play, read the story, grab the press kit."
    hero = page_hero(m, name.replace(" ", "|", 1), p["role"] + (" · " + p["city"] if p["city"] else ""), lead, panels=panels or None)

    # 01 listen: the featured release on Spotify and Apple Music, or their top tracks when Apple has no album link
    play = ""
    if feat:
        sid = _sp_id(C.SPOTIFY_ALBUM.get(feat["t"]), "album")
        am = _am_id(C.APPLE_ALBUM.get(feat["t"]))
        art = _sp_id(p["spotify"], "artist")
        cells = []
        if sid:
            cells.append(("Spotify", player("spotify", f"https://open.spotify.com/embed/album/{sid}?utm_source=generator", f"{feat['t']} on Spotify", 452)))
        if am:
            cells.append(("Apple Music", player("apple", f"https://embed.music.apple.com/{am[0]}/album/{am[1]}", f"{feat['t']} on Apple Music", 452)))
        elif art:
            cells.append((f"Popular on Spotify", player("spotify", f"https://open.spotify.com/embed/artist/{art}?utm_source=generator", f"{name} on Spotify, popular tracks", 452)))
        grid = "".join(f'<div class="rv" style="--d:{i + 1}"><p class="label"><i></i>{e(l)}</p>{h}</div>' for i, (l, h) in enumerate(cells))
        fc = C.COVERS.get(feat["t"])
        play = f'''
<section class="band" aria-labelledby="mp-ls"><div class="wrap">
  {sec("01", "Listen", "Listen to " + name).replace('class="h1"', 'class="h1" id="mp-ls"')}
  <div class="mp-feat rv">{photo(m, fc, feat["t"] + " cover", tag=f'{feat["k"].split(",")[0]} · {feat["y"]}') if fc else ""}<div><p class="label"><i></i>Featured release</p><h3 class="display chrome">{e(feat["t"])}</h3><p class="mute">{e(feat["c"])} · {feat["y"]} · {e(feat["k"])}</p></div></div>
  <div class="mp-play">{grid}</div>
  <p class="small mute" style="margin-top:14px">The players come from Spotify and Apple Music. Sign in there to hear full tracks.</p>
</div></section>'''

    # 02 the story
    bio = "".join(f"<p>{e(x)}</p>" for x in p["bio"])
    facts = [("Role", p["role"])]
    if p["city"]:
        facts.append(("Based in", p["city"]))
    if p["since"]:
        facts.append(("With 4700 since", p["since"]))
    facts.append(("Releases on this site", str(n_rel)))
    if count_text(p):
        facts.append(("Albums, EPs and singles", count_text(p)))
    kv = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in facts)
    bts = "".join(ext(l, u, alt=i > 0) for i, (l, u) in enumerate(p["buttons"]))
    real = [n_ for n_ in p["photos"] if not n_.startswith("cover-")]  # covers already show in the discography
    pics = "".join(f'<div class="rv" style="--d:{i}">{photo(m, n_, name if i == 0 else name + ", second photo")}</div>' for i, n_ in enumerate(real))
    story = f'''
<section class="band grain" aria-labelledby="mp-ab"><div class="wrap">
  {sec("02", "Story", "About " + name).replace('class="h1"', 'class="h1" id="mp-ab"')}
  <div class="mp-about{" no-pic" if not real else ""}">
    <div class="rv"><div class="mp-bio">{bio or f"<p>{e(name)} is part of the 4700 Enterprises family.</p>"}</div><dl class="kv mp-kv">{kv}</dl><div class="btns">{bts}</div></div>
    {f'<div class="mp-pics">{pics}</div>' if pics else ""}
  </div>
</div></section>'''

    # 03 every release, newest first
    cards = "".join(rel_card(m, r, "rv") for r in rels)
    disc = f'''
<section class="band" aria-labelledby="mp-dc"><div class="wrap">
  {sec("03", "Discography", "Every release", f"{n_rel} release{'s' if n_rel != 1 else ''} with 4700, newest first. Tap one for the links and more like it.").replace('class="h1"', 'class="h1" id="mp-dc"')}
  <div class="rel-grid">{cards}</div>
</div></section>''' if rels else ""

    # 04 who they make records with on the roster
    wl = "".join(f'<a class="row rv" style="--d:{i % 6}" href="{m.link("roster", o)}">{person_photo(m, o, C.PEOPLE[o])}<div><b>{e(C.PEOPLE[o])}</b><span class="r2">{"Recording artist" if any(a["slug"] == o for a in C.ARTISTS) else "Producer"}</span></div><span class="r3">{c} release{"s" if c != 1 else ""} together</span><span class="arrow" aria-hidden="true"></span></a>' for i, (o, c) in enumerate(p["with"]))
    withs = f'''
<section class="band grain" aria-labelledby="mp-wt"><div class="wrap">
  {sec("04", "On the roster", "Made with").replace('class="h1"', 'class="h1" id="mp-wt"')}
  <div class="rows">{wl}</div>
</div></section>''' if wl else ""

    # 05 press kit
    kit = PRESS_KITS / kit_name(slug)
    kbtn = f'<a class="btn" href="assets/press/kits/{kit_name(slug)}" download>Download the press kit (PDF)</a>' if kit.exists() and not m.preview else ""
    photo_dl = "".join(f'<a class="btn alt sm" href="{m.photo_src(n_)}" download>Photo {i + 1}</a>' for i, n_ in enumerate(p["photos"]) if not n_.startswith("cover-"))
    bio_id = f"mp-bio-{slug}"
    press = f'''
<section class="band" aria-labelledby="mp-pk"><div class="wrap">
  {sec("05", "Press", "Press kit", f"A one-page PDF with the bio, facts, releases and links for {name}. For interviews and bookings, email {C.EMAIL}.").replace('class="h1"', 'class="h1" id="mp-pk"')}
  <div class="rv">
    <div class="dl-row"><div><b>Press kit</b><p class="small mute" style="margin:4px 0 0">Branded PDF, letter size</p></div><div class="btns" style="margin:0">{kbtn or '<span class="ph-tag" style="position:static">Coming soon</span>'}</div></div>
    {f'<div class="dl-row"><div><b>Press photos</b><p class="small mute" style="margin:4px 0 0">Photos of {e(name)} as used on this site</p></div><div class="btns" style="margin:0">{photo_dl}</div></div>' if photo_dl else ""}
    <div class="dl-row"><div style="flex:1 1 320px"><b>Bio</b><p class="small mute" id="{bio_id}" style="margin:4px 0 0;max-width:72ch">{e(" ".join(p["bio"]))}</p></div><button class="copy" type="button" data-copy="{bio_id}">Copy</button></div>
  </div>
</div></section>''' if p["bio"] else ""

    order = member_order()
    k = order.index(slug)
    prv, nxt = order[k - 1], order[(k + 1) % len(order)]
    nav = f'''
<nav class="band mp-nav" aria-label="More from the roster"><div class="wrap mp-nav-in">
  <a href="{m.link("roster", prv)}" class="rv"><small>Previous</small><b>{e(C.PEOPLE[prv])}</b></a>
  <a href="{m.link("roster", nxt)}" class="rv"><small>Next</small><b>{e(C.PEOPLE[nxt])}</b></a>
</div></nav>'''
    return hero + play + story + disc + withs + press + nav + next_band(m, "member")


def page_releases(m):
    chips = '<button type="button" class="chip" data-filter="all" aria-pressed="true">All</button>' + "".join(
        f'<button type="button" class="chip" data-filter="{s}" aria-pressed="false">{e(n)}</button>' for s, n in C.PEOPLE.items())
    cards = "".join(rel_card(m, r, "rv") for r in C.RELEASES)
    bp = next(r for r in C.RELEASES if r["t"] == "Baloww Pendergrass")
    return phead(m, "Releases", "Releases", "Ten years of records from the 4700 family. Every release here is on Spotify, Apple Music and wherever you listen.") + f'''
<section class="band" aria-label="Catalog"><div class="wrap" data-filterable>
  <div class="rel-hero rv">
    {photo(m, C.COVERS[bp["t"]], "Baloww Pendergrass cover", tag="Album · 2025")}
    <div><p class="label"><i></i>From the catalog · Baloww</p><h2 class="display chrome" style="font-size:var(--fs-display-l);margin:12px 0 16px">Baloww Pendergrass</h2>
    <p class="lead">The album Baloww Pendergrass came out in 2025, part of the 3 albums and 15 singles Baloww released from 2024 to 2026.</p>
    <div class="btns">{ext("Listen on Spotify", C.SPOTIFY_ALBUM["Baloww Pendergrass"])}{ext("Apple Music", "https://music.apple.com/us/album/baloww-pendergrass/1808600774", alt=True)}</div></div>
  </div>
  <div class="tools tools3">
    <label class="vh" for="rel-q">Search releases</label><input type="search" id="rel-q" placeholder="Search by title or artist">
    <label class="vh" for="rel-k">Type</label><select id="rel-k" data-kind><option value="all">All types</option><option value="album">Albums</option><option value="ep">EPs</option><option value="single">Singles</option><option value="other">Features and more</option></select>
    <label class="vh" for="rel-y">Year</label><select id="rel-y" data-year><option value="all">All years</option>{"".join(f'<option value="{y}">{y}</option>' for y in sorted({r["y"] for r in C.RELEASES}, reverse=True))}</select>
  </div>
  <div class="chips" role="group" aria-label="Filter by artist">{chips}</div>
  <p class="count" data-suffix=", newest first. Years, covers and links from Spotify."></p>
  <div class="rel-grid">{cards}</div>
  <p class="empty" hidden>Nothing here yet. New music is on the way.</p>
</div></section>
{signup(m, "Get new releases and beat drops in your inbox before anyone else. No spam, just music.", "rel")}
{next_band(m, "releases")}'''


def beat_rows(m, beats):
    out = ""
    for i, (code, t, pr, bpm, k, g, ln) in enumerate(beats):
        data = e(json.dumps({"code": code, "t": t, "pr": pr, "bpm": bpm, "k": k, "g": g, "ln": ln}))
        out += f'''<div class="beat" data-item data-tags="{g.lower()}" data-kind="all" data-bpm="{bpm}" data-key="{e(k.lower())}" data-text="{e((t + " " + pr + " " + g + " " + k).lower())}" data-beat="{data}"><button class="play" type="button" data-play="{e(t)}" data-sub="{e(code)} · {bpm} BPM"{m.audio_attr(code)} aria-label="Play {e(t)}"></button><div><div class="m">{e(code)}</div><button type="button" class="t linkish" data-open-beat>{e(t)}</button><div class="m">{e(pr)} · {bpm} BPM · {e(k)} · {e(g)}</div></div>{wave(28, i + 3)}<button type="button" class="btn sm" data-open-beat>From $29.99</button></div>'''
    return out


def page_beats(m):
    tiers = ""
    for i, (n, p, d, extra) in enumerate(C.LICENSES):
        b = btn(extra, m.link("contact", "form"), sm=True) if extra else ""
        tag = '<span class="tag">Good for a full release</span>' if i == 1 else ""
        tiers += f'<article class="card tier rv{" pick" if i == 1 else ""}" style="--d:{i}">{tag}<p class="label">L-0{i + 1} · {e(n)}</p><p class="price">{e(p)}</p><p class="mute">{e(d)}</p>{b}</article>'
    genres = sorted({b[5] for b in BEATS})
    keys = sorted({b[4] for b in BEATS})
    gchips = '<button type="button" class="chip" data-filter="all" aria-pressed="true">All styles</button>' + "".join(f'<button type="button" class="chip" data-filter="{g.lower()}" aria-pressed="false">{e(g)}</button>' for g in genres)
    kopts = '<option value="all">Any key</option>' + "".join(f'<option value="{e(k.lower())}">{e(k)}</option>' for k in keys)
    packs = "".join(f'<article class="card spot pack rv" style="--d:{i % 3}">{ph("Pack art to add", n)}<p class="label">P-0{i + 1}</p><h3 class="h3">{e(n)}</h3><p class="small mute">{e(d)}</p><div class="row2"><b>$24.99</b>{f'<button type="button" class="btn sm alt" data-pack="{e(n)}" data-cents="2499">Add to cart</button>' if n in getattr(C, "PACKS_ON_SALE", set()) else '<button type="button" class="btn sm alt" disabled>Coming soon</button>'}</div></article>' for i, (n, d) in enumerate(C.PACKS))
    faq = "".join(f"<details class='rv'><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in C.FAQ)
    code, t, pr, bpm, k, g, ln = FEATURED_BEAT
    return phead(m, "Beat store", "The 4700 beat store", "Beats and sample packs from the producers behind ten years of 4700 records. Pick a beat, pick a license, and start writing tonight.") + f'''
<section class="band" aria-labelledby="ft-h" data-rail-label="Featured beat"><div class="wrap">
  <div class="beat-hero rv" data-beat="{e(json.dumps({"code": code, "t": t, "pr": pr, "bpm": bpm, "k": k, "g": g, "ln": ln}))}">
    <div class="bh-top"><p class="label"><i></i>{e(code)} · {e(g)} · Featured</p><span class="label">{"Sample beat" if BEATS_ARE_SAMPLES else "New"}</span></div>
    <h2 class="t" id="ft-h">{e(t)}</h2>
    <div class="bar"><button class="play" type="button" data-play="{e(t)}" data-sub="{e(code)} · {bpm} BPM"{m.audio_attr(code)} aria-label="Play {e(t)}"></button>{wave(64, 11)}</div>
    <dl><div><dt>BPM</dt><dd>{bpm}</dd></div><div><dt>Key</dt><dd>{e(k)}</dd></div><div><dt>Style</dt><dd>{e(g)}</dd></div><div><dt>Producer</dt><dd>{e(pr)}</dd></div><div><dt>Length</dt><dd>{e(ln)}</dd></div></dl>
    <div class="btns" style="margin:0"><button type="button" class="btn" data-open-beat>Choose a license</button></div>
  </div>
</div></section>
<section class="band" aria-label="How buying a beat works" style="padding-top:0"><div class="wrap">{how_buy()}
</div></section>
<section class="band grain" aria-labelledby="bt-h" data-rail-label="Beats"><div class="wrap" data-filterable>
  {sec("01", "Beats", "Latest beats").replace('class="h1"', 'class="h1" id="bt-h"')}
  <div class="tools tools3">
    <label class="vh" for="bt-q">Search beats</label><input type="search" id="bt-q" placeholder="Search by title, producer or style">
    <label class="vh" for="bt-k">Key</label><select id="bt-k" data-key>{kopts}</select>
    <label class="range"><span>Max BPM <b data-bpm-out>160</b></span><input type="range" id="bt-bpm" min="70" max="160" step="2" value="160" data-bpm-max></label>
  </div>
  <div class="chips" role="group" aria-label="Filter by style">{gchips}</div>
  <p class="count" data-suffix=". Sample rows: the real beats, audio and Stripe checkout go in once the catalog and Stripe are ready."></p>
  <div class="beats">{beat_rows(m, BEATS)}</div>
  <p class="empty" hidden>No beats match that yet.</p>
</div></section>
<section class="band" id="terms" aria-labelledby="lic-h" data-rail-label="Licenses"><div class="wrap">
  {sec("02", "Licenses", "Pick a license").replace('class="h1"', 'class="h1" id="lic-h"')}
  <div class="grid g4">{tiers}</div>
  {lic_table()}
  <p class="small mute rv" style="max-width:70ch">License terms in short: credit the producer as “Prod. by [producer name]” wherever the song is released, and each lease covers the streams and videos listed above. Upgrade to the next license and your song stays up. Full license terms to add.</p>
</div></section>
{bundle_band(m)}
<section class="band grain" aria-labelledby="mk-h" data-rail-label="Producers"><div class="wrap">
  {sec("03", "The producers", "Made by the 4700 producers", "Every beat in the store comes from the producers behind ten years of 4700 records.").replace('class="h1"', 'class="h1" id="mk-h"')}
  {producer_strip(m)}
</div></section>
<section class="band" aria-labelledby="sp-h" data-rail-label="Sample packs"><div class="wrap">
  {sec("04", "Sample packs", "Sample packs", "Drums, loops and one shots from the 4700 sound, $24.99 per pack. Royalty free for use in your own records.").replace('class="h1"', 'class="h1" id="sp-h"')}
  <div class="grid g3">{packs}</div>
</div></section>
<section class="band light" aria-labelledby="fq-h" data-rail-label="FAQ"><div class="wrap" style="max-width:900px">
  {sec("05", "Questions", "Short FAQ").replace('class="h1"', 'class="h1" id="fq-h"')}
  {faq}
</div></section>
{custom_band(m)}
{next_band(m, "beats")}'''


COLOR_HEX = {"Black": "#0b0b0c", "White": "#f4f4f5", "Silver": "#b9b9be", "Carbon Grey": "#55575b", "Charcoal Heather": "#3f4044", "Maroon": "#5a1a28", "Navy Blazer": "#1e2440", "Team Royal": "#1d3d8c"}


def _sync_printful():
    """Merch from the Printful store when the build has PRINTFUL_API_TOKEN (see src/printful_sync.py)."""
    import printful_sync
    over = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((ROOT / "content" / "merch").glob("*.json"))]
    got = printful_sync.apply(C, over)
    if not got:
        return {}
    photos, hexes = got
    for c, h in hexes.items():
        COLOR_HEX.setdefault(c, h)
    return photos


PF_PHOTOS = _sync_printful()
for _p in C.MERCH:
    for _c in _p[4]:
        COLOR_HEX.setdefault(_c, "#77787d")


def merch_svg(shape, color="Black"):
    """A flat drawn mockup of the product, with the CD mark from the logo. Real product photos replace these."""
    f = COLOR_HEX.get(color, "#0b0b0c")
    ink = "#0b0b0c" if color == "White" else "#f4f4f5"
    mark = f'<g transform="translate(150 150) rotate(-40)"><ellipse rx="34" ry="12" fill="none" stroke="{ink}" stroke-width="3"/><ellipse rx="9" ry="3.4" fill="none" stroke="{ink}" stroke-width="2"/></g><text x="150" y="185" text-anchor="middle" font-family="Saira, sans-serif" font-style="italic" font-weight="900" font-size="22" fill="{ink}" style="font-stretch:125%">4700</text>'
    shapes = {
        "tee": f'<path d="M95 70 L125 58 Q150 74 175 58 L205 70 L240 100 L220 125 L200 112 L200 245 L100 245 L100 112 L80 125 L60 100 Z" fill="{f}" stroke="#8c8c91" stroke-width="1.5"/>' + mark,
        "longsleeve": f'<path d="M100 66 L126 56 Q150 72 174 56 L200 66 L222 90 L250 245 L224 250 L200 130 L200 248 L100 248 L100 130 L76 250 L50 245 L78 90 Z" fill="{f}" stroke="#8c8c91" stroke-width="1.5"/>' + mark,
        "hoodie": f'<path d="M110 70 Q150 30 190 70 L215 82 L245 150 L222 162 L205 128 L205 250 L95 250 L95 128 L78 162 L55 150 L85 82 Z" fill="{f}" stroke="#8c8c91" stroke-width="1.5"/><path d="M125 72 Q150 100 175 72" fill="none" stroke="#8c8c91" stroke-width="1.5"/><path d="M120 205 L180 205 L175 235 L125 235 Z" fill="none" stroke="#8c8c91" stroke-width="1.2"/>' + mark,
        "beanie": f'<path d="M85 190 Q85 90 150 90 Q215 90 215 190 Z" fill="{f}" stroke="#8c8c91" stroke-width="1.5"/><rect x="78" y="180" width="144" height="40" rx="8" fill="{f}" stroke="#8c8c91" stroke-width="1.5"/><text x="150" y="207" text-anchor="middle" font-family="Saira, sans-serif" font-style="italic" font-weight="900" font-size="16" fill="{ink}" style="font-stretch:125%">4700</text>',
        "cap": f'<path d="M80 170 Q80 100 150 100 Q220 100 220 170 Z" fill="{f}" stroke="#8c8c91" stroke-width="1.5"/><path d="M70 170 L250 170 Q245 190 200 190 L70 182 Z" fill="{f}" stroke="#8c8c91" stroke-width="1.5"/><text x="150" y="152" text-anchor="middle" font-family="Saira, sans-serif" font-style="italic" font-weight="900" font-size="18" fill="{ink}" style="font-stretch:125%">4700</text>',
        "poster": f'<rect x="90" y="45" width="120" height="170" fill="#f4f4f5" stroke="#8c8c91" stroke-width="1.5"/><rect x="100" y="55" width="100" height="100" fill="#1c1c1f"/><text x="150" y="178" text-anchor="middle" font-family="Saira, sans-serif" font-style="italic" font-weight="900" font-size="11" fill="#0b0b0c" style="font-stretch:125%">BALOWW PENDERGRASS</text><text x="150" y="196" text-anchor="middle" font-family="Montserrat, sans-serif" font-size="8" letter-spacing="2" fill="#646469">4700 ENTERPRISES</text>',
    }
    return f'<svg viewBox="0 0 300 280" role="img" aria-label="Drawn mockup">{shapes[shape]}</svg>'


def money(cents):
    return f"${cents / 100:.2f}".replace(".00", "")


def prod_img(m, p, color=None):
    """The Printful mockup photo where one exists for that color, else the drawn mockup."""
    pid, t, cat, prices, colors, tag, shape, ph_, blank = p
    color = color or colors[0]
    if (pid, color) in PF_PHOTOS:
        return f'<img src="{e(PF_PHOTOS[(pid, color)])}" alt="{e(t)} in {e(color)}, Printful mockup" loading="lazy" decoding="async">'
    if ph_ and ph_[0] == color:
        return f'<img src="{m.photo_src(ph_[1])}" alt="{e(t)} in {e(color)}, Printful mockup" loading="lazy" decoding="async">'
    return merch_svg(shape, color)


def feature_lead(p):
    """The approved line for the store hoodie; a plain line for any other product from Printful."""
    if p[4] == ["Black", "Maroon", "Navy Blazer", "Team Royal"] and "hood" in p[1].lower():
        return "A premium pullover hoodie with the 4700 mark, in black, maroon, navy and royal."
    cs = [c.lower() for c in p[4]]
    colors = cs[0] if len(cs) == 1 else ", ".join(cs[:-1]) + " and " + cs[-1]
    return e(f"{p[1]}, printed to order with the 4700 mark, in {colors}.")


def page_merch(m):
    cats = []
    for p in C.MERCH:
        if p[2] not in cats:
            cats.append(p[2])
    slug = lambda s: s.lower().replace(" ", "-")
    chips = '<button type="button" class="chip" data-filter="all" aria-pressed="true">All</button>' + "".join(f'<button type="button" class="chip" data-filter="{slug(c)}" aria-pressed="false">{e(c)}</button>' for c in cats)
    cards = ""
    for i, p in enumerate(C.MERCH):
        pid, t, cat, prices, colors, tag, shape, ph_, blank = p
        lo = min(prices.values())
        data = e(json.dumps({"id": pid, "t": t, "cat": cat, "prices": prices, "price": lo, "colors": colors, "shape": shape, "sizes": list(prices), "blank": blank, "hex": {c: COLOR_HEX[c] for c in colors}}))
        sw = "".join(f'<i style="background:{COLOR_HEX[c]}" title="{e(c)}"></i>' for c in colors)
        tg = f'<span class="tag">{e(tag)}</span>' if tag else ""
        alts = "".join(f'<template data-c="{e(c)}">{prod_img(m, p, c)}</template>' for c in colors)
        photo_cls = " has-photo" if (ph_ and ph_[0] == colors[0]) or (pid, colors[0]) in PF_PHOTOS else ""
        sizes = list(prices)
        cards += f'''<article class="prod rv" style="--d:{i % 3}" data-item data-tags="{slug(cat)}" data-kind="all" data-text="{e((t + " " + cat + " " + " ".join(colors)).lower())}" data-prod="{data}" tabindex="0">
  <div class="prod-img{photo_cls}">{tg}{prod_img(m, p)}<span class="quick">Quick view</span>{alts}</div>
  <div class="prod-meta"><div><p class="label">{e(cat)}</p><h3>{e(t)}</h3></div><b><small>From</small> {money(lo)}</b></div>
  <div class="swatch">{sw}<span class="small mute">{len(colors)} color{"s" if len(colors) > 1 else ""} · {e(sizes[0])} to {e(sizes[-1])}</span></div>
</article>'''
    ncol, mcol = merch_colors()
    hoodie = next((p for p in C.MERCH if "hood" in p[1].lower()), C.MERCH[0])
    hsw = "".join(f'<i style="background:{COLOR_HEX[c]}" title="{e(c)}"></i>' for c in hoodie[4])
    return phead(m, "Merch", "Merch", "Hoodies, tees and long sleeves from the 4700 store.") + f'''
<section class="band" aria-labelledby="dr-h" data-rail-label="The hoodie"><div class="wrap">
  <div class="drop rv">
    <div class="drop-copy"><p class="label"><i></i>{"The hoodie" if "hood" in hoodie[1].lower() else "Featured"} · {len(hoodie[4])} color{"s" if len(hoodie[4]) > 1 else ""}</p><h2 class="display chrome" id="dr-h">{e(hoodie[1])}</h2>
      <p class="lead">{feature_lead(hoodie)} From {money(min(hoodie[3].values()))}.</p>
      <div class="swatch" style="margin:4px 0 18px">{hsw}</div>
      <div class="btns">{btn("Shop the hoodie" if "hood" in hoodie[1].lower() else "Shop the store", m.link("merch", "shop"))}</div>
    </div>
    <div class="drop-art">{prod_img(m, hoodie)}<span class="tag">{e(hoodie[1])}</span></div>
  </div>
</div></section>
<section class="band grain" id="shop" aria-labelledby="sh-h" data-rail-label="Shop"><div class="wrap" data-filterable>
  {sec("01", "Shop", "Shop the store").replace('class="h1"', 'class="h1" id="sh-h"')}
  <div class="chips" role="group" aria-label="Filter by category">{chips}</div>
  <p class="count" data-suffix="{"." if CHECKOUT_LIVE else ". Checkout to connect."}"></p>
  <div class="prod-grid">{cards}</div>
  <p class="empty" hidden>Nothing here yet. New merch is on the way.</p>
</div></section>
<section class="band" aria-labelledby="mw-h" data-rail-label="How it works"><div class="wrap">
  {sec("02", "How it works", "Made to order").replace('class="h1"', 'class="h1" id="mw-h"')}
  {merch_steps()}
  <p class="small mute rv" style="margin-top:18px">Questions about an order? Email <span class="mail">{e(C.EMAIL)}</span> with your order number. Returns are on the <a href="{m.link("policies")}">store policies</a> page.</p>
</div></section>
<section class="band grain" aria-labelledby="mc-h" data-rail-label="Colors"><div class="wrap">
  {sec("03", "Colors", f"{ncol} colors across the line").replace('class="h1"', 'class="h1" id="mc-h"')}
  {mcol}
</div></section>
{signup(m, "Get merch restocks, new drops and label news in your inbox. No spam.", "mz")}
{next_band(m, "merch")}'''

def page_services(m):
    acc = "".join(f'''<details class="rv"{" open" if i == 0 else ""}><summary><span><small>0{i + 1}</small>{e(n)}</span></summary><div class="inner"><div><p class="lead">{e(d)}</p><div class="tags">{"".join(f"<span>{e(t)}</span>" for t in C.SERVICE_TAGS[n])}</div></div>{btn("Start a project", m.link("services", "start"), alt=True, sm=True)}</div></details>''' for i, (n, d) in enumerate(C.SERVICES))
    steps = "".join(f'<div class="step rv" style="--d:{i}"><h3 class="h3">{e(t)}</h3><p>{e(d)}</p></div>' for i, (t, d) in enumerate(C.STEPS))
    needs = "".join(f'<label class="check"><input type="checkbox" id="need-{i}" name="need" value="{e(n)}">{e(n)}</label>' for i, (n, d) in enumerate(C.SERVICES))
    opt = lambda xs: "".join(f"<option>{e(x)}</option>" for x in xs)
    return phead(m, "Services", "Work with 4700", "Ten years of making records taught us what it takes to put music out the right way. Tell us what you need, and our team will handle it, from the session to the release and beyond.") + f'''
<section class="band" aria-labelledby="wo-h"><div class="wrap">
  <div class="split2"><div class="side-head">{sec("01", "What we offer", "Five ways we can help").replace('class="h1"', 'class="h1" id="wo-h"')}<p class="deal rv">Every project is different, so every project gets its own quote.</p></div>
  <div class="acc">{acc}</div></div>
</div></section>
<section class="band grain" id="tools" aria-labelledby="ai-h"><div class="wrap">
  <div class="feature">
    <div class="rv">{sec("02", "Coming soon", "Tools for independent artists", "We are building AI tools that take the busy work out of being independent, from release planning to content. Coming soon.").replace('class="h1"', 'class="h1" id="ai-h"')}
    <div class="btns">{btn("Get on the list", m.link("services", "start"))}</div></div>
    <div class="rv" style="--d:2">{cd_svg()}</div>
  </div>
</div></section>
<section class="band" aria-labelledby="hw-h"><div class="wrap">
  {sec("03", "How it works", "Three steps").replace('class="h1"', 'class="h1" id="hw-h"')}
  <div class="steps">{steps}</div>
</div></section>
<section class="band light" id="start" aria-labelledby="st-h"><div class="wrap form-wrap">
  <div class="rv"><p class="label"><i></i>04 · Start a project</p><h2 class="h1" id="st-h" style="margin-top:12px">Start a project</h2><p class="mute" style="margin-top:14px">Someone from 4700 replies within 1 to 3 business days.</p></div>
  <div class="rv" style="--d:2">
    <form class="form" data-form="project" novalidate>
      <div class="two"><label class="field"><span>Name</span><input type="text" id="pj-name" name="name" autocomplete="name" required></label>
      <label class="field"><span>Email</span><input type="email" id="pj-email" name="email" autocomplete="email" required></label></div>
      <fieldset><legend>What you need</legend><div class="checks">{needs}</div></fieldset>
      <div class="two"><label class="field"><span>Budget range</span><select id="pj-budget" name="budget">{opt(C.BUDGETS)}</select></label>
      <label class="field"><span>Timeline</span><select id="pj-time" name="timeline">{opt(C.TIMELINES)}</select></label></div>
      <label class="field"><span>Links to your music or brand</span><input type="url" id="pj-links" name="links" placeholder="https://"></label>
      <label class="field"><span>Anything else we should know</span><textarea id="pj-notes" name="notes"></textarea></label>
      <div><button class="btn" type="submit"><span class="roll" data-t="Send project details">Send project details</span></button></div>
    </form>
    <p class="done" role="status">Thanks, we have your project. Someone from 4700 will reply within 1 to 3 business days.<small></small></p>
  </div>
</div></section>
{next_band(m, "services")}'''


def team_strip(m):
    people = [("blackmon-don", "Blackmon Don", "Cofounder · producer, engineer"), ("suppa", "Suppa", "Cofounder · producer, manager")] + [(s, n, r.split(" · ")[0]) for s, n, r, b in C.PRODUCERS[2:]]
    return '<div class="strip5">' + "".join(f'<article class="rv" style="--d:{i}">{person_photo(m, s, n)}<h3>{e(n)}</h3><p>{e(r)}</p></article>' for i, (s, n, r) in enumerate(people)) + "</div>"


def page_about(m):
    ch = "".join(f'<article class="chapter"><div class="rv"><p class="yr chrome">{e(y)}</p><p class="label" style="margin-top:12px">{e(t)}</p></div><p class="rv" style="--d:1">{e(d)}</p></article>' for y, t, d in C.STORY)
    return phead(m, "About", "Ten years of 4700", "4700 Enterprises began in 2017 with two producers from Miami and one plan: sign, develop and release independent talent the right way. Ten years later, the plan is bigger, but the reason is the same.") + f'''
<section class="band" style="padding-bottom:0"><div class="wrap">
  <div class="rv">{photo(m, C.GROUP_PHOTO, "The 4700 family together", "wide", tag="The 4700 family")}</div>
  <div class="stats-strip rv" style="margin-top:var(--s-7)">
    <div><b data-count="2017" data-plain="1">2017</b><span>Founded</span></div>
    <div><b data-count="2">2</b><span>Cofounders</span></div>
    <div><b data-count="{len(C.ARTISTS) + len(C.PRODUCERS)}">{len(C.ARTISTS) + len(C.PRODUCERS)}</b><span>Artists and producers</span></div>
    <div><b data-count="{ARTIST_RELEASES}">{ARTIST_RELEASES}</b><span>Albums and singles from the artists, 2024 to 2026</span></div>
  </div>
</div></section>
<section class="band" aria-labelledby="tl-h"><div class="wrap">
  {sec("01", "The timeline", "2017 to 2027").replace('class="h1"', 'class="h1" id="tl-h"')}
  {htl()}
</div></section>
<section class="band grain" aria-label="The full story"><div class="wrap">
  {sec("02", "The story", "Ten years, chapter by chapter")}
  <div class="timeline"><span class="bar"></span>{ch}</div>
</div></section>
<section class="band" aria-labelledby="tm-h"><div class="wrap">
  {sec("03", "The team", "The founders and producers").replace('class="h1"', 'class="h1" id="tm-h"')}
  {team_strip(m)}
</div></section>
<section class="band grain"><div class="wrap rv">
  <h2 class="display chrome" style="font-size:var(--fs-display-l);max-width:18ch">From North Miami and Miami Gardens to wherever you are listening.</h2>
  <p class="lead" style="margin-top:18px">Thank you for ten years. Here is to the next ten.</p>
  <div class="btns">{btn("Hear the music", m.link("releases"))}</div>
</div></section>
{cta_band(m)}
{next_band(m, "about")}'''


def socials_row():
    return "".join(ext(n, u if ok else "", alt=True, sm=True) for n, u, ok in C.SOCIALS)


def page_contact(m):
    em = e(C.EMAIL)
    routes = "".join(f'<button type="button" class="route rv" style="--d:{i}" data-route="{e(v)}" aria-pressed="{"true" if i == 0 else "false"}"><span class="code">{e(c)}</span><b>{e(t)}</b><span class="small">{e(d)}</span><span class="arrow" aria-hidden="true"></span></button>' for i, (c, t, d, v) in enumerate(C.ROUTES))
    return phead(m, "Contact", "Get in touch", "Tell us who you are and what you need, and we will point you to the right person.") + f'''
<section class="band" aria-labelledby="rt-h"><div class="wrap">
  {sec("01", "Pick a route", "What can we help with?").replace('class="h1"', 'class="h1" id="rt-h"')}
  <div class="routes">{routes}</div>
  <p class="small mute rv" style="margin-top:16px">Projects and services go fastest through the Start a project form on the Services page. For anything else, email <span class="mail">{em}</span>.</p>
</div></section>
<section class="band light" id="form" aria-labelledby="cf-h"><div class="wrap form-wrap">
  <div class="rv"><p class="label"><i></i>02 · Message</p><h2 class="h1" id="cf-h" style="margin-top:12px">Send a message</h2>
    <p style="margin-top:20px">Based in South Florida. Working with artists everywhere.</p>
    <p class="label" style="margin-top:28px">Call or visit</p><p><a class="mail" href="tel:+1{re.sub(r"\D", "", C.POLICY_FILL["phone"])}">{e(C.POLICY_FILL["phone"])}</a><br>4700 Enterprises LLC<br>{e(C.POLICY_FILL["address"])}</p>
    <p class="label" style="margin-top:28px">Follow 4700</p><p>We’re @4700enterprises on Instagram, TikTok, YouTube and everywhere else.</p><div class="socials">{socials_row()}</div></div>
  <div class="rv" style="--d:2">
    <form class="form" data-form="contact" novalidate>
      <div class="two"><label class="field"><span>Name</span><input type="text" id="ct-name" name="name" autocomplete="name" required></label>
      <label class="field"><span>Email</span><input type="email" id="ct-email" name="email" autocomplete="email" required></label></div>
      <label class="field"><span>Reason</span><select id="ct-reason" name="reason"><option>Projects</option><option>Beat store</option><option>Press</option><option>Other</option></select></label>
      <label class="field"><span>Message</span><textarea id="ct-msg" name="message" required></textarea></label>
      <div><button class="btn" type="submit"><span class="roll" data-t="Send message">Send message</span></button></div>
    </form>
    <p class="done" role="status">Thanks, your message is in. We will reply soon.<small></small></p>
  </div>
</div></section>
<section class="band grain" aria-labelledby="qa-h"><div class="wrap">
  {sec("03", "Quick answers", "Looking for something else?").replace('class="h1"', 'class="h1" id="qa-h"')}
  {contact_quick(m)}
</div></section>
{next_band(m, "contact")}'''


def page_press(m):
    facts = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in C.FACTS)
    founders = "".join(f'<article class="card rv" style="--d:{i}">{person_photo(m, s, n, "sq")}<p class="label">{e(r)}</p><h3 class="h2">{e(n)}</h3><p class="small mute">{e(b)}</p></article>' for i, ((n, r, b), s) in enumerate(zip(C.FOUNDERS, ["blackmon-don", "suppa"])))
    gal = [(C.ARTIST_PHOTOS["baloww"][0], "Baloww", "Baloww · portrait"), (C.ARTIST_PHOTOS["biig-geech"][0], "Biig Geech", "Biig Geech · portrait"), (C.ARTIST_PHOTOS["baloww"][1], "Baloww outside", "Baloww · candid"), (C.ARTIST_PHOTOS["biig-geech"][1], "Biig Geech outside", "Biig Geech · candid")]
    gallery = "".join(f'<div class="rv" style="--d:{i}">{photo(m, n, a, tag=t)}</div>' for i, (n, a, t) in enumerate(gal))
    files = (("For dark backgrounds", "assets/press/4700-enterprises-logo-chrome-for-dark-backgrounds.png"),
             ("For light backgrounds", "assets/press/4700-enterprises-logo-chrome-for-light-backgrounds.png"),
             ("Original on black", "assets/press/4700-enterprises-logo-original.jpg"))
    kits = "".join(f'<a class="btn alt sm" href="{f"assets/press/kits/{kit_name(s)}" if not m.preview else m.link("roster", s)}"{" download" if not m.preview else ""}>{e(C.PEOPLE[s])}</a>' for s in member_order() if (PRESS_KITS / kit_name(s)).exists())
    kits = kits or '<span class="ph-tag" style="position:static">Coming soon</span>'
    if m.preview:
        logos = '<span class="small mute">Chrome logo for dark and light backgrounds, PNG, download on the live site</span>'
        zipb = '<button type="button" class="btn" disabled>Download the press kit (ZIP)</button>'
    else:
        logos = "".join(f'<a class="btn alt sm" href="{f}" download>{n}</a>' for n, f in files)
        zipb = '<a class="btn" href="assets/press/4700-enterprises-press-kit.zip" download>Download the press kit (ZIP)</a>'
    return phead(m, "Press", "Press kit", f"Everything you need to write about 4700 Enterprises. For interviews or anything not here, email {C.EMAIL}.") + f'''
<section class="band" aria-labelledby="ds-h"><div class="wrap">
  {sec("01", "Descriptions", "About 4700, ready to use").replace('class="h1"', 'class="h1" id="ds-h"')}
  <div class="grid g2">
    <div class="quote rv"><p class="label">Short, about 40 words</p><p id="d-short">{e(C.PRESS_SHORT)}</p><button class="copy" type="button" data-copy="d-short">Copy</button></div>
    <div class="quote rv" style="--d:1"><p class="label">Long, about 100 words</p><p id="d-long">{e(C.PRESS_LONG)}</p><button class="copy" type="button" data-copy="d-long">Copy</button></div>
  </div>
</div></section>
<section class="band light" aria-labelledby="fs-h"><div class="wrap">
  {sec("02", "Fact sheet", "Fact sheet").replace('class="h1"', 'class="h1" id="fs-h"')}
  <dl class="facts rv">{facts}</dl>
</div></section>
<section class="band" aria-labelledby="fb-h"><div class="wrap">
  {sec("03", "Founders", "Founder bios").replace('class="h1"', 'class="h1" id="fb-h"')}
  <div class="grid g2">{founders}</div>
</div></section>
<section class="band grain" aria-labelledby="pp-h"><div class="wrap">
  {sec("04", "Press photos", "Press photos", "From the 2024 website and the label’s Instagram. Full-size files to add before launch.").replace('class="h1"', 'class="h1" id="pp-h"')}
  <div class="gallery">{gallery}</div>
</div></section>
<section class="band" aria-labelledby="dl-h"><div class="wrap">
  {sec("05", "Downloads", "Downloads").replace('class="h1"', 'class="h1" id="dl-h"')}
  <div class="rv">
    <div class="dl-row"><div><b>Logo files</b><p class="small mute" style="margin:4px 0 0">The chrome logo, cut out for dark and light backgrounds</p></div><div class="btns" style="margin:0">{logos}</div></div>
    <div class="dl-row"><div><b>Brand colors</b><p class="small mute" style="margin:4px 0 0">Black #000000, chrome #C2C2C6, white #FFFFFF, with the disc’s light: cyan #3FCFEF, blue #4355D6, violet #6757D5, gold #F0CD51</p></div><div class="swatches"><i style="background:#000"></i><i style="background:#C2C2C6"></i><i style="background:#fff"></i><i style="background:#3FCFEF"></i><i style="background:#4355D6"></i><i style="background:#6757D5"></i><i style="background:#F0CD51"></i></div></div>
    <div class="dl-row"><div style="flex:1 1 100%"><b>Press kit for each artist and producer</b><p class="small mute" style="margin:4px 0 0">A branded one-page PDF with the bio, facts, releases and links</p><div class="mp-press">{kits}</div></div></div>
  </div>
  <div class="btns">{zipb}</div>
</div></section>
{next_band(m, "press")}'''


SHEETS = '''<dialog id="release" class="sheet" aria-labelledby="rs-t"><div class="dlg">
  <div class="dlg-top"><p class="label" data-r-crumb>Releases</p><button class="x" type="button" aria-label="Close">×</button></div>
  <div class="rs-grid"><div class="rs-cover" data-r-cover></div>
  <div><p class="label" data-r-kind></p><h2 class="h1" id="rs-t" data-r-title style="margin:8px 0 6px"></h2><p class="mute" data-r-artist></p>
  <div class="btns" data-r-links></div>
  <dl class="kv"><div><dt>Artist</dt><dd data-r-credit></dd></div><div><dt>Year</dt><dd data-r-year></dd></div><div><dt>Type</dt><dd data-r-type></dd></div><div><dt>Label</dt><dd>4700 Enterprises</dd></div></dl>
  </div></div>
  <p class="label" style="margin-top:8px">More from this artist</p><div class="disc-row" data-r-more></div>
</div></dialog>
<dialog id="beat" class="sheet" aria-labelledby="bs-t"><div class="dlg">
  <div class="dlg-top"><p class="label" data-b-crumb>Beat store</p><button class="x" type="button" aria-label="Close">×</button></div>
  <div class="beat-hero"><p class="label" data-b-tag></p><p class="t" id="bs-t" data-b-title></p>
  <div class="bar"><button class="play" type="button" data-play data-b-play aria-label="Play"></button><span class="wave" aria-hidden="true">WAVE</span></div>
  <dl><div><dt>BPM</dt><dd data-b-bpm></dd></div><div><dt>Key</dt><dd data-b-key></dd></div><div><dt>Style</dt><dd data-b-style></dd></div><div><dt>Producer</dt><dd data-b-pr></dd></div><div><dt>Length</dt><dd data-b-len></dd></div></dl></div>
  <p class="label">Choose a license</p>
  <div class="lic-grid">LICOPTS<div class="total"><span class="label">Total</span><b data-b-total>$49.99</b><button type="button" class="btn" data-b-add>Add to cart</button></div></div>
  <p class="small mute">Credit the producer as “Prod. by [producer name]”. Stream caps apply per license. Exclusive from $499: make an offer on the Contact page.</p>
</div></dialog>
<dialog id="prod" class="sheet" aria-labelledby="ps-t"><div class="dlg">
  <div class="dlg-top"><p class="label" data-p-crumb>Merch</p><button class="x" type="button" aria-label="Close">×</button></div>
  <div class="rs-grid"><div class="ps-img" data-p-img></div>
  <div><p class="label" data-p-cat></p><h2 class="h1" id="ps-t" data-p-title style="margin:8px 0 6px"></h2><p class="ps-price" data-p-price></p>
  <p class="label" style="margin-top:16px">Color <span data-p-color></span></p><div class="ps-colors" data-p-colors></div>
  <div data-p-size-wrap><p class="label" style="margin-top:16px">Size</p><div class="ps-sizes" data-p-sizes></div></div>
  <div class="ps-buy"><div class="qty"><button type="button" data-q="-1" aria-label="Less">−</button><span data-p-qty>1</span><button type="button" data-q="1" aria-label="More">+</button></div><button type="button" class="btn" data-p-add>Add to cart</button></div>
  <details><summary>Details</summary><p data-p-blank></p></details>
  <details><summary>Size and fit</summary><p data-p-sizenote></p></details>
  <details><summary>Shipping and returns</summary><p>Printed to order. Shipping is worked out at checkout.</p></details>
  </div></div>
</div></dialog>
<div class="toast" role="status" aria-live="polite"><span class="ok">✓</span><span data-toast></span><button type="button" data-view-cart>View cart</button></div>
<div class="dock" aria-label="Player"><span class="mini-cd" aria-hidden="true"></span><div><b data-dock-t></b><small data-dock-s></small><small class="note">Preview audio to add</small></div><button type="button" class="play" data-dock-toggle aria-label="Pause"></button><span class="prog"><i></i></span><button type="button" class="x" data-dock-close aria-label="Close player">×</button></div>
<div class="cursor-play" aria-hidden="true">Open</div>'''


def sheets():
    opts = "".join(f'<label class="opt"><input type="radio" name="tier" value="{e(n)}" data-tier="{TIER_KEYS[i]}" data-cents="{cents(p)}"{" checked" if i == 1 else ""}><div><b>{e(n)}</b><span>{e(d.split(".")[0])}</span></div><b>{e(p)}</b></label>' for i, (n, p, d, x) in enumerate(C.LICENSES[:3]))
    return SHEETS.replace("LICOPTS", opts).replace('<span class="wave" aria-hidden="true">WAVE</span>', wave(60, 5))


def cents(p):
    return int(round(float(p.replace("$", "").replace("from ", "")) * 100))


def page_policies(m):
    f = dict(C.POLICY_FILL, email=C.EMAIL, site=C.SITE_URL.replace("https://", ""))
    toc = ""
    body = ""
    for i, (pid, t, paras) in enumerate(C.POLICIES):
        ps = "".join(f"<p>{e(p.format(**f))}</p>" for p in paras)
        body += f'''<section class="pol rv" id="{pid}" aria-labelledby="pol-{pid}"><span class="n">0{i + 1}</span><div><h2 class="h2" id="pol-{pid}">{e(t)}</h2>{ps}</div></section>'''
    return phead(m, "Policies", "Store policies", "How delivery, refunds, merch returns and your information work at the 4700 store. Last updated December 27, 2026.") + f'''
<section class="band" aria-label="Policies"><div class="wrap pol-wrap">{body}</div></section>'''


US_STATES = "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY PR".split()
STATE_OPTS = "".join(f'<option value="{x}">{x}</option>' for x in US_STATES)


def page_order(m):
    """The page Stripe sends buyers back to after paying. site.js fills it from /api/order."""
    return phead(m, "Order", "Thanks for your order", "Your downloads are below and in your email. Merch is printed to order and ships with tracking.") + '''
<section class="band" aria-label="Your order"><div class="wrap"><div class="order card" data-order aria-live="polite"><div data-order-body><p>Loading your order…</p></div></div></div></section>'''


BODIES = {"order": page_order, "policies": page_policies, "home": page_home, "roster": page_roster, "releases": page_releases, "beats": page_beats, "merch": page_merch,
          "services": page_services, "about": page_about, "contact": page_contact, "press": page_press}


SPRITE = """<svg class="sprite" width="0" height="0" aria-hidden="true" focusable="false"><defs>
<linearGradient id="hg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--d1)"/><stop offset=".3" style="stop-color:var(--d2)"/><stop offset=".55" style="stop-color:var(--d3)"/><stop offset=".8" style="stop-color:var(--d4)"/><stop offset="1" style="stop-color:var(--d5)"/></linearGradient>
<symbol id="i-disc" viewBox="-12 -12 24 24"><g transform="rotate(-38) scale(1 .46)"><circle r="10.6" fill="rgba(0,0,0,.35)" stroke="url(#hg)" stroke-width="2.2"/><path d="M0 0 L9.6 -4 A10.4 10.4 0 0 1 10.4 1.8 Z" fill="url(#hg)" opacity=".9"/><path d="M0 0 L-9.6 4 A10.4 10.4 0 0 1 -10.4 -1.8 Z" fill="url(#hg)" opacity=".55"/><circle r="4" fill="#050506" stroke="url(#hg)" stroke-width="1.6"/><circle r="1.4" fill="currentColor"/></g></symbol>
<symbol id="i-glint" viewBox="-12 -12 24 24"><path d="M0 -12 L1.7 -1.7 L12 0 L1.7 1.7 L0 12 L-1.7 1.7 L-12 0 L-1.7 -1.7 Z" fill="currentColor"/></symbol>
<symbol id="i-instagram" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="5.2" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4.1" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.4" cy="6.6" r="1.3" fill="currentColor"/></symbol>
<symbol id="i-youtube" viewBox="0 0 24 24"><rect x="2" y="5" width="20" height="14" rx="4.2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M10 9.2l5.2 2.8-5.2 2.8z" fill="currentColor"/></symbol>
<symbol id="i-tiktok" viewBox="0 0 24 24"><path d="M14.2 3v11.6a3.6 3.6 0 1 1-3.6-3.6" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round"/><path d="M14.2 3c.5 2.7 2.4 4.5 5.2 4.7" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round"/></symbol>
<symbol id="i-spotify" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9.6" fill="none" stroke="currentColor" stroke-width="2"/><path d="M7 9.4c3.4-1 7.2-.7 10.2 1M7.6 12.6c2.8-.8 5.8-.5 8.3.9M8.2 15.6c2.2-.6 4.4-.4 6.4.7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></symbol>
<symbol id="i-apple" viewBox="0 0 24 24"><path d="M9 18.5V6.8l10-2.3v11.3" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><circle cx="6.8" cy="18.4" r="2.4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="16.8" cy="16" r="2.4" fill="none" stroke="currentColor" stroke-width="2"/></symbol>
</defs></svg>"""

SOC_KEYS = {"Instagram": "instagram", "YouTube": "youtube", "TikTok": "tiktok", "Spotify": "spotify", "Apple Music": "apple"}


def soc_icons(cls="soc"):
    """Icon links to the label's social pages (confirmed ones only)."""
    out = ""
    for n, u, ok in C.SOCIALS:
        k = SOC_KEYS.get(n)
        if not (u and ok and k):
            continue
        out += f'<a class="si" href="{e(u)}" target="_blank" rel="noopener" aria-label="4700 Enterprises on {e(n)}"><svg aria-hidden="true"><use href="#i-{k}"/></svg><span class="si-t">{e(n)}</span></a>'
    return f'<div class="{cls}">{out}</div>'


def nav_link(m, p, n, current):
    cur = ' aria-current="page"' if p == current else ""
    return (f'<a class="nl" data-navlink href="{m.link(p)}"{cur}><svg class="nl-d" aria-hidden="true"><use href="#i-disc"/></svg>'
            f'<span class="nl-t"><span data-t="{e(n)}">{e(n)}</span></span><svg class="nl-g" aria-hidden="true"><use href="#i-glint"/></svg></a>')


PRELOAD = """<div class="pre" data-pre aria-hidden="true"><div class="pre-in">
  <div class="pre-disc spinme" data-spin data-pre-disc>@CD@</div>
  <div class="pre-logo">@LOGO@</div>
  <div class="pre-row"><span class="pre-n" data-pre-n>00</span><span class="pre-bar"><i data-pre-bar></i></span><span class="pre-hint">Drag the disc</span></div>
</div><div class="pre-cur pre-cur-a"></div><div class="pre-cur pre-cur-b"></div></div>"""


def header(m, current):
    items = "".join(f'<li>{nav_link(m, p, n, current)}</li>' for p, n in C.NAV)
    mitems = "".join(f'<li style="--i:{i}">{nav_link(m, p, n, current)}</li>' for i, (p, n) in enumerate(C.NAV + [("press", "Press kit")]))
    qbar = "".join(f'<a href="{m.link(p)}" data-navlink{" aria-current=\"page\"" if p == current else ""}><i class="qi qi-{p}" aria-hidden="true"></i>{e(n)}</a>' for p, n in C.QUICK)
    pre = PRELOAD.replace("@CD@", cd_svg()).replace("@LOGO@", m.logo(kind="lockup"))
    return f"""<a class="skip" href="#main">Skip to content</a>
{SPRITE}
{pre}
<header class="top" data-top><div class="wrap">
  <a class="brand" href="{m.link("home")}" aria-label="4700 Enterprises home">{m.logo()}</a>
  <nav class="dnav" aria-label="Main"><ul data-navpill><li class="nl-ind" aria-hidden="true"></li>{items}</ul></nav>
  <div class="acts">
    {soc_icons("soc top-soc")}
    <button class="theme-btn" type="button" data-theme-toggle aria-label="Switch to the white version"><span class="tb-dot"></span><span class="tb-txt">White</span></button>
    <button class="cart-top" type="button" data-open-cart aria-label="Open cart">Cart <b>(0)</b></button>
    <a class="btn sm cta" href="{m.link("beats")}"><span class="roll" data-t="Shop beats">Shop beats</span></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="mnav" aria-label="Open menu"><span></span></button>
  </div>
</div><div class="sprog" aria-hidden="true"><i></i></div></header>
<nav class="qbar" aria-label="Quick links">{qbar}<button type="button" class="qmenu" aria-label="Open menu" data-open-menu><i class="qi qi-menu" aria-hidden="true"></i>Menu</button></nav>
<nav class="rail" aria-label="Sections on this page" data-rail></nav>
<div class="mnav" id="mnav" aria-hidden="true" inert>
  <div class="mnav-top"><span>{m.logo()}</span><button class="mnav-x" type="button" aria-label="Close menu">&times;</button></div>
  <nav aria-label="Menu"><ol>{mitems}</ol></nav>
  <div class="mnav-foot"><button class="theme-btn big" type="button" data-theme-toggle aria-label="Switch to the white version"><span class="tb-dot"></span><span class="tb-txt">White version</span></button><a class="btn" href="{m.link("services", "start")}"><span class="roll" data-t="Start a project">Start a project</span></a>{soc_icons("soc big-soc")}</div>
</div>"""


def footer(m):
    explore = "".join(f'<li><a href="{m.link(p)}">{e(n)}</a></li>' for p, n in C.NAV + [("press", "Press kit")])
    # Only confirmed links show; unconfirmed ones stay hidden until SOCIALS marks them True.
    follow = "".join(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(n)}</a></li>' for n, u, ok in C.SOCIALS if ok and u)
    return f'''<footer class="foot grain"><div class="wrap">
  <div class="foot-grid">
    <div><p class="label"><i></i>4700 Enterprises</p><p class="lead">Independent music from South Florida since 2017. @4700enterprises everywhere.</p>{soc_icons("soc big-soc")}</div>
    <div><h2>Explore</h2><ul>{explore}</ul></div>
    <div><h2>Follow</h2><ul>{follow}</ul></div>
    <div><h2>Contact</h2><p class="mail">{e(C.EMAIL)}</p><p><a href="tel:+1{re.sub(r"\D", "", C.POLICY_FILL["phone"])}">{e(C.POLICY_FILL["phone"])}</a></p><p>Based in South Florida.<br>Working with artists everywhere.</p></div>
  </div>
  <div class="big rv">{m.logo(kind="lockup")}</div>
  <div class="base"><span>© <span data-cy>2026</span> 4700 Enterprises LLC · South Florida</span><script>document.querySelectorAll("[data-cy]").forEach(function(n){{n.textContent=new Date().getFullYear()}})</script><span><a href="{m.link("beats", "terms")}">License terms</a> · <a href="{m.link("policies")}">Policies</a> · <a href="{m.link("policies", "privacy")}">Privacy</a></span><a href="#main" data-top>Back to top ↑</a></div>
</div></footer>'''


CART = '''<button class="cart-btn" type="button" aria-label="Open cart">Cart <b>0</b></button>
<div class="shade"></div>
<aside class="drawer" aria-label="Cart"><header><b>Your cart</b><button class="x" type="button" aria-label="Close cart">×</button></header>
<ul></ul>
<footer><div class="sum"><span>Subtotal</span><span data-sub></span></div><div class="sum"><span>Bundle: 3rd lease free</span><span data-free></span></div><div class="sum" data-ship-row hidden><span>Shipping</span><span data-ship-amt></span></div><div class="sum total"><span>Total</span><span data-total></span></div>
<div class="ship" data-ship hidden><p class="note">Merch ships in the US. Add your state and ZIP to see shipping.</p><div class="ship-row"><select data-ship-state aria-label="State"><option value="">State</option>STATEOPTS</select><input data-ship-zip inputmode="numeric" autocomplete="postal-code" maxlength="10" placeholder="ZIP code" aria-label="ZIP code"></div></div>
<p class="note" data-hint></p><button class="btn" type="button" data-checkout>Checkout</button><p class="note">By checking out you agree to our <a href="POLLINK">store policies</a>. Prices in USD.</p><p class="note" data-co-msg hidden>Checkout opens here once Stripe is connected. Nothing is charged in this preview.</p></footer></aside>'''


def head(title, desc, extra=""):
    return f'''<!DOCTYPE html>
<html lang="en" data-palette="{PALETTE}" data-mode="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
{extra}
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#000000">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<script>document.documentElement.classList.add('js');try{{if(sessionStorage.getItem('4700-pre')==='1'||!/^\\/(index(\\.html)?)?$/.test(location.pathname))document.documentElement.classList.add('pre-seen')}}catch(e){{}}try{{var t=localStorage.getItem('4700-theme');if(t==='light'||t==='dark')document.documentElement.dataset.mode=t}}catch(e){{}}</script>'''


def build_site(out):
    m = Mode(False)
    if out.exists():
        shutil.rmtree(out)
    (out / "assets" / "press").mkdir(parents=True)
    (out / "css").mkdir()
    (out / "js").mkdir()
    press = {f.name: f.name for f in sorted((SRC / "assets" / "press-src").iterdir())}
    for dst in press:
        shutil.copy(SRC / "assets" / "press-src" / dst, out / "assets" / "press" / dst)
    shutil.copytree(SRC / "photos", out / "assets" / "photos")
    if BEAT_AUDIO:
        (out / "assets" / "beats").mkdir(parents=True, exist_ok=True)
        for code, a in BEAT_AUDIO.items():
            shutil.copy(a, out / "assets" / "beats" / (code + a.suffix.lower()))
    shutil.copytree(SRC / "assets" / "logo", out / "assets" / "logo")
    if PRESS_KITS.is_dir():
        shutil.copytree(PRESS_KITS, out / "assets" / "press" / "kits")
    facts_txt = "4700 Enterprises press kit\n\nShort description\n" + C.PRESS_SHORT + "\n\nLong description\n" + C.PRESS_LONG + "\n\nFact sheet\n" + "\n".join(f"{k}: {v}" for k, v in C.FACTS) + "\n\nFounders\n" + "\n".join(f"{n}, {r}: {b}" for n, r, b in C.FOUNDERS) + "\n"
    with zipfile.ZipFile(out / "assets" / "press" / "4700-enterprises-press-kit.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("4700-enterprises-press-kit.txt", facts_txt)
        for dst in press:
            z.write(out / "assets" / "press" / dst, "logos/" + dst)
    (out / "css" / "site.css").write_text(TOKENS + "\n" + logo_vars(False) + "\n" + CSS)
    (out / "js" / "site.js").write_text(JS)
    cfg = {"formEndpoint": FORM_ENDPOINT, "checkout": CHECKOUT_LIVE, "email": C.EMAIL}
    members = member_pages()
    for pid, title, desc in PAGES + members + [("404", "Page not found | 4700 Enterprises", "Page not found."), ("order", "Your order | 4700 Enterprises", "Your 4700 Enterprises order and downloads.")]:
        fname = "index.html" if pid == "home" else pid + ".html"
        path = "/" if pid == "home" else "/" + pid
        canon = f'<link rel="canonical" href="{C.SITE_URL}{path}"><meta property="og:url" content="{C.SITE_URL}{path}">' if pid not in ("404", "order") else '<meta name="robots" content="noindex">'
        if pid == "home":
            org = {"@context": "https://schema.org", "@type": "Organization", "name": "4700 Enterprises", "legalName": "4700 Enterprises LLC", "url": C.SITE_URL, "logo": C.SITE_URL + "/assets/logo/icon-512.png", "email": C.EMAIL, "foundingDate": "2017", "description": C.PRESS_SHORT, "sameAs": [u for n, u, ok in C.SOCIALS if ok and u]}
            canon += '<script type="application/ld+json">' + json.dumps(org) + '</script>'
        canon += '<script defer src="/_vercel/insights/script.js"></script>'
        og = canon + f'''<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:image" content="{C.SITE_URL}/assets/logo/og-image.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/logo/icon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="assets/logo/icon-180.png">'''
        body = BODIES[pid](m) if pid in BODIES else page_member(m, pid) if pid in C.PEOPLE else phead(m, "404", "Page not found", "That page isn’t here. Try the home page.") + f'<section class="band"><div class="wrap">{btn("Go home", "index.html")}</div></section>'
        doc = head(title, desc, og) + f'''
<link rel="stylesheet" href="css/site.css">
<script>window.SITE_CONFIG = {json.dumps(cfg)};</script>
</head>
<body>
{header(m, "roster" if pid in C.PEOPLE else pid)}
<main id="main">{body}</main>
{footer(m)}
{CART.replace("POLLINK", m.link("policies")).replace("STATEOPTS", STATE_OPTS)}
{sheets()}
<script src="js/site.js"></script>
</body>
</html>
'''
        (out / fname).write_text(doc)
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f'  <url><loc>{C.SITE_URL}{"/" if pid == "home" else "/" + pid}</loc></url>\n' for pid, _, _ in PAGES + members) + '</urlset>\n')
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {C.SITE_URL}/sitemap.xml\n")


LOGO_FILES = {"mark-d": "mark-dark.webp", "mark-l": "mark-light.webp", "lockup-d": "lockup-dark.webp", "lockup-l": "lockup-light.webp"}


def logo_vars(preview):
    """CSS variables that point the logo spans at the new chrome logo, dark and light."""
    import base64
    out = []
    for k, f in LOGO_FILES.items():
        if preview:
            u = "data:image/webp;base64," + base64.b64encode((SRC / "assets" / "logo" / f).read_bytes()).decode()
        else:
            u = "../assets/logo/" + f
        out.append(f"--lg-{k}: url({u});")
    return ":root{" + "".join(out) + "}"


def logo_symbol():
    svg = (LOGO_DIR / "4700-enterprises-logo-white-transparent.svg").read_text()
    paths = re.findall(r"<path\b[^>]*/>", svg)
    paths = [re.sub(r'\sfill="[^"]*"', "", p) for p in paths]
    return '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="lm" viewBox="0 0 2623 849" fill="currentColor">' + "".join(paths) + "</symbol></svg>"


HOT = (SRC / "hot.js").read_text()


def build_preview(out):
    m = Mode(True)
    out.mkdir(parents=True, exist_ok=True)
    sections = "".join(f'<div data-page="{pid}"{"" if pid == "home" else " hidden"}>{BODIES[pid](m)}</div>\n' for pid, _, _ in PAGES)
    search = "A review preview of the 4700 Enterprises record label website: home, roster, releases, beat store, services, about, contact and press kit pages in black, silver and white with the chrome CD logo, and scroll animations. Visitors browse artists and releases, filter the catalog, add beat licenses to a cart and send project requests. It works like a music label or record company site."
    doc = head("4700 Enterprises site preview", "Preview of the 4700 Enterprises label website.", f'<meta name="claude:search" content="{e(search)}">') + f'''
<style>{TOKENS}
{logo_vars(True)}
{CSS}</style>
</head>
<body>
<div class="pbar">Site preview, Dec 27, 2026. Artist photos, beats, forms and checkout are still placeholders.</div>
{header(m, "home")}
<main id="main">
{sections}</main>
{footer(m)}
{CART.replace("POLLINK", m.link("policies")).replace("STATEOPTS", STATE_OPTS)}
{sheets()}
<script>window.SITE_CONFIG = {json.dumps({"formEndpoint": FORM_ENDPOINT, "checkout": False, "email": C.EMAIL})};</script>
<script>{JS}</script>
<script type="module">{HOT}</script>
</body>
</html>
'''
    (out / "index.html").write_text(doc)


if __name__ == "__main__":
    build_site(ROOT / "dist")
    if "--site-only" in sys.argv:
        # hosts like Vercel only need dist/, and may not have Pillow for the one-file preview
        print("built", ROOT / "dist")
    else:
        build_preview(ROOT / "preview")
        print("built", ROOT / "dist", ROOT / "preview" / "index.html")
