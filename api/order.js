// GET /api/order?session_id=cs_...  ->  the order page's data: downloads and merch for a paid order
import { getSession, isPaid, refunded, orderView } from './_lib/fulfill.js';
import { json, originOf, SUPPORT } from './_lib/http.js';

export async function GET(request) {
  const id = new URL(request.url).searchParams.get('session_id');
  const s = await getSession(id);
  if (!s) return json({ error: 'We couldn\'t find that order.' }, 404);
  if (!isPaid(s)) return json({ pending: true, message: 'Your payment is still processing. This page fills in once it clears.' }, 202);
  if (refunded(s)) return json({ error: `This order was refunded. Questions: ${SUPPORT()}` }, 410);
  const v = await orderView(s, originOf(request));
  return json({ orderNo: v.orderNo, email: v.email, total: v.total, digital: v.digital, merch: v.merch.map(m => ({ name: m.name, quantity: m.quantity })), support: SUPPORT() });
}
