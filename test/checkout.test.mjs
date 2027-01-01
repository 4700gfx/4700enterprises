// Tests for the checkout functions, with Stripe, Printful, Resend and Vercel Blob faked. Run: npm test
import { test, before, beforeEach } from 'node:test';
import assert from 'node:assert/strict';
import { createHmac, createHash } from 'node:crypto';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const FIX = path.join(path.dirname(fileURLToPath(import.meta.url)), 'fixture');
process.chdir(FIX);
Object.assign(process.env, {
  STRIPE_SECRET_KEY: 'sk_test_fake', STRIPE_WEBHOOK_SECRET: 'whsec_fake', DOWNLOAD_SECRET: 'x'.repeat(32),
  PRINTFUL_API_TOKEN: 'pf_fake', RESEND_API_KEY: 're_fake', EMAIL_FROM: '4700 Enterprises <orders@4700enterprises.net>',
  BLOB_READ_WRITE_TOKEN: 'vercel_blob_rw_STORE1_secret', SITE_URL: 'https://shop.test',
});

const { loadCatalog } = await import('../api/_lib/catalog.js');
const { priceCart, CartError } = await import('../api/_lib/pricing.js');
const { formEncode, verifyStripeSignature } = await import('../api/_lib/stripe.js');
const { signDownload, readDownload } = await import('../api/_lib/delivery.js');
const { clearPrintfulCache } = await import('../api/_lib/printful.js');
const checkout = await import('../api/checkout.js');
const shipping = await import('../api/shipping.js');
const webhook = await import('../api/stripe-webhook.js');
const order = await import('../api/order.js');
const download = await import('../api/download.js');

// ---- fake services
let calls, sessions, piMeta, printfulOrders, emails;
const SYNC = {
  101: { id: 101, name: '4700 Enterprises Hoodie' },
  102: { id: 102, name: '4700 Enterprises Crew Shirt' },
  103: { id: 103, name: '4700 Dad Hat' }, // only in Printful, not in content/merch
};
const variants = pid => pid === '101'
  ? ['Black', 'Maroon'].flatMap((c, i) => ['S', 'M', 'L'].map((s, j) => ({ id: 1000 + i * 10 + j, variant_id: 5000 + i * 10 + j, name: `4700 Enterprises Hoodie / ${c} / ${s}`, color: c, size: s, retail_price: '47.95' })))
  : pid === '102' ? [{ id: 2001, variant_id: 6001, name: '4700 Enterprises Crew Shirt / Black / M', retail_price: '27.50' }] // old style: name only
  : [{ id: 3001, variant_id: 7001, name: '4700 Dad Hat / Khaki', retail_price: '24.00' }]; // no size at all
const ok = d => new Response(JSON.stringify(d), { status: 200, headers: { 'content-type': 'application/json' } });
const fail = (s, d) => new Response(JSON.stringify(d), { status: s, headers: { 'content-type': 'application/json' } });
const decodeForm = b => Object.fromEntries(new URLSearchParams(b));

globalThis.fetch = async (url, init = {}) => {
  const u = new URL(String(url)), m = init.method || 'GET';
  calls.push({ host: u.host, path: u.pathname, m, body: init.body });
  if (u.host === 'api.stripe.com') {
    if (m === 'POST' && u.pathname === '/v1/checkout/sessions') {
      const f = decodeForm(init.body);
      const id = 'cs_test_' + (Object.keys(sessions).length + 1);
      const lines = [];
      for (let i = 0; f[`line_items[${i}][quantity]`]; i++) {
        const meta = {};
        for (const [k, v] of Object.entries(f)) { const mm = k.match(new RegExp(`^line_items\\[${i}\\]\\[price_data\\]\\[product_data\\]\\[metadata\\]\\[(\\w+)\\]$`)); if (mm) meta[mm[1]] = v; }
        const unit = +f[`line_items[${i}][price_data][unit_amount]`], q = +f[`line_items[${i}][quantity]`];
        lines.push({ id: 'li_' + i, description: f[`line_items[${i}][price_data][product_data][name]`], quantity: q, amount_total: unit * q, price: { product: { metadata: meta } } });
      }
      const shipAmt = +(f['shipping_options[0][shipping_rate_data][fixed_amount][amount]'] || 0);
      sessions[id] = { form: f, lines, s: { id, object: 'checkout.session', status: 'open', payment_status: 'unpaid', metadata: { store: '4700' },
        amount_total: lines.reduce((a, l) => a + l.amount_total, 0) + shipAmt,
        shipping_cost: shipAmt ? { amount_total: shipAmt, shipping_rate: { metadata: { printful_method: f['shipping_options[0][shipping_rate_data][metadata][printful_method]'] } } } : null } };
      return ok({ id, url: 'https://checkout.stripe.com/c/pay/' + id });
    }
    let mm = u.pathname.match(/^\/v1\/checkout\/sessions\/([^/]+)(\/line_items)?$/);
    if (mm) {
      const rec = sessions[mm[1]];
      if (!rec) return fail(404, { error: { message: 'No such session' } });
      if (mm[2]) return ok({ data: rec.lines, has_more: false });
      return ok({ ...rec.s, payment_intent: rec.s.payment_intent ? { ...rec.s.payment_intent, metadata: { ...piMeta } } : null });
    }
    mm = u.pathname.match(/^\/v1\/payment_intents\/(\w+)$/);
    if (mm && m === 'POST') { for (const [k, v] of Object.entries(decodeForm(init.body))) piMeta[k.replace(/^metadata\[(\w+)\]$/, '$1')] = v; return ok({ id: mm[1] }); }
  }
  if (u.host === 'api.printful.com') {
    if (u.pathname === '/store/products') return ok({ result: Object.values(SYNC) });
    let mm = u.pathname.match(/^\/store\/products\/(\d+)$/);
    if (mm) return ok({ result: { sync_product: SYNC[mm[1]], sync_variants: variants(mm[1]) } });
    if (u.pathname === '/shipping/rates') {
      const b = JSON.parse(init.body);
      if (b.recipient.zip === '00000') return ok({ result: [] });
      return ok({ result: [{ id: 'STANDARD', name: 'Flat Rate', rate: '8.75', currency: 'USD', minDeliveryDays: 3, maxDeliveryDays: 5 }, { id: 'EXPRESS', name: 'Express', rate: '20.00', currency: 'USD' }] });
    }
    if (u.pathname === '/orders' && m === 'POST') {
      const b = JSON.parse(init.body);
      if (printfulOrders.some(o => o.body.external_id === b.external_id)) return fail(400, { error: { message: 'Order with this External ID already exists' } });
      const o = { id: 900 + printfulOrders.length, status: u.searchParams.get('confirm') ? 'pending' : 'draft', body: b };
      printfulOrders.push(o); return ok({ result: o });
    }
    mm = u.pathname.match(/^\/orders\/@(.+)$/);
    if (mm) return ok({ result: printfulOrders.find(o => o.body.external_id === decodeURIComponent(mm[1])) });
  }
  if (u.host === 'api.resend.com') { emails.push(JSON.parse(init.body)); return ok({ id: 'em_1' }); }
  if (u.host.endsWith('blob.vercel-storage.com') && u.pathname === '/links.json') return ok({ 'B-001-trackouts.zip': 'https://drive.example.com/trackouts' });
  if (u.host === 'vercel.com' && u.pathname === '/api/blob') return ok({ blobs: [{ pathname: 'beat-store/B-001.mp3' }, { pathname: 'B-001.wav' }], hasMore: false });
  throw new Error('unexpected fetch ' + url);
};

beforeEach(() => { calls = []; sessions = {}; piMeta = {}; printfulOrders = []; emails = []; clearPrintfulCache(); });

const post = (h, body, headers = {}) => h.POST(new Request('https://shop.test/api/x', { method: 'POST', headers: { 'content-type': 'application/json', ...headers }, body: typeof body === 'string' ? body : JSON.stringify(body) }));
const get = (h, qs) => h.GET(new Request('https://shop.test/api/x' + qs));
const pay = id => { const r = sessions[id]; r.s.status = 'complete'; r.s.payment_status = 'paid'; r.s.payment_intent = { id: 'pi_3Abc123Def456Ghi789Jkl0', latest_charge: { refunded: false } };
  r.s.customer_details = { email: 'buyer@example.com', name: 'Test Buyer', phone: '+13055550100' };
  r.s.shipping_details = { name: 'Test Buyer', address: { line1: '1 Main St', city: 'Miami', state: 'FL', country: 'US', postal_code: '33101' } }; };
const signed = (payload, secret = 'whsec_fake', t = Math.floor(Date.now() / 1000)) => `t=${t},v1=${createHmac('sha256', secret).update(`${t}.${payload}`).digest('hex')}`;

// ---- catalog and pricing
test('catalog reads tiers, live beats (CSV and content/beats), packs and merch', () => {
  const c = loadCatalog();
  assert.deepEqual(Object.keys(c.tiers), ['basic', 'premium', 'unlimited']);
  assert.equal(c.tiers.basic.price, 2999); assert.equal(c.tiers.premium.price, 4999); assert.equal(c.tiers.unlimited.price, 14999);
  assert.ok(c.beats['B-001'] && c.beats['B-002'] && c.beats['B-003']);
  assert.equal(c.beats['B-002'].title, 'Sunday, Again');
  assert.ok(!c.beats['B-004'], 'hidden beat is not for sale');
  const cmsCode = 'B-' + createHash('sha1').update('late-night').digest('hex').slice(0, 4).toUpperCase();
  assert.equal(c.beats[cmsCode].title, 'Late Night', 'same code the site gives a CMS beat');
  assert.equal(c.packs['south-florida-heat'].price, 2499);
  assert.equal(c.merch['PF-01'].prices['2XL'], 4995);
});

test('buy 2 get 1: the cheapest of each three leases is free, exclusives and packs are left out', () => {
  const c = loadCatalog();
  const r = priceCart([{ kind: 'lease', code: 'B-001', tier: 'unlimited' }, { kind: 'lease', code: 'B-002', tier: 'basic' }, { kind: 'lease', code: 'B-003', tier: 'premium' }, { kind: 'pack', pack: 'south-florida-heat' }], c);
  assert.equal(r.free, 2999);
  assert.equal(r.total, 14999 + 4999 + 2499);
  assert.equal(r.lines.find(l => l.meta.code === 'B-002').amount, 0);
  const two = priceCart([{ kind: 'lease', code: 'B-001', tier: 'basic' }, { kind: 'lease', code: 'B-002', tier: 'basic' }], c);
  assert.equal(two.free, 0);
  assert.throws(() => priceCart([{ kind: 'lease', code: 'B-001', tier: 'exclusive' }], c), CartError);
  assert.throws(() => priceCart([{ kind: 'lease', code: 'B-004', tier: 'basic' }], c), CartError);
  assert.throws(() => priceCart([{ kind: 'lease', code: 'B-001', tier: 'basic' }, { kind: 'lease', code: 'B-001', tier: 'basic' }], c), CartError);
  assert.throws(() => priceCart([{ kind: 'merch', id: 'PF-01', color: 'Pink', size: 'M' }], c), CartError);
  assert.throws(() => priceCart([{ kind: 'lease', code: 'B-001', tier: 'basic', price: 1 }].concat(Array(40).fill({ kind: 'pack', pack: 'x' })), c), CartError);
});

test('prices from the browser are ignored', () => {
  const r = priceCart([{ kind: 'lease', code: 'B-001', tier: 'basic', price: 1 }], loadCatalog());
  assert.equal(r.total, 2999);
});

test('Stripe form encoding and webhook signatures', () => {
  assert.equal(formEncode({ a: { b: [{ c: 1 }], d: 'x' } }).toString(), 'a%5Bb%5D%5B0%5D%5Bc%5D=1&a%5Bd%5D=x');
  assert.ok(verifyStripeSignature('{"x":1}', signed('{"x":1}'), 'whsec_fake'));
  assert.ok(!verifyStripeSignature('{"x":2}', signed('{"x":1}'), 'whsec_fake'));
  assert.ok(!verifyStripeSignature('{"x":1}', signed('{"x":1}', 'whsec_fake', 1000), 'whsec_fake'), 'old signature refused');
});

test('download links are signed and expire', () => {
  const t = signDownload('cs_test_1', 'B-001.mp3');
  assert.deepEqual({ s: readDownload(t).s, f: readDownload(t).f }, { s: 'cs_test_1', f: 'B-001.mp3' });
  assert.equal(readDownload(t.slice(0, -2) + 'AA'), null);
  assert.equal(readDownload(t, Date.now() + 31 * 86400e3), null);
});

// ---- the whole flow
test('beat order: checkout, webhook, email, order page and download', async () => {
  let res = await post(checkout, { items: [{ kind: 'lease', code: 'B-001', tier: 'premium' }, { kind: 'lease', code: 'B-002', tier: 'basic' }, { kind: 'lease', code: 'B-003', tier: 'basic' }] });
  assert.equal(res.status, 200);
  const { url } = await res.json();
  const id = url.split('/').pop();
  const f = sessions[id].form;
  assert.equal(f.mode, 'payment');
  assert.equal(f.success_url, 'https://shop.test/order?session_id={CHECKOUT_SESSION_ID}');
  assert.equal(f['line_items[2][price_data][unit_amount]'], '0', 'third lease is free');
  assert.ok(!f['shipping_address_collection[allowed_countries][0]'], 'no shipping for beats');

  // webhook before payment: nothing happens
  const ev = JSON.stringify({ type: 'checkout.session.completed', data: { object: { id } } });
  res = await post(webhook, ev, { 'stripe-signature': signed(ev) });
  assert.equal((await res.json()).waiting, 'unpaid');

  pay(id);
  res = await post(webhook, ev, { 'stripe-signature': 'bad' });
  assert.equal(res.status, 400, 'unsigned webhook refused');
  res = await post(webhook, ev, { 'stripe-signature': signed(ev) });
  assert.equal(res.status, 200);
  assert.equal(emails.length, 1);
  assert.equal(emails[0].to[0], 'buyer@example.com');
  assert.match(emails[0].text, /MP3: https:\/\/shop\.test\/api\/download\?t=/);
  assert.match(emails[0].text, /WAV: /);
  assert.equal(piMeta.emailed, '1');
  // Stripe sends the event again: no second email
  res = await post(webhook, ev, { 'stripe-signature': signed(ev) });
  assert.equal(emails.length, 1);

  res = await get(order, '?session_id=' + id);
  const o = await res.json();
  assert.equal(o.digital.length, 3);
  assert.equal(o.digital[0].files.length, 2, 'premium = MP3 + WAV');
  assert.match(o.digital[0].credit, /Prod\. by Blackmon Don/);

  // download: a links.json file goes straight there, others get a signed Blob URL (not reachable here, so 503)
  const tok = signDownload(id, 'B-001-trackouts.zip');
  res = await get(download, '?t=' + tok);
  assert.equal(res.status, 302);
  assert.equal(res.headers.get('location'), 'https://drive.example.com/trackouts');
  res = await get(download, '?t=garbage');
  assert.equal(res.status, 410);
  sessions[id].s.payment_intent.latest_charge.refunded = true;
  res = await get(download, '?t=' + tok);
  assert.equal(res.status, 403, 'refunded orders stop downloading');
});

test('merch order: shipping quote, checkout with Printful shipping, Printful draft order once', async () => {
  const items = [{ kind: 'merch', id: 'PF-01', color: 'Black', size: 'M', qty: 2 }, { kind: 'merch', id: 'PF-02', color: 'Black', size: 'M', qty: 1 }, { kind: 'pack', pack: 'sunday-sessions' }];
  let res = await post(checkout, { items });
  assert.equal(res.status, 400, 'ZIP needed for merch');
  res = await post(shipping, { items, ship: { country: 'US', state: 'FL', zip: '33101' } });
  assert.equal((await res.json()).amount, 875);
  res = await post(checkout, { items, ship: { country: 'US', state: 'FL', zip: '00000' } });
  assert.equal(res.status, 409);
  res = await post(checkout, { items, ship: { country: 'CA', state: 'ON', zip: 'M5V 1A1' } });
  assert.equal(res.status, 400, 'US only unless SHIP_COUNTRIES says more');
  res = await post(checkout, { items, ship: { country: 'US', state: 'FL', zip: '33101' } });
  assert.equal(res.status, 200);
  const id = (await res.json()).url.split('/').pop();
  const f = sessions[id].form;
  assert.equal(f['shipping_address_collection[allowed_countries][0]'], 'US');
  assert.equal(f['shipping_options[0][shipping_rate_data][fixed_amount][amount]'], '875');
  assert.equal(f['line_items[0][quantity]'], '2');
  assert.equal(f['line_items[0][price_data][unit_amount]'], '4795');

  pay(id);
  const ev = JSON.stringify({ type: 'checkout.session.completed', data: { object: { id } } });
  res = await post(webhook, ev, { 'stripe-signature': signed(ev) });
  const out = await res.json();
  assert.equal(res.status, 200, JSON.stringify(out));
  assert.equal(printfulOrders.length, 1);
  const po = printfulOrders[0];
  assert.equal(po.status, 'draft', 'test-mode orders stay drafts');
  assert.equal(po.body.external_id, 'pi_3Abc123Def456Ghi789Jkl0');
  assert.deepEqual(po.body.items.map(i => [i.sync_variant_id, i.quantity, i.retail_price]), [[1001, 2, '47.95'], [2001, 1, '27.50']]);
  assert.equal(po.body.recipient.zip, '33101');
  assert.equal(po.body.shipping, 'STANDARD');
  assert.equal(emails.length, 1, 'the pack still gets its email');
  // retry after a lost answer: Printful refuses the duplicate and the code reads the first order back
  piMeta = {};
  res = await post(webhook, ev, { 'stripe-signature': signed(ev) });
  assert.equal(res.status, 200);
  assert.equal(printfulOrders.length, 1, 'no second Printful order');
});

test('without the webhook, opening the order page sends the Printful order and the email once', async () => {
  const items = [{ kind: 'merch', id: 'PF-02', color: 'Black', size: 'M', qty: 1 }, { kind: 'lease', code: 'B-001', tier: 'basic' }];
  let res = await post(checkout, { items, ship: { country: 'US', state: 'FL', zip: '33101' } });
  const id = (await res.json()).url.split('/').pop();
  pay(id);
  res = await get(order, '?session_id=' + id);
  assert.equal(res.status, 200);
  assert.equal(printfulOrders.length, 1);
  assert.equal(emails.length, 1);
  assert.ok(piMeta.printful_order && piMeta.emailed === '1');
  res = await get(order, '?session_id=' + id); // reload
  const ev = JSON.stringify({ type: 'checkout.session.completed', data: { object: { id } } });
  await post(webhook, ev, { 'stripe-signature': signed(ev) }); // webhook arrives late
  assert.equal(printfulOrders.length, 1);
  assert.equal(emails.length, 1);
});

test('merch that is not in the Printful store stops checkout with a clear message', async () => {
  const res = await post(checkout, { items: [{ kind: 'merch', id: 'PF-01', color: 'Navy Blazer', size: 'M' }], ship: { country: 'US', state: 'FL', zip: '33101' } });
  assert.ok([400, 409].includes(res.status));
  assert.match((await res.json()).error, /Navy Blazer/);
});

test('merch comes from the Printful store: a product added only in Printful can be bought at its Printful price', async () => {
  const { storeCatalog } = await import('../api/_lib/store.js');
  const c = await storeCatalog();
  assert.equal(c.merchFrom, 'printful');
  assert.deepEqual(Object.keys(c.merch).sort(), ['PF-01', 'PF-02', 'PF-103']);
  assert.deepEqual(c.merch['PF-01'].colors, ['Black', 'Maroon'], 'colors are what Printful has, not the old list');
  assert.deepEqual(c.merch['PF-103'].prices, { 'One size': 2400 });
  let res = await post(checkout, { items: [{ kind: 'merch', id: 'PF-103', color: 'Khaki', size: 'One size', qty: 1 }], ship: { country: 'US', state: 'FL', zip: '33101' } });
  assert.equal(res.status, 200);
  const id = (await res.json()).url.split('/').pop();
  assert.equal(sessions[id].form['line_items[0][price_data][unit_amount]'], '2400');
  pay(id);
  res = await get(order, '?session_id=' + id);
  assert.equal(res.status, 200);
  assert.equal(printfulOrders.at(-1).body.items[0].sync_variant_id, 3001);
});

test('a live paid merch order is submitted to Printful for fulfillment right away', async () => {
  let res = await post(checkout, { items: [{ kind: 'merch', id: 'PF-02', color: 'Black', size: 'M', qty: 1 }], ship: { country: 'US', state: 'FL', zip: '33101' } });
  const id = (await res.json()).url.split('/').pop();
  pay(id); sessions[id].s.livemode = true;
  const ev = JSON.stringify({ type: 'checkout.session.completed', data: { object: { id } } });
  res = await post(webhook, ev, { 'stripe-signature': signed(ev) });
  assert.equal(res.status, 200);
  assert.equal(printfulOrders.at(-1).status, 'pending', 'confirmed, not a draft');
  assert.equal(calls.filter(c => c.host === 'api.printful.com' && c.path === '/orders' && c.m === 'POST').length, 1);
});
