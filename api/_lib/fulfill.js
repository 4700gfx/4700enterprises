// What a paid Checkout Session turns into: download links for beats and packs, and a Printful order for merch.
import { loadCatalog } from './catalog.js';
import { storeCatalog } from './store.js';
import { stripe, sessionLines } from './stripe.js';
import { filesFor, downloadUrl } from './delivery.js';
import { variantsFor, createOrder } from './printful.js';
import { orderEmail, sendEmail, emailReady } from './email.js';
import { SUPPORT } from './http.js';

export const isPaid = s => s && s.status === 'complete' && (s.payment_status === 'paid' || s.payment_status === 'no_payment_required');
export const orderNumber = s => '4700-' + String(s.payment_intent?.id || s.payment_intent || s.id).slice(-8).toUpperCase();

export async function getSession(id) {
  if (!/^cs_(test|live)_[A-Za-z0-9]+$/.test(String(id || ''))) return null;
  try {
    return await stripe('GET', `/checkout/sessions/${id}`, { expand: ['payment_intent.latest_charge', 'shipping_cost.shipping_rate'] });
  } catch (e) {
    if (e.status === 404) return null;
    throw e;
  }
}

export const refunded = s => !!(s.payment_intent?.latest_charge?.refunded);

// the order as the buyer sees it: digital items with their links, merch lines
export async function orderView(session, origin) {
  const catalog = loadCatalog();
  const lines = await sessionLines(session.id);
  const digital = [], merch = [];
  for (const l of lines) {
    if (l.meta.kind === 'lease' || l.meta.kind === 'pack') {
      digital.push({
        name: l.name,
        credit: l.meta.kind === 'lease' ? `Prod. by ${l.meta.producer || '4700 Enterprises'}` : '',
        terms: l.meta.kind === 'lease' ? catalog.tiers[l.meta.tier]?.text || '' : 'Royalty free for use in your own records.',
        files: filesFor(l.meta, catalog).map(f => ({ label: f.label, url: downloadUrl(origin, session.id, f.name) })),
      });
    } else if (l.meta.kind === 'merch') {
      merch.push({ name: l.name, quantity: l.quantity, meta: l.meta, amount: l.amount });
    }
  }
  return { orderNo: orderNumber(session), email: session.customer_details?.email || '', total: session.amount_total, digital, merch, lines };
}

// run once per paid session (the webhook calls it; Stripe may send the same event more than once)
export async function fulfill(session, origin) {
  const pi = session.payment_intent && typeof session.payment_intent === 'object' ? session.payment_intent : null;
  const done = pi?.metadata || {};
  const view = await orderView(session, origin);
  const out = { orderNo: view.orderNo };
  const mark = {};

  if (view.merch.length && !done.printful_order) {
    const catalog = await storeCatalog();
    const merchLines = view.lines.filter(l => l.meta.kind === 'merch').map(l => ({ kind: 'merch', meta: l.meta, quantity: l.quantity, amount: Math.round(l.amount / l.quantity), name: l.name }));
    const { found, missing } = await variantsFor(merchLines, catalog);
    if (missing.length) throw new Error('Printful variant not found for ' + missing.join(', '));
    const sh = session.shipping_details || session.collected_information?.shipping_details || {};
    const a = sh.address || {};
    const rate = session.shipping_cost?.shipping_rate;
    const order = await createOrder({
      externalId: String(pi?.id || session.id).slice(0, 32).replace(/[^A-Za-z0-9_-]/g, ''),
      recipient: { name: sh.name || session.customer_details?.name || '', address1: a.line1 || '', address2: a.line2 || undefined, city: a.city || '',
        state_code: a.state || undefined, country_code: a.country || 'US', zip: a.postal_code || '',
        email: session.customer_details?.email || undefined, phone: session.customer_details?.phone || undefined },
      found,
      shipping: { method: (typeof rate === 'object' && rate?.metadata?.printful_method) || 'STANDARD', amount: session.shipping_cost?.amount_total },
      // live paid orders go straight to production at Printful; test-mode orders stay drafts (no Printful charge).
      // PRINTFUL_CONFIRM=0 keeps live orders as drafts too.
      confirm: session.livemode === true && process.env.PRINTFUL_CONFIRM !== '0',
    });
    out.printful = { id: order?.id, status: order?.status };
    mark.printful_order = String(order?.id || 'sent');
  }

  if (view.digital.length && !done.emailed && session.customer_details?.email) {
    if (emailReady()) {
      const msg = orderEmail({ ...view, orderUrl: `${origin}/order?session_id=${session.id}`, support: SUPPORT() });
      await sendEmail({ to: session.customer_details.email, replyTo: SUPPORT(), ...msg });
      mark.emailed = '1';
      out.emailed = true;
    } else out.emailed = false;
  }

  if (pi && Object.keys(mark).length) {
    await stripe('POST', `/payment_intents/${pi.id}`, { metadata: { ...mark, order_no: view.orderNo } });
  }
  return out;
}
