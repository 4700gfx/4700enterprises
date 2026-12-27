# 4700 Enterprises website (2027 relaunch)

Built Dec 25, 2026 from the approved copy doc (rev 176), the approved logo and design system v3. Dec 27: new chrome logo (Shekelton's upload), palette matched to it, new interactive sections, polish, and a Policies page.

- `dist/` is the finished static site: 8 pages + 404, no build step needed to host it. Upload the folder to any static host.
- `preview/index.html` is the same site in one file, for review in Claude (palette switcher at bottom left).
- Rebuild after any change: `python3 src/build.py` (or `python3 src/build.py holo` / `cinematic` to set the palette).
- Content: `src/content.py`. Styles: `src/site.css` + `src/palettes.css`. Behavior: `src/site.js`.

## Palette options
- chrome (picked by Shekelton Dec 25, matched to the new logo Dec 27): black to white chrome, with the logo disc's light as the accent: cyan #3FCFEF, blue #4355D6, violet #6757D5, pink #CE74BE, gold #F0CD51. Light mode uses the dark chrome logo and the blue as its accent.
- holo: chrome plus the iridescent sweep from the rev-2 mockup, used only as light.
- cinematic: warm black and bone with one muted gold, from the reference sites.

## Still placeholders
- Photos: artist, producer and founder photos and 4 covers (Baloww Pendergrass, Geechie's Laboratory, Right On Brother, Babe) are low-res crops from the Dec 15 site designs. Swap in the original files. Still missing: Earth Tones cover, Miik's photo, every other cover, sample pack art.
- Spotify / Apple Music / video links per release and per artist; label Spotify, Apple Music, Linktree; TikTok handle not found in the Dec 20 audit.
- Beat catalog (titles, producers, BPM, key, length, audio). The 6 beat rows are samples; play buttons show the player but there is no audio.
- Forms send nothing until a form endpoint is set (SITE_CONFIG.formEndpoint in each page).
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

## Still needed from Shekelton
1. The site's web address (domain), a support phone number and the address to show publicly (Policies page and Stripe).
2. Printful production time in days, and what Printful covers for misprints (Policies page), plus which cards the Stripe account accepts.
3. The beat catalog: titles, producers, BPM, key, length, preview audio and the files buyers download.
4. Original full-size photos, the Earth Tones cover, Miik's photo and the other release covers.
5. Streaming links per release and artist, label Spotify, Apple Music and Linktree links, and the TikTok handle.
6. Okay on the new copy (lanes, why 4700, section titles, page hooks, merch and policies wording).
7. Hosting and a staging repo; a form service account for the contact and project forms; Stripe for checkout.
8. Later: sharper Printful mockups; the hoodie's WooCommerce store shows a sync error in Printful.

## Last steps to go live
1. Repo: create a private GitHub repo for the site and connect it here, so changes can be pushed.
2. Host: connect the repo to a static host (Netlify, Cloudflare Pages or Vercel). Build command: python3 src/build.py. Publish folder: dist.
3. Forms: make a form endpoint (for example Formspree) and set SITE_CONFIG.formEndpoint in build.py.
4. Checkout: create Stripe Payment Links or Checkout for the leases and packs, with file delivery after payment, and set SITE_CONFIG.checkout. Merch orders need a small link from Stripe to Printful's order API (the active Printful store is a manual/API store).
5. Domain: add the domain at the host, update the DNS records where the domain is registered, and wait for HTTPS.
6. Stripe review: enter the live address, support phone and statement name in Stripe, then submit the website task (steps in the Stripe draft).
7. Test on a phone and a computer: every page, both versions, cart, forms and a Stripe test purchase.
8. Go/no-go on Dec 30, then switch the domain over and announce.
