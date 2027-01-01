# Checkout: beat store (Stripe) and merch (Printful)

Built Dec 27, 2026 on the `checkout` branch. Nothing here changes the live site until `CHECKOUT_LIVE=1` is set in Vercel.

## How it works
- **Cart** (src/site.js): leases keep the beat code and license, packs keep the pack, merch keeps product, color and size. With merch in the cart, the drawer asks for state and ZIP and shows Printful's shipping before checkout.
- **Checkout** (`POST /api/checkout`): prices everything again from the site's own files (content/settings/beat-store.json, beats/beats.csv, content/beats, content/merch), so a changed price in the browser does nothing. Buy 2 get 1: the cheapest of each three leases is free (shown as a $0 line in Stripe). Exclusives can't be bought online (Make an offer). Opens Stripe Checkout. For merch it gets Printful's cheapest rate for the address and sets it as the shipping price; Stripe collects the address (US only, see SHIP_COUNTRIES).
- **After payment** Stripe sends `checkout.session.completed` to `/api/stripe-webhook`:
  - beats and packs: an email with download links (if Resend is set up). The links also show on the order page Stripe sends the buyer to (`/order`), and work for 30 days. Each link checks the order is still paid and not refunded.
  - merch: an order in Printful. A paid live order is submitted for production and shipping right away, and Printful charges your Printful billing for it. A test-mode order stays a **draft**, which costs nothing. `PRINTFUL_CONFIRM=0` keeps live orders as drafts too. The Printful order id is the Stripe payment id, so a repeated event never makes a second order.
- **Files** live in a private Vercel Blob store, named by beat code: `B-001.mp3`, `B-001.wav`, `B-001-trackouts.zip`, and `pack-<pack-name>.zip` (for example `pack-south-florida-heat.zip`, `pack-4700-drum-vault-vol-1.zip`). Basic gets the MP3, Premium MP3 + WAV, Unlimited MP3 + WAV + track outs. Blob's free plan holds 1 GB. For big track outs, keep the file in Google Drive or Dropbox and add a file `links.json` to the same Blob store: `{ "B-001-trackouts.zip": "https://..." }`.
- **Store check**: open `/api/store-check` on the site. It answers yes/no for each setting (never shows a key), lists beat and pack files missing from Blob, and lists merch colors and sizes it can't find in Printful.

## Merch comes from Printful
With `PRINTFUL_API_TOKEN` set, every product in the Printful store shows on the Merch page, with Printful's colors, sizes, retail prices and mockups (src/printful_sync.py at build time, api/_lib/printful.js at checkout, same rules). After adding or changing a product in Printful, redeploy so the page picks it up. A file in content/merch with the same product name can set its order, tag, category or blank text, or hide it. Buyers always pay on this site; the paid order then goes to Printful: straight to production for live orders, as a draft for test orders.

## Settings in Vercel (Project > Settings > Environment Variables)
Add them for **Preview** first (test keys), and for **Production** only when going live (live keys).

| Name | What to put |
| --- | --- |
| `CHECKOUT_LIVE` | `1` (turns the Checkout button on) |
| `STRIPE_SECRET_KEY` | Stripe > Developers > API keys > Secret key. `sk_test_...` for Preview, `sk_live_...` for Production |
| `STRIPE_WEBHOOK_SECRET` | the signing secret (`whsec_...`) of the webhook endpoint below |
| `DOWNLOAD_SECRET` | any random string of 32+ characters (a password generator works). Keep it the same once orders exist, or old links stop working |
| `PRINTFUL_API_TOKEN` | Printful > Settings > Stores > (your API store) or developers.printful.com > Your tokens: a private token for the API store with orders and store products access |
| `PRINTFUL_CONFIRM` | leave empty: live orders go straight to production, test orders stay drafts. `0` keeps every order a draft |
| `RESEND_API_KEY`, `EMAIL_FROM` | optional: resend.com free account, domain 4700enterprises.net verified, from like `4700 Enterprises <orders@4700enterprises.net>` |
| `ORDER_COPY_TO` | optional: an address that gets a copy of each download email |
| `SHIP_COUNTRIES` | optional: `US` by default. Add codes like `US,CA,GB` to ship merch abroad |
| `SITE_URL` | optional: `https://4700enterprises.net` once the domain is live (used for links in emails) |

Vercel uses new settings only in deployments made after you save them, so redeploy the branch (Deployments, the newest `checkout` deployment, Redeploy) or push a change.

The Blob store: Project > Storage > Create > Blob > Private, connect it to this project (Vercel adds its own settings). Upload the buyer files there.

If the store check shows `running_in: preview` but `setting_names_seen` is empty, the settings are saved for Production only: edit each one, tick Preview, then redeploy the newest checkout build.

## Stripe webhook
The order page also sends the Printful order and the email when the buyer lands on it, so a test order works without the webhook. For the live store, add the webhook anyway, in case a buyer closes the page before it loads. On the live domain there's no Vercel login in the way, so the bypass secret below isn't needed there.

Stripe > Developers > Webhooks > Add endpoint (in test mode for testing):
- URL: `https://<your site address>/api/stripe-webhook`
- Events: `checkout.session.completed`, `checkout.session.async_payment_succeeded`
Copy its signing secret into `STRIPE_WEBHOOK_SECRET`. Preview addresses sit behind Vercel's login, which also stops Stripe: for the test, add a Protection Bypass for Automation secret (Settings > Deployment Protection) and use `https://<preview address>/api/stripe-webhook?x-vercel-protection-bypass=<that secret>` as the URL.

## Test order
1. Settings above in Preview, redeploy the `checkout` branch, open `/api/store-check` on the preview address.
2. Add a beat, a pack and a hoodie, enter a ZIP, check out with card 4242 4242 4242 4242, any future date, any CVC.
3. Check: the order page shows the download buttons and they download; the email arrives; Printful has a draft order with the right items and address (delete the draft after).
4. Going live: live keys and a live-mode webhook in Production, `CHECKOUT_LIVE=1`, merge `checkout` into `main`. Live charges need Stripe's website review to clear first.

## Tests
`npm test` runs the checkout tests with Stripe, Printful, Resend and Blob faked (test/checkout.test.mjs, fixture catalog in test/fixture/).
