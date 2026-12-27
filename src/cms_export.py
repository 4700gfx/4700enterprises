"""Write the site's editable content from content.py into content/ as JSON, for the CMS.

Run once when the CMS goes live (and again only if someone edits the content in
content.py by hand before then):  python3 src/cms_export.py
After that, content/ is the source for everything listed in src/cms_content.py:
edit it at /admin (the CMS) or in the JSON files, not in content.py.
Existing JSON files are overwritten.
"""
import json, os, pathlib, re, shutil, sys

SRC = pathlib.Path(__file__).resolve().parent
ROOT = SRC.parent
OUT = ROOT / "content"
os.environ["CMS_OFF"] = "1"  # read content.py as written, without the CMS overrides
sys.path.insert(0, str(SRC))
import content as C  # noqa: E402

PAGES = ["home", "roster", "releases", "beats", "merch", "services", "about", "contact", "press", "policies"]


def slugify(s):
    s = s.lower().replace("&", " ").replace("\u2019", "").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def photo(stem):
    return f"/src/photos/{stem}.jpg" if stem else ""


def link(t):
    t = tuple(t) + ("",)
    return {"page": t[0], "anchor": t[1]}


def write(rel, data):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    for d in ("releases", "roster", "merch", "settings"):
        if (OUT / d).exists():
            shutil.rmtree(OUT / d)
    (OUT / "beats").mkdir(parents=True, exist_ok=True)
    (OUT / "beats" / ".keep").touch()

    # Roster: artists and producers in one collection, so releases can point at either
    n = 0
    for a in C.ARTISTS:
        n += 1
        ph = C.ARTIST_PHOTOS.get(a["slug"], ("", ""))
        write(f"roster/{a['slug']}.json", {
            "name": a["name"], "slug": a["slug"], "type": "artist", "order": n,
            "meta": a["meta"], "bio": list(a["bio"]),
            "stats": [{"value": v, "label": l} for v, l in a["stats"]],
            "buttons": [{"label": l, "url": u} for l, u in a["buttons"]],
            "photo": photo(ph[0]), "photo_2": photo(ph[1]),
            "spotify": C.SPOTIFY_ARTIST.get(a["slug"], ""), "apple_music": C.APPLE_ARTIST.get(a["slug"], ""),
        })
    for slug, name, role, bio in C.PRODUCERS:
        n += 1
        write(f"roster/{slug}.json", {
            "name": name, "slug": slug, "type": "producer", "order": n, "meta": role, "bio": [bio],
            "photo": photo(C.PRODUCER_PHOTOS.get(slug, "")),
            "spotify": C.SPOTIFY_ARTIST.get(slug, ""), "apple_music": C.APPLE_ARTIST.get(slug, ""),
        })

    for i, r in enumerate(C.RELEASES, 1):
        stem = C.COVERS.get(r["t"], "")
        slug = stem[len("cover-"):] if stem.startswith("cover-") else slugify(r["t"])
        write(f"releases/{slug}.json", {
            "title": r["t"], "artists": list(r["a"]), "credit": r["c"], "year": r["y"], "kind": r["k"],
            "video": bool(r["v"]), "cover": photo(stem), "spotify": C.SPOTIFY_ALBUM.get(r["t"], ""), "order": i,
        })

    for i, (pid, title, cat, prices, colors, tag, shape, ph, blank) in enumerate(C.MERCH, 1):
        write(f"merch/{pid.lower()}.json", {
            "title": title, "id": pid, "order": i, "category": cat,
            "sizes": [{"size": s, "price": round(c / 100, 2)} for s, c in prices.items()],
            "colors": list(colors), "tag": tag, "shape": shape,
            "photo": photo(ph[1]) if ph else "", "photo_color": ph[0] if ph else "", "blank": blank,
        })

    write("settings/site.json", {
        "email": C.EMAIL, "handle": C.HANDLE,
        "socials": [{"name": nm, "url": u, "live": bool(ok)} for nm, u, ok in C.SOCIALS],
        "policy_fill": dict(C.POLICY_FILL),
        "group_photo": photo(C.GROUP_PHOTO),
    })
    hc = C.HOME_COPY
    write("settings/home.json", {
        "hero_title": C.HERO["title"].split("|"), "hero_rotate_lead": C.HERO["rot_lead"], "hero_lead": C.HERO["lead"],
        "rotate": list(C.ROTATE),
        "what_we_do": [dict(title=t, text=d, button=b, **link(l)) for t, d, b, l in C.WHAT_WE_DO],
        "lanes": [{"key": k, "tab": t, "heading": h, "text": d, "buttons": [dict(label=lb, **link(l)) for lb, l in cta]} for k, t, h, d, cta in C.LANES],
        "why": [{"title": t, "text": d} for t, d in C.WHY],
        "wwd_title": hc["wwd"][0], "wwd_lead": hc["wwd"][1], "roster_line": hc["roster"], "beats_title": hc["beats_t"],
        "services_title": hc["services_t"], "timeline_title": hc["timeline_t"], "merch_lead": hc["merch_lead"],
        "timeline": [{"year": y, "title": t, "text": d} for y, t, d in C.TIMELINE],
    })
    write("settings/hooks.json", {p: C.HOOKS.get(p, "") for p in PAGES if p != "home"})
    write("settings/beat-store.json", {
        "licenses": [{"name": nm, "price": p, "text": d, "button": b or ""} for nm, p, d, b in C.LICENSES],
        "packs": [{"title": t, "text": d} for t, d in C.PACKS],
        "faq": [{"question": q, "answer": a} for q, a in C.FAQ],
    })
    write("settings/services.json", {
        "services": [{"name": nm, "text": d, "tags": list(C.SERVICE_TAGS.get(nm, []))} for nm, d in C.SERVICES],
        "steps": [{"title": t, "text": d} for t, d in C.STEPS],
        "budgets": list(C.BUDGETS), "timelines": list(C.TIMELINES),
        "routes": [{"code": c, "title": t, "text": d, "topic": v} for c, t, d, v in C.ROUTES],
    })
    write("settings/about.json", {
        "story": [{"years": y, "title": t, "text": d} for y, t, d in C.STORY],
        "founders": [{"name": nm, "role": r, "bio": b} for nm, r, b in C.FOUNDERS],
        "press_short": C.PRESS_SHORT, "press_long": C.PRESS_LONG,
        "facts": [{"label": k, "value": v} for k, v in C.FACTS],
    })
    write("settings/policies.json", {
        "policies": [{"key": k, "title": t, "paragraphs": list(ps)} for k, t, ps in C.POLICIES],
    })
    print("wrote", OUT)


if __name__ == "__main__":
    main()
