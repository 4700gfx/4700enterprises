# 4700 Enterprises CMS

The site has an editor at **/admin** (for example `https://your-site.vercel.app/admin`). Shekelton and The Kidd can add and edit beats, releases, the roster, merch and the words on every page there, on a phone or a computer, without touching code.

It's [Sveltia CMS](https://sveltiacms.app/) (free, open source). It has no database or account of its own: when you press Save, it commits the change to this GitHub repo, and Vercel rebuilds the site in about a minute. Every change is in the repo history, so anything can be undone.

## What you can edit

| In the editor | What it changes | Stored in |
|---|---|---|
| Beats | Beat store rows, the featured beat, preview players | `content/beats/` (+ files in `beats/previews/`) |
| Releases | Releases page, home page carousels, cover wall | `content/releases/` |
| Roster | Artist and producer cards, bios, photos, Spotify and Apple Music links, release filters | `content/roster/` |
| Merch | Products, sizes and prices, colors, photos | `content/merch/` |
| Pages and settings | Contact email, socials, store details on the Policies page, home page words, page hooks, license tiers, sample packs, FAQ, services, contact reasons, 10-year story, press kit text, fact sheet, policies | `content/settings/` |

Photos and covers go in `src/photos/` (JPG, PNG or WebP). Beat previews go in `beats/previews/` (MP3, M4A or WAV).

## Signing in

Each editor needs a GitHub account with write access to `4700gfx/4700enterprises` (repo Settings > Collaborators > Add people, then they accept the email invite).

**Option A, works now: a GitHub token.**
1. On GitHub: Settings > Developer settings > Personal access tokens > Fine-grained tokens > Generate new token.
2. Repository access: Only select repositories > `4700gfx/4700enterprises`. Permissions: Contents > Read and write. Pick an expiry date.
3. Open /admin, choose Sign in with token, paste it. The browser remembers it until you sign out. Treat the token like a password.

**Option B, one-tap "Sign in with GitHub" (set up once):**
1. On GitHub: Settings > Developer settings > OAuth Apps > New OAuth App. Homepage URL: the site's address. Authorization callback URL: `https://<site address>/api/callback`.
2. Copy the Client ID, and generate a Client secret.
3. In Vercel: the project > Settings > Environment Variables. Add `GITHUB_CLIENT_ID` and `GITHUB_CLIENT_SECRET` (Production). If the site uses its own domain, also add `CMS_SITE_URL` = `https://<domain>` and use that domain in step 1.
4. Redeploy. /admin now shows Sign in with GitHub as well as the token option.

`api/auth.js` and `api/callback.js` are the two small Vercel functions behind option B. They only hand the GitHub sign-in back to the editor on this site.

## Adding beats

- **A few at a time:** Beats > New Beat. Upload the tagged preview, fill in title, producer, BPM, key and genre, Save. If the file is named `Title - Producer - BPM - Key - Genre.mp3`, any box you leave empty is filled from the name. Use Featured for the beat at the top of the store, and Status > Hidden to pull one.
- **A big batch:** the file-name script in the README (`beats/beats.csv`) still works, and the store shows beats from both places. A code used in the CSV wins over a CMS beat with the same code.
- Prices come from the license tiers (Pages and settings > Beat store), not per beat.
- Use tagged previews only. The files buyers download go with checkout, not here.

## Good to know

- Baloww, Biig Geech, Blackmon Don and Suppa are also built into parts of the home, roster and press pages, so the editor won't delete roster entries. Keep their web names (`baloww`, `biig-geech`, `blackmon-don`, `suppa`) as they are, and keep Blackmon Don and Suppa as producers 1 and 2.
- A new release appears first in its year. Change "Position within its year" to move it.
- If a save breaks the build (for example a photo file that's missing), Vercel keeps the last good version live and shows the error in its dashboard.
- Previews of other branches: a Vercel preview of a branch edits that branch, so you can try changes before they go to the main site.

## For developers

- `src/cms_content.py` reads `content/` and replaces the matching values in `src/content.py` (it's called from the end of content.py). Each part is only replaced when its JSON exists. `CMS_OFF=1` ignores `content/`.
- `src/cms_export.py` rewrites `content/` from content.py. It was run once to create content/. After the CMS goes live, edit those values in the CMS or in content/, not in content.py, or they'll be ignored.
- `admin/config.yml` defines the editor. `src/cms_admin.py` copies `admin/` into `dist/admin` after the build and sets the branch and sign-in options from the Vercel environment (`VERCEL_GIT_COMMIT_REF`, `VERCEL_PROJECT_PRODUCTION_URL`, `CMS_SITE_URL`, `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`, optional `CMS_ALLOWED_ORIGINS`).
- Local build with the editor: `python3 src/build.py --site-only && python3 src/cms_admin.py`, then serve `dist/`. In Chrome or Edge, the editor's "Work with Local Repository" edits your local clone directly.
- The config is checked against Sveltia's JSON schema (`@sveltia/cms` 5.25.0, `schema/sveltia-cms.json`). The script tag in `admin/index.html` is pinned to that version with an integrity hash.
- Agents and other tools can read the live catalog straight from `content/*.json` in this repo. Private release data (ISRC, UPC, splits, delivery dates) belongs in the Notion Releases and Beat pool databases from the agent plan, not here, since everything in this repo is public.
