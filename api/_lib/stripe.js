// A small Stripe client over fetch (no SDK), plus webhook signature checks.
import { createHmac, timingSafeEqual } from 'node:crypto';

const API = 'https://api.stripe.com/v1';
const VERSION = '2024-06-20';

// Stripe's form encoding: a[b][0][c]=v
export function formEncode(obj, prefix = '', out = new URLSearchParams()) {
  for (const [k, v] of Object.entries(obj)) {
    if (v === undefined || v === null) continue;
    const key = prefix ? `${prefix}[${k}]` : k;
    if (Array.isArray(v)) v.forEach((x, i) => (typeof x === 'object' ? formEncode(x, `${key}[${i}]`, out) : out.append(`${key}[${i}]`, String(x))));
    else if (typeof v === 'object') formEncode(v, key, out);
    else out.append(key, String(v));
  }
  return out;
}

export function stripeKey() {
  const k = process.env.STRIPE_SECRET_KEY || '';
  if (!/^(sk|rk)_(test|live)_/.test(k)) throw new Error('STRIPE_SECRET_KEY is missing or not a Stripe secret key.');
  return k;
}

export async function stripe(method, path, params) {
  const url = new URL(API + path);
  const init = { method, headers: { Authorization: `Bearer ${stripeKey()}`, 'Stripe-Version': VERSION } };
  if (params && method === 'GET') formEncode(params).forEach((v, k) => url.searchParams.append(k, v));
  else if (params) { init.body = formEncode(params).toString(); init.headers['Content-Type'] = 'application/x-www-form-urlencoded'; }
  const res = await fetch(url, init);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err = new Error(data?.error?.message || `Stripe answered ${res.status}`);
    err.status = res.status; err.stripe = data?.error;
    throw err;
  }
  return data;
}

// https://docs.stripe.com/webhooks#verify-manually
export function verifyStripeSignature(raw, header, secret, toleranceSec = 300, now = Date.now()) {
  if (!secret) throw new Error('STRIPE_WEBHOOK_SECRET is not set.');
  const parts = {};
  const sigs = [];
  for (const p of String(header || '').split(',')) {
    const [k, v] = p.split('=');
    if (k === 't') parts.t = v;
    if (k === 'v1') sigs.push(v);
  }
  if (!parts.t || !sigs.length) return false;
  if (Math.abs(now / 1000 - Number(parts.t)) > toleranceSec) return false;
  const expected = createHmac('sha256', secret).update(`${parts.t}.${raw}`).digest();
  return sigs.some(s => {
    const b = Buffer.from(s, 'hex');
    return b.length === expected.length && timingSafeEqual(b, expected);
  });
}

// line items of a finished session, with the product metadata the checkout set
export async function sessionLines(id) {
  const out = [];
  let after;
  do {
    const page = await stripe('GET', `/checkout/sessions/${encodeURIComponent(id)}/line_items`, { limit: 100, starting_after: after, expand: ['data.price.product'] });
    out.push(...page.data);
    after = page.has_more ? page.data[page.data.length - 1].id : null;
  } while (after);
  return out.map(li => ({ name: li.description, quantity: li.quantity, amount: li.amount_total, meta: li.price?.product?.metadata || {} }));
}
