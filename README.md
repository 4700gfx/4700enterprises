# 4700 Enterprises website (2027 relaunch)

Built Dec 25, 2026 from the approved copy doc (rev 176), the approved logo and design system v3. Dec 27: new chrome logo (Shekelton's upload), palette matched to it, new interactive sections, polish, and a Policies page.

- `dist/` is the finished static site: 8 pages + 404, no build step needed to host it. Upload the folder to any static host.
- `preview/index.html` is the same site in one file, for review in Claude (palette switcher at bottom left).
- Rebuild after any change: `python3 src/build.py` (or `python3 src/build.py holo` / `cinematic` to set the palette).
- Content: the catalog and page words are in `content/*.json` (for the Label OS dashboard to edit); `src/content.py` holds the rest and the defaults. Styles: `src/site.css` + `src/palettes.css`. Behavior: `src/site.js`.
- `content/schema.yml` lists the collections and fields (the Label OS dashboard reads it). `src/cms_content.py` reads content/ and replaces the matching values in content.py (list at its top). `src/cms_export.py` rewrites content/ from content.py.

## Palette options
- chrome (picked by Shekelton Dec 25, matched to the new logo Dec 27): black to white chrome, with the logo disc's light as the accent: cyan #3FCFEF, blue #4355D6, violet #6757D5, pink #CE74BE, gold #F0CD51. Light mode uses the dark chrome logo and the blue as its accent.
- holo: chrome plus the iridescent sweep from the rev-2 mockup, used only as light.
- cinematic: warm black and bone with one muted gold, from the reference sites.

## Still placeholders
- Photos: artist, producer and founder photos are low-res crops from the Dec 15 site designs. Swap in the original files. Still missing: Miik's photo and sample pack art.
- Covers: all 75 release covers are Spotify's artwork, captured from each artist's Spotify discography page on Dec 27 (src/photos/cover-*.jpg, 420px). Swap in the original artwork files for full quality.
- Links: every release links to its Spotify page, and every artist and producer to their Spotify artist page (content.py SPOTIFY_ALBUM, SPOTIFY_ARTIST, read Dec 27). Apple Music artist pages found for Baloww, Biig Geech and Suppa only; release cards link to the artist page, not the release. Still missing: Apple Music for Blackmon Don and the other producers, Cordial's video, label Spotify, Linktree; TikTok handle not confirmed.
- Beat catalog: the 6 beat rows are samples until beats/beats.csv has live rows (see Adding beats).
- Forms open the visitor's email app with their message to publishingfor4700@gmail.com. Set SITE_CONFIG.formEndpoint in build.py (for example Formspree) to send them straight to the inbox instead.
- Checkout: cart works (beats, packs, merch), Stripe Checkout not connected (SITE_CONFIG.checkout).
- Merch: the 3 products from the label's Printful account (read Dec 25, 2026): 4700 Enterprises Hoodie (Cotton Heritage M2580, Black/Maroon/Navy Blazer/Team Royal, $47.95 S-XL, $49.95 2XL, $51.95 3XL), 4700 Enterprises Crew Shirt (Cotton Heritage MC1086, Black/Carbon Grey/Charcoal Heather/White, $27.50 S-XL, $30 2XL, $32.50 3XL), 4700 Long Sleeve Shirt (Next Level 3601, Black, $25 S-XL, $27.50 2XL). Photos: Printful's black mockups for the crew and long sleeve (low-res, from the dashboard); every other color and the hoodie use drawn mockups (the hoodie has no mockup in Printful). Checkout and Printful order sync not connected. Merch copy is new and not yet approved.
- White version: switch in the header and phone menu (data-mode on html, saved per browser).
- Favicon is cropped from the approved logo's CD; a clean icon file would be better.
- Privacy page and full license terms page.
- Budget and timeline options on the project form are my picks, not from the copy doc.

## Dec 27 round
- Logo: src/assets/logo/ has the header mark and full lockup, each for dark and light backgrounds (WebP + PNG), cut from Shekelton's Dec 27 upload; icons and the share image come from the same file. Press kit downloads use full-size PNGs in src/assets/press-src/.
- New on home: hero line that cycles what we make, a disc you can drag to spin, "Pick your lane" (fan, artist, brand, press), "Why 4700" points that light up on scroll, new section titles. New copy is NOT in the approved copy doc and needs Shekelton's okay (src/content.py: ROTATE, LANES, WHY, HOME_COPY, HOOKS).
- Every page: a hook line under the title and jump chips to its sections; desktop gets a section rail on the right; phones get a bottom quick bar (Listen, Beats, Merch, Contact, Menu) that hides on scroll down.
- Bundle offer covers leases only (Shekelton, Dec 27: "Leases").
- Policies page (policies.html): delivery, digital refunds, merch returns, bundle offer, privacy, payments, contact. Terms approved Dec 27 in the Stripe task. Footer and cart link to it.

## Dec 27 polish round (live at https://4700enterprises-phi.vercel.app)

- Full logo, nothing cut off. Navbar pill with the logo's disc and star in each link, a moving lens, and Instagram and YouTube links (header on wide screens, phone menu and footer).
- Full-screen image heads on every page. Photos open and gain color on hover, tap or swipe, and the home head cycles on its own. Releases uses a drifting cover wall.
- Preloader with a spinning disc you can drag, then matched line, word and scramble text reveals.
- Approved v4 look: slanted chrome buttons, cut-corner cards, star glints, CD rings, holo strip.
- New copy approved Dec 27 ("Keep the copy"): home headline "Made in South Florida. Played everywhere.", the rotating "We make ..." line and the lead line, plus each page's head line.
- The artist and producer photos are black and white files, so hover shows a holo color wash. Color originals would let hover show their true color.
- TikTok stays out of the icons until the handle is confirmed.

## Still needed from Shekelton
1. Domain: 4700enterprises.net (confirmed Dec 27), set as SITE_URL in src/content.py for links, the sitemap and robots.txt. Connect it in Vercel (Settings > Domains). Phone (786) 475-3139 and address 7750 Okeechobee Blvd, West Palm Beach, FL 33411 are now on the Contact and Policies pages.
2. Done Dec 27: Printful produces most items in 2 to 5 business days and covers misprinted, damaged or defective items reported within 30 days of delivery; Stripe takes Visa, Mastercard, American Express and Discover (plus Diners, JCB and UnionPay) on US accounts. Policies page updated.
3. The beats: preview files named Title - Producer - BPM - Key - Genre (see Adding beats), plus the files buyers download.
4. Original full-size photos and cover art files, and Miik's photo.
5. Apple Music links for Blackmon Don and the producers, Cordial's video link, label Spotify and Linktree, and the TikTok handle.
6. Okay on the new copy (lanes, why 4700, section titles, page hooks, merch and policies wording).
7. Vercel import of the GitHub repo (see Last steps); a form service account for the contact and project forms; Stripe for checkout.
8. Later: sharper Printful mockups; the hoodie's WooCommerce store shows a sync error in Printful.

## Adding beats
1. Name each preview file Title - Producer - BPM - Key - Genre, for example `Midnight Run - Blackmon Don - 142 - F minor - Trap.mp3`. Use tagged previews here, never the files buyers pay for.
2. Put the files in beats/previews/ (or send the folder here and I'll do the rest).
3. Run `python3 src/beats_from_files.py`. Each file gets the next code (B-001, B-002 ...), is renamed to it, and gets a row in beats/beats.csv marked live.
4. Open beats/beats.csv in Google Sheets or Excel to fix anything, set featured to yes on the beat to put up top, or set status to hidden to pull a beat.
5. Rebuild and push. The store, filters, featured beat and player use the CSV, and the play buttons play the preview files. The sample rows disappear once one beat is live.
Prices come from the license tiers, so nothing per beat is needed for those. The download files for buyers go with checkout (Stripe step below).

## Last steps to go live
1. Repo: done Dec 27. The site is on main in github.com/4700gfx/4700enterprises (the repo is public; switch it to private in GitHub settings if you'd rather keep the code private, Vercel works either way).
2. Vercel: sign in at vercel.com with GitHub, choose Add New > Project, import 4700gfx/4700enterprises and press Deploy. vercel.json already sets the build (python3 src/build.py --site-only) and output folder (dist). You get a .vercel.app address, and every push to main redeploys.
3. Forms: done Dec 27. The signup, contact and project forms send to Shekelton's Formspree form (FORM_ENDPOINT in build.py).
4. Checkout: create Stripe Payment Links or Checkout for the leases and packs, with file delivery after payment, and set SITE_CONFIG.checkout. Merch orders need a small link from Stripe to Printful's order API (the active Printful store is a manual/API store).
5. Domain: add the domain at the host, update the DNS records where the domain is registered, and wait for HTTPS.
6. Stripe review: enter the live address, support phone and statement name in Stripe, then submit the website task (steps in the Stripe draft).
7. Test on a phone and a computer: every page, both versions, cart, forms and a Stripe test purchase.
8. Go/no-go on Dec 30, then switch the domain over and announce.

## Dec 28 launch QA (branch launch-qa)
- Footer Follow list shows only confirmed links (Instagram, YouTube); TikTok, Spotify, Apple Music and Linktree reappear once SOCIALS in src/content.py has the link marked True.
- Footer year follows the visitor's clock, so it reads 2026 at a Dec 30 launch and 2027 after Jan 1.
- Release pop-up no longer says "Tracklist and full credits to add."
- Home page has Organization structured data (name, logo, email, founding year, Instagram and YouTube) for search engines.
- Every page loads Vercel Web Analytics. It starts counting once Web Analytics is turned on in the Vercel project (Analytics tab > Enable); until then the script does nothing.
- Canonical links, the sitemap and the share image point to https://4700enterprises.net, so connect the domain in Vercel before sharing links.

## Member pages and press kits (Dec 29)
- Every artist and producer in content/roster/ gets a page at /<slug> (for example /baloww), built by page_member() in src/build.py: players, story, every release, who they make records with, and the press kit. Links to roster people (m.link("roster", slug)) now go to these pages.
- Players: the member's featured release on Spotify and Apple Music. Set "featured" on the roster entry to pick it (default: newest album or EP). The Apple Music player shows when that release has an "apple_music" album link in content/releases/; otherwise the second player is their popular tracks on Spotify.
- Press kits: python3 src/press_kits.py prints a one-page branded PDF per member into src/assets/press-kits/ (needs Node with playwright-core and Chromium; set CHROME to the browser's path). build.py copies them to dist/assets/press/kits/. Run it again after a bio, photo or release changes, then rebuild and commit the PDFs, since Vercel has no browser to print them.
