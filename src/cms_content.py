"""Read the CMS content (content/*.json) and put it in place of the values in content.py.

content.py calls apply(globals()) at its end, so build.py sees the CMS content
without any other change. Each part is only replaced when its JSON exists, so the
site still builds from content.py alone. Set CMS_OFF=1 to ignore content/.

Edited in content/ (by the Label OS dashboard or by hand):
  content/roster/*.json     artists and producers (ARTISTS, PRODUCERS, PEOPLE, photos, Spotify and Apple links, FEATURED)
  content/releases/*.json   releases (RELEASES, COVERS, SPOTIFY_ALBUM, APPLE_ALBUM)
  content/beats/*.json      beats added in the CMS (CMS_BEATS; beats/beats.csv still works too)
  content/merch/*.json      merch (MERCH)
  content/settings/*.json   site settings, home page, page hooks, beat store, services, about and press, policies
"""
import hashlib, json, os, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
PHOTOS = ROOT / "src" / "photos"
ORDER = {"Album": 0, "Album, instrumentals": 0, "EP": 1, "EP, instrumentals": 1, "EP, instrumental": 1, "Single": 2, "Feature": 3, "Release": 3}


def _load(rel):
    p = CONTENT / rel
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _folder(rel):
    d = CONTENT / rel
    if not d.is_dir():
        return []
    out = []
    for p in sorted(d.glob("*.json")):
        v = json.loads(p.read_text(encoding="utf-8"))
        v["_file"] = p.stem
        out.append(v)
    return out


def _link(d):
    page, anchor = (d.get("page") or "home"), (d.get("anchor") or "")
    return (page, anchor) if anchor else (page,)


def _int(v, default=0):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return default


class Photos:
    """Maps CMS image paths to the photo names build.py uses (file name without .jpg, in src/photos)."""

    def __init__(self, ns):
        self.files = ns.setdefault("PHOTO_FILES", {})

    def __call__(self, path):
        if not path:
            return ""
        p = pathlib.Path(str(path).split("?")[0])
        f = PHOTOS / p.name
        if not f.exists():
            raise SystemExit(f"CMS: photo not found in src/photos: {path}")
        if p.suffix == ".jpg":
            return p.stem
        name = p.stem + "-" + p.suffix.lstrip(".").lower()
        self.files[name] = p.name  # build.py serves the file under its real name
        return name


def apply(ns):
    if os.environ.get("CMS_OFF") or not CONTENT.is_dir():
        return
    photo = Photos(ns)

    roster = sorted(_folder("roster"), key=lambda x: (_int(x.get("order"), 999), x.get("name", "")))
    if roster:
        artists = [x for x in roster if x.get("type") == "artist" and not x.get("hidden")]
        producers = [x for x in roster if x.get("type") == "producer" and not x.get("hidden")]
        ns["ARTISTS"] = [{
            "slug": a["slug"], "name": a["name"], "meta": a.get("meta", ""), "bio": [b for b in a.get("bio", []) if b],
            "stats": [(s.get("value", ""), s.get("label", "")) for s in a.get("stats", [])],
            "buttons": [(b.get("label", ""), b.get("url", "")) for b in a.get("buttons", [])],
            "based_in": a.get("based_in", ""), "since": str(a.get("since", "")),
        } for a in artists]
        ns["PRODUCERS"] = [(p["slug"], p["name"], p.get("meta", ""), " ".join(b for b in p.get("bio", []) if b)) for p in producers]
        ns["PEOPLE"] = {x["slug"]: x["name"] for x in artists + producers}
        ns["ARTIST_PHOTOS"] = {a["slug"]: (photo(a.get("photo")), photo(a.get("photo_2") or a.get("photo"))) for a in artists if a.get("photo")}
        ns["PRODUCER_PHOTOS"] = {p["slug"]: photo(p["photo"]) for p in producers if p.get("photo")}
        ns["SPOTIFY_ARTIST"] = {x["slug"]: x["spotify"] for x in roster if x.get("spotify")}
        ns["APPLE_ARTIST"] = {x["slug"]: x["apple_music"] for x in roster if x.get("apple_music")}
        ns["FEATURED"] = {x["slug"]: x["featured"] for x in roster if x.get("featured")}

    rel = [r for r in _folder("releases") if not r.get("hidden")]
    if rel:
        names = ns.get("PEOPLE", {})
        out = [{"t": r["title"], "a": list(r.get("artists") or []),
                "c": r.get("credit") or " with ".join(names.get(s, s) for s in (r.get("artists") or [])) or r["title"],
                "y": _int(r.get("year")), "k": r.get("kind", "Single"), "v": bool(r.get("video")),
                "_o": _int(r.get("order"))} for r in rel]
        # newest year first, then albums, EPs, singles, features; "order" breaks ties (lower first, new entries 0)
        out.sort(key=lambda x: (-x["y"], ORDER.get(x["k"], 9), x["_o"], x["t"].lower()))
        for x in out:
            del x["_o"]
        ns["RELEASES"] = out
        ns["COVERS"] = {r["title"]: photo(r["cover"]) for r in rel if r.get("cover")}
        ns["SPOTIFY_ALBUM"] = {r["title"]: r["spotify"] for r in rel if r.get("spotify")}
        ns["APPLE_ALBUM"] = {r["title"]: r["apple_music"] for r in rel if r.get("apple_music")}

    merch = sorted([m for m in _folder("merch") if not m.get("hidden")], key=lambda x: _int(x.get("order"), 999))
    if merch:
        ns["MERCH"] = [(
            m["id"], m["title"], m.get("category", ""),
            {s["size"]: int(round(float(s["price"]) * 100)) for s in m.get("sizes", [])},
            list(m.get("colors") or ["Black"]), m.get("tag", ""), m.get("shape", "tee"),
            (m.get("photo_color") or (m.get("colors") or ["Black"])[0], photo(m["photo"])) if m.get("photo") else None,
            m.get("blank", ""),
        ) for m in merch]

    s = _load("settings/site.json")
    if s:
        ns["EMAIL"], ns["HANDLE"] = s["email"], s["handle"]
        ns["SOCIALS"] = [(x["name"], x.get("url", ""), bool(x.get("live") and x.get("url"))) for x in s.get("socials", [])]
        ns["POLICY_FILL"] = dict(ns.get("POLICY_FILL", {}), **(s.get("policy_fill") or {}))
        if s.get("group_photo"):
            ns["GROUP_PHOTO"] = photo(s["group_photo"])

    h = _load("settings/home.json")
    if h:
        ns["HERO"] = {"title": "|".join(h["hero_title"]), "rot_lead": h["hero_rotate_lead"], "lead": h["hero_lead"]}
        ns["ROTATE"] = list(h["rotate"])
        ns["WHAT_WE_DO"] = [(x["title"], x["text"], x["button"], (x.get("page") or "home", x.get("anchor") or "")) for x in h["what_we_do"]]
        ns["LANES"] = [(x["key"], x["tab"], x["heading"], x["text"], [(b["label"], _link(b)) for b in x.get("buttons", [])]) for x in h["lanes"]]
        ns["WHY"] = [(x["title"], x["text"]) for x in h["why"]]
        ns["HOME_COPY"] = {"wwd": (h["wwd_title"], h["wwd_lead"]), "roster": h["roster_line"], "beats_t": h["beats_title"],
                           "services_t": h["services_title"], "timeline_t": h["timeline_title"], "merch_lead": h["merch_lead"]}
        ns["TIMELINE"] = [(x["year"], x["title"], x["text"]) for x in h["timeline"]]

    hk = _load("settings/hooks.json")
    if hk:
        ns["HOOKS"] = dict(ns.get("HOOKS", {}), **{k: v for k, v in hk.items() if v})

    b = _load("settings/beat-store.json")
    if b:
        ns["LICENSES"] = [(x["name"], x["price"], x["text"], x.get("button") or None) for x in b["licenses"]]
        ns["PACKS"] = [(x["title"], x["text"]) for x in b["packs"]]
        ns["PACKS_ON_SALE"] = {x["title"] for x in b["packs"] if x.get("on_sale")}  # packs whose files are ready
        ns["FAQ"] = [(x["question"], x["answer"]) for x in b["faq"]]

    sv = _load("settings/services.json")
    if sv:
        ns["SERVICES"] = [(x["name"], x["text"]) for x in sv["services"]]
        ns["SERVICE_TAGS"] = {x["name"]: list(x.get("tags") or []) for x in sv["services"]}
        ns["STEPS"] = [(x["title"], x["text"]) for x in sv["steps"]]
        ns["BUDGETS"], ns["TIMELINES"] = list(sv["budgets"]), list(sv["timelines"])
        ns["ROUTES"] = [(x["code"], x["title"], x["text"], x["topic"]) for x in sv["routes"]]

    ab = _load("settings/about.json")
    if ab:
        ns["STORY"] = [(x["years"], x["title"], x["text"]) for x in ab["story"]]
        ns["FOUNDERS"] = [(x["name"], x["role"], x["bio"]) for x in ab["founders"]]
        ns["PRESS_SHORT"], ns["PRESS_LONG"] = ab["press_short"], ab["press_long"]
        ns["FACTS"] = [(x["label"], x["value"]) for x in ab["facts"]]

    po = _load("settings/policies.json")
    if po:
        ns["POLICIES"] = [(x["key"], x["title"], list(x["paragraphs"])) for x in po["policies"]]

    # Beats added in the CMS. build.py adds them to the ones in beats/beats.csv.
    beats = []
    for x in _folder("beats"):
        if (x.get("status") or "live") != "live":
            continue
        audio = ROOT / str(x.get("preview") or "").lstrip("/") if x.get("preview") else None
        title, producer, bpm, key, genre = _from_name(audio.name if audio else "")
        # no code given: a short one that stays the same for this entry, e.g. B-3F2A
        code = (x.get("code") or "").strip() or "B-" + hashlib.sha1(x["_file"].encode()).hexdigest()[:4].upper()
        beats.append(((code, x.get("title") or title, x.get("producer") or producer, _int(x.get("bpm") or bpm),
                       x.get("key") or key, x.get("genre") or genre, x.get("length") or ""),
                      bool(x.get("featured")), audio if audio and audio.exists() else None))
    ns["CMS_BEATS"] = beats


def _from_name(name):
    """Title - Producer - BPM - Key - Genre.mp3, the beat file naming from the README."""
    parts = [x.strip() for x in re.sub(r"\.[A-Za-z0-9]+$", "", name).split(" - ")]
    return tuple(parts) if len(parts) == 5 else ("", "", "", "", "")
