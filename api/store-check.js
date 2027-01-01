// GET /api/store-check  ->  what checkout still needs, as yes/no answers (never shows a key or a secret).
// Open it on the preview address after adding the settings in Vercel.
import { storeCatalog } from './_lib/store.js';
import { filesFor, filesPresent, fileLocation, allFiles } from './_lib/delivery.js';
import { findVariant } from './_lib/printful.js';
import { emailReady } from './_lib/email.js';
import { json } from './_lib/http.js';

export async function GET() {
  const env = process.env;
  const c = await storeCatalog();
  const key = env.STRIPE_SECRET_KEY || '';
  const report = {
    stripe_key: key.startsWith('sk_test_') || key.startsWith('rk_test_') ? 'test' : key.startsWith('sk_live_') || key.startsWith('rk_live_') ? 'live' : 'missing',
    stripe_webhook_secret: !!env.STRIPE_WEBHOOK_SECRET,
    download_secret: (env.DOWNLOAD_SECRET || '').length >= 24,
    blob_store: !!(env.BLOB_STORE_ID || env.BLOB_READ_WRITE_TOKEN),
    printful_token: !!env.PRINTFUL_API_TOKEN,
    printful_auto_submit: env.PRINTFUL_CONFIRM === '0' ? 'off' : 'live orders only (test orders stay drafts)',
    order_email: emailReady(),
    // where this check is running, and which setting names it can see (names only, never values),
    // so a setting saved for another environment or under a slightly different name shows up
    running_in: env.VERCEL_ENV || 'unknown',
    branch: env.VERCEL_GIT_COMMIT_REF || 'unknown',
    checkout_live: env.CHECKOUT_LIVE === '1',
    setting_names_seen: Object.keys(env).filter(k => /stripe|printful|download|checkout|blob|resend|email_from|ship_countries|site_url/i.test(k) && !/^VERCEL_/.test(k)).sort(),
    merch_from: c.merchFrom || 'content/merch',
    merch_items: Object.values(c.merch).map(m => m.title),
    catalog: { tiers: Object.keys(c.tiers), beats: Object.keys(c.beats).length, packs: Object.keys(c.packs).length, merch: Object.keys(c.merch).length },
  };
  if (report.blob_store) {
    try {
      const want = [
        ...Object.keys(c.beats).flatMap(code => filesFor({ kind: 'lease', code, tier: 'unlimited' }, c).map(f => f.name)),
        ...Object.keys(c.packs).map(p => `pack-${p}.zip`),
      ];
      const have = await filesPresent(want);
      report.files_missing = want.filter(n => !have[n]);
      report.files_in_store = await allFiles();
      // try the real download path for the first beat file, the way a buyer's link does
      const first = want.find(n => have[n]);
      if (!first) report.download_test = 'no buyer files in the store yet';
      else {
        try {
          const url = await fileLocation(first);
          const r = await fetch(url, { method: 'HEAD' });
          report.download_test = `${first}: ${r.ok ? 'ok' : r.status === 404 ? 'not in the store' : 'answered ' + r.status}`;
        } catch (e) { report.download_test = `${first}: signing failed (${e.message})`; }
      }
    } catch (e) { report.files_error = e.message; }
  }
  if (report.printful_token) {
    report.merch_not_in_printful = [];
    try {
      for (const m of Object.values(c.merch)) {
        for (const color of m.colors) for (const size of Object.keys(m.prices)) {
          if (!(await findVariant(m, color, size))) report.merch_not_in_printful.push(`${m.title} / ${color} / ${size}`);
        }
      }
    } catch (e) { report.printful_error = e.message; }
  }
  return json(report);
}
