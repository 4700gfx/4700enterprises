// GET /api/order?session_id=cs_...  ->  the order page's data: downloads and merch for a paid order.
// Opening the order page also runs fulfillment (email, Printful) if the Stripe webhook hasn't yet.
// The webhook stays the main path, for buyers who close the tab before the page loads;
// fulfill() is safe to run twice (it marks the payment when done, and Printful refuses a repeat order id).
import { getSession, isPaid, refunded, orderView, fulfill } from './_lib/fulfill.js';
import { json, originOf, SUPPORT } from './_lib/http.js';

export async function GET(request) {
  const id = new URL(request.url).searchParams.get('session_id');
  const s = await getSession(id);
  if (!s) return json({ error: 'We couldn\'t find that order.' }, 404);
  if (!isPaid(s)) return json({ pending: true, message: 'Your payment is still processing. This page fills in once it clears.' }, 202);
  if (refunded(s)) return json({ error: `This order was refunded. Questions: ${SUPPORT()}` }, 410);
  const origin = originOf(request);
  if (s.metadata?.store === '4700') {
    try { await fulfill(s, origin); } catch (e) { console.error('fulfill from order page', s.id, e.message); }
  }
  const v = await orderView(s, origin);
  return json({ orderNo: v.orderNo, email: v.email, total: v.total, digital: v.digital, merch: v.merch.map(m => ({ name: m.name, quantity: m.quantity })), support: SUPPORT() });
}
