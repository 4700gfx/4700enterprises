"""Make the branded press kit PDF for every artist and producer.

    python3 src/press_kits.py

Writes src/assets/press-kits/4700-enterprises-press-kit-<slug>.pdf, one page, letter size.
build.py copies that folder to dist/assets/press/kits/ and links each PDF from the
member pages and the press page. Run this again after a bio, photo or release changes,
then rebuild and commit the PDFs (Vercel has no browser to print them).

Needs Node with playwright-core and a Chromium. Set CHROME to the browser's path if it
isn't found, e.g. CHROME=/usr/bin/chromium python3 src/press_kits.py
"""
import html, os, pathlib, shutil, subprocess, sys, tempfile

SRC = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
import build as B  # noqa: E402
import content as C  # noqa: E402

e = html.escape
OUT = B.PRESS_KITS
FONTS = B.FONTS


def img(name):
    if not name:
        return ""
    return (SRC / "photos" / C.PHOTO_FILES.get(name, name + ".jpg")).as_uri()


def kit_html(slug):
    p = B.member(slug)
    name, rels = p["name"], p["releases"]
    hero = p["photos"][0] if p["photos"] else (C.COVERS.get(p["featured"]["t"]) if p["featured"] else "")
    facts = []
    if p["city"]:
        facts.append(("Based in", p["city"]))
    if p["since"]:
        facts.append(("With 4700 since", p["since"]))
    facts.append(("Releases with 4700", str(len(rels))))
    if B.count_text(p):
        facts.append(("Catalog", B.count_text(p)))
    if p["years"]:
        facts.append(("Release years", B.years_text(p["years"])))
    if p["featured"]:
        facts.append(("Featured release", f'{p["featured"]["t"]}, {p["featured"]["y"]}'))
    kv = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in facts)
    bio = "".join(f"<p>{e(x)}</p>" for x in p["bio"]) or f"<p>{e(name)} is part of the 4700 Enterprises family.</p>"
    sel = [r for r in rels if r["t"] in C.COVERS][:8]
    covers = "".join(f'<figure><img src="{img(C.COVERS[r["t"]])}" alt=""><figcaption><b>{e(r["t"])}</b><span>{e(r["k"].split(",")[0])} · {r["y"]}</span></figcaption></figure>' for r in sel)
    withs = ", ".join(f"{C.PEOPLE[o]} ({c})" for o, c in p["with"][:6])
    page = f"{C.SITE_URL}/{slug}"
    links = [("On the web", page.replace("https://", ""), page)]
    for l, u in p["buttons"]:
        if "spotify.com" in u:
            links.append(("Spotify", f"Listen to {name} on Spotify", u))
        elif "music.apple.com" in u:
            links.append(("Apple Music", f"Listen to {name} on Apple Music", u))
        elif "instagram.com" in u:
            links.append(("Instagram", "@" + u.rstrip("/").rsplit("/", 1)[-1], u))
    links.append(("Press and booking", C.EMAIL, "mailto:" + C.EMAIL))
    lk = "".join(f'<div><dt>{e(k)}</dt><dd><a href="{e(u)}">{e(v)}</a></dd></div>' for k, v, u in links)
    logo = (SRC / "assets" / "logo" / "lockup-dark.png").as_uri()
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>{e(name)} press kit | 4700 Enterprises</title>
<link rel="stylesheet" href="{FONTS}">
<style>
@page {{ size: letter; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; background: #000; color: #fff; }}
body {{ width: 8.5in; height: 11in; overflow: hidden; font: 500 var(--fs, 9.4pt)/1.5 Montserrat, Arial, sans-serif; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.pg {{ position: relative; height: 11in; overflow: hidden; padding: .5in .55in .42in; display: flex; flex-direction: column; gap: .18in; }}
a {{ color: inherit; text-decoration: none; }}
.holo {{ position: absolute; left: 0; right: 0; top: 0; height: 5px; background: linear-gradient(90deg, #3FCFEF, #4355D6 35%, #6757D5 65%, #F0CD51); }}
.top {{ display: flex; justify-content: space-between; align-items: center; }}
.top img {{ height: .42in; }}
.lab {{ font: 500 7pt/1.3 Montserrat, sans-serif; letter-spacing: .18em; text-transform: uppercase; color: #8E8E96; }}
.hero {{ display: grid; grid-template-columns: 2.9in 1fr; gap: .3in; align-items: stretch; }}
.ph {{ position: relative; height: 3.25in; clip-path: polygon(0 0, calc(100% - 22px) 0, 100% 22px, 100% 100%, 22px 100%, 0 calc(100% - 22px)); background: #111; }}
.ph img {{ width: 100%; height: 100%; object-fit: cover; display: block; filter: grayscale({1 if hero in C.BW_PHOTOS else 0}) contrast(1.04); }}
.ph::after {{ content: ""; position: absolute; inset: 0; background: linear-gradient(140deg, rgba(63,207,239,.18), transparent 40%, rgba(103,87,213,.22)); mix-blend-mode: screen; }}
h1 {{ font-family: Saira, sans-serif; font-stretch: 125%; font-weight: 900; font-style: italic; font-size: {38 if len(name) > 12 else 46}pt; line-height: .95; letter-spacing: -.01em; margin: .06in 0 .1in; text-transform: uppercase;
  color: #ECECF1; }}
.role {{ font-weight: 600; color: #C2C2C6; margin: 0 0 .14in; }}
dl {{ margin: 0; display: grid; grid-template-columns: 1fr 1fr; border-top: 1px solid #2A2A2E; }}
dl div {{ padding: 6px 0; border-bottom: 1px solid #2A2A2E; padding-right: 10px; }}
dt {{ font: 500 6.5pt/1.3 Montserrat, sans-serif; letter-spacing: .14em; text-transform: uppercase; color: #8E8E96; }}
dd {{ margin: 2px 0 0; font-weight: 600; font-size: 9pt; overflow-wrap: anywhere; }}
.bio p {{ margin: 0 0 .07in; color: #D8D8DE; }}
h2 {{ font-family: Saira, sans-serif; font-stretch: 125%; font-weight: 900; font-style: italic; font-size: 13pt; text-transform: uppercase; margin: 0 0 .1in; letter-spacing: .01em; }}
.cv {{ display: grid; grid-template-columns: repeat(8, minmax(0, 1fr)); gap: 8px; }}
.cv figure {{ min-width: 0; }}
.cv figure {{ margin: 0; }}
.cv img {{ width: 100%; aspect-ratio: 1; object-fit: cover; display: block; clip-path: polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px)); }}
.cv figcaption {{ margin-top: 4px; font-size: 6.4pt; line-height: 1.25; color: #8E8E96; }}
.cv b {{ display: block; color: #fff; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.links dl {{ grid-template-columns: repeat(3, 1fr); }}
.foot {{ margin-top: auto; display: flex; justify-content: space-between; align-items: end; border-top: 1px solid #2A2A2E; padding-top: .1in; }}
.foot b {{ font-weight: 600; color: #C2C2C6; }}
</style></head><body><div class="pg"><span class="holo"></span>
<div class="top"><img src="{logo}" alt="4700 Enterprises"><span class="lab">Press kit · {e(name)}</span></div>
<div class="hero">
  <div class="ph">{f'<img src="{img(hero)}" alt="">' if hero else ""}</div>
  <div><span class="lab">{"Recording artist" if p["kind"] == "artist" else "Producer"} · 4700 Enterprises</span><h1>{e(name)}</h1>
  <p class="role">{e(p["role"])}{" · " + e(p["city"]) if p["city"] else ""}</p><dl>{kv}</dl></div>
</div>
<div class="bio"><h2>Bio</h2>{bio}</div>
{f'<div><h2>Selected releases</h2><div class="cv">{covers}</div></div>' if covers else ""}
{f'<div><h2>Made with</h2><p style="margin:0;color:#D8D8DE">{e(withs)}, with the number of releases together on the 4700 catalog.</p></div>' if withs else ""}
<div class="links"><h2>Listen and contact</h2><dl>{lk}</dl></div>
<div class="foot"><span class="lab">4700 Enterprises · Independent since 2017 · South Florida</span><span class="lab"><b>{e(C.SITE_URL.replace("https://", ""))}</b></span></div>
</div>
<script>
// shrink the text a little until everything fits on one page
(async () => {{ await document.fonts.ready; const pg = document.querySelector('.pg'); let fs = 9.4;
  while (pg.scrollHeight > pg.clientHeight + 1 && fs > 7.2) {{ fs -= .2; document.body.style.setProperty('--fs', fs + 'pt'); }}
  document.body.dataset.fit = pg.scrollHeight > pg.clientHeight + 1 ? 'no' : 'yes'; }})();
</script></body></html>'''


def main():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="kits-"))
    jobs = []
    for s in B.member_order():
        f = tmp / (s + ".html")
        f.write_text(kit_html(s), encoding="utf-8")
        jobs.append((str(f), str(tmp / B.kit_name(s))))
    lst = tmp / "jobs.txt"
    lst.write_text("\n".join(a + "\t" + b for a, b in jobs))
    env = dict(os.environ)
    subprocess.run(["node", str(SRC / "press_kits.mjs"), str(lst)], check=True, env=env)
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for _, pdf in jobs:
        shutil.copy(pdf, OUT / pathlib.Path(pdf).name)
    shutil.rmtree(tmp)
    print(f"wrote {len(jobs)} press kits to {OUT}")


if __name__ == "__main__":
    main()
