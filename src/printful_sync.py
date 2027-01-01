"""Merch from the Printful store, at build time.

When PRINTFUL_API_TOKEN is set (it is in Vercel), the build reads every product in the
Printful store the token belongs to and uses it for the Merch page: name, colors, sizes,
prices (Printful's retail price) and mockup photos. Add a product in Printful, redeploy,
and it's on the site. api/_lib/printful.js reads the same store at checkout, with the same
rules, so the ids and prices match.

content/merch/*.json still works as overrides, matched to a Printful product by name:
order, tag, category, blank text and hidden. Without a token (or if Printful can't be
reached) the build uses content/merch as before.
"""
import json, os, re, urllib.request

API = "https://api.printful.com"
SIZE_ORDER = ["XXS", "XS", "S", "M", "L", "XL", "2XL", "XXL", "3XL", "XXXL", "4XL", "5XL", "6XL", "OS", "One size"]


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", str(s or "").lower()).strip()


def _get(path, token):
    req = urllib.request.Request(API + path, headers={"Authorization": f"Bearer {token}", "User-Agent": "4700-site-build"})
    if os.environ.get("PRINTFUL_STORE_ID"):
        req.add_header("X-PF-Store-Id", os.environ["PRINTFUL_STORE_ID"])
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)["result"]


def size_key(s):
    return (SIZE_ORDER.index(s) if s in SIZE_ORDER else 99, s)


def category_for(title, type_name=""):
    t = norm(title + " " + type_name)
    for words, cat in ((("hoodie", "hooded", "zip"), "Hoodies"), (("long sleeve", "longsleeve"), "Long sleeves"), (("crewneck", "sweatshirt"), "Sweatshirts"),
                       (("tee", "t shirt", "shirt"), "Tees"), (("hat", "cap", "beanie", "snapback"), "Hats"), (("poster", "print"), "Posters")):
        if any(w in t for w in words):
            return cat
    return "Merch"


def shape_for(cat):
    return {"Hoodies": "hoodie", "Sweatshirts": "hoodie", "Long sleeves": "longsleeve"}.get(cat, "tee")


def variant_color_size(v):
    c, s = v.get("color"), v.get("size")
    if c and s:
        return c, s
    parts = [p.strip() for p in str(v.get("name", "")).split("/")]
    if len(parts) >= 3:
        return parts[-2], parts[-1]
    if len(parts) == 2:
        return parts[-1], "One size"
    return c or "Default", s or "One size"


def build_products(products, details, overrides, catalog_colors=None):
    """products: /store/products rows; details: {id: sync_variants}; overrides: content/merch dicts.
    Returns (merch tuples for build.py, photos {(pid, color): url}, hex {color: code})."""
    by_name = {norm(o.get("title")): o for o in overrides}
    out, photos, hexes = [], {}, dict(catalog_colors or {})
    for n, p in enumerate(products):
        if p.get("is_ignored"):
            continue
        vs = [v for v in details.get(p["id"], []) if not v.get("is_ignored")]
        if not vs:
            continue
        o = by_name.get(norm(p["name"]), {})
        if o.get("hidden"):
            continue
        colors, prices = [], {}
        for v in vs:
            c, s = variant_color_size(v)
            if c not in colors:
                colors.append(c)
            try:
                cents = int(round(float(v.get("retail_price") or 0) * 100))
            except ValueError:
                cents = 0
            prices[s] = max(prices.get(s, 0), cents)
            if (p["id"], c) not in photos:
                prev = next((f.get("preview_url") for f in v.get("files", []) if f.get("type") == "preview" and f.get("preview_url")), None)
                if prev:
                    photos[(p["id"], c)] = prev
        prices = {s: prices[s] for s in sorted(prices, key=size_key) if prices[s] > 0}
        if not prices:
            continue
        pid = o.get("id") or f"PF-{p['id']}"
        cat = o.get("category") or category_for(p["name"])
        out.append({"pf": p["id"], "id": pid, "title": p["name"], "category": cat, "prices": prices, "colors": colors,
                    "tag": o.get("tag", ""), "shape": o.get("shape") or shape_for(cat), "blank": o.get("blank", ""),
                    "order": int(o.get("order", 100 + n)), "thumb": p.get("thumbnail_url") or ""})
    out.sort(key=lambda x: (x["order"], x["title"].lower()))
    return out, {(x["id"], c): u for x in out for (pf, c), u in photos.items() if pf == x["pf"]}, hexes


def fetch(token, overrides):
    products = []
    for offset in range(0, 1000, 100):
        page = _get(f"/store/products?limit=100&offset={offset}", token)
        products += page
        if len(page) < 100:
            break
    details, colors = {}, {}
    for p in products:
        if p.get("is_ignored"):
            continue
        r = _get(f"/store/products/{p['id']}", token)
        details[p["id"]] = r.get("sync_variants", [])
        # swatch colors from Printful's catalog product (one call per product)
        cat_id = next((v.get("product", {}).get("product_id") for v in details[p["id"]] if v.get("product")), None)
        if cat_id:
            try:
                for cv in _get(f"/products/{cat_id}", token).get("variants", []):
                    if cv.get("color") and cv.get("color_code"):
                        colors.setdefault(cv["color"], cv["color_code"])
            except Exception:
                pass
    return build_products(products, details, overrides, colors)


def apply(C, overrides):
    """Replace C.MERCH with the Printful store's products. Returns (photos, hex) or None if skipped."""
    token = os.environ.get("PRINTFUL_API_TOKEN", "").strip()
    if not token or os.environ.get("PRINTFUL_SYNC") == "0":
        return None
    try:
        items, photos, hexes = fetch(token, overrides)
    except Exception as ex:  # never break the build over Printful
        print(f"printful sync skipped: {ex}")
        return None
    if not items:
        print("printful sync: no products in the store, keeping content/merch")
        return None
    C.MERCH = [(x["id"], x["title"], x["category"], x["prices"], x["colors"], x["tag"], x["shape"], None, x["blank"]) for x in items]
    C.MERCH_SOURCE = "Printful store, read at build time"
    print(f"printful sync: {len(items)} products")
    return photos, hexes
