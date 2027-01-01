// POST /api/stripe-webhook  (Stripe sends checkout.session.completed and checkout.session.async_payment_succeeded here)
import { verifyStripeSignature } from './_lib/stripe.js';
import { getSession, isPaid, fulfill } from './_lib/fulfill.js';
import { json, originOf } from './_lib/http.js';

export async function POST(request) {
  const raw = await request.text();
  if (!verifyStripeSignature(raw, request.headers.get('stripe-signature'), process.env.STRIPE_WEBHOOK_SECRET)) {
    return json({ error: 'Bad signature.' }, 400);
  }
  const event = JSON.parse(raw);
  if (!['checkout.session.completed', 'checkout.session.async_payment_succeeded'].includes(event.type)) return json({ ok: true, ignored: event.type });
  const session = await getSession(event.data?.object?.id);
  if (!session || session.metadata?.store !== '4700') return json({ ok: true, ignored: 'not a store order' });
  if (!isPaid(session)) return json({ ok: true, waiting: session.payment_status });
  try {
    const out = await fulfill(session, originOf(request));
    return json({ ok: true, ...out });
  } catch (e) {
    // a 500 makes Stripe send the event again later, so a Printful hiccup gets retried
    console.error('fulfill failed', session.id, e.message);
    return json({ error: 'Fulfillment failed, Stripe will retry.' }, 500);
  }
}
