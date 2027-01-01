// POST /api/checkout  { items: [...cart], ship: { country, state, zip } }  ->  { url } of a Stripe Checkout page
import { storeCatalog } from './_lib/store.js';
import { priceCart, CartError } from './_lib/pricing.js';
import { stripe } from './_lib/stripe.js';
import { variantsFor, shippingQuote } from './_lib/printful.js';
import { json, originOf, shipCountries } from './_lib/http.js';

export async function POST(request) {
  let body;
  try { body = await request.json(); } catch { return json({ error: 'Bad request.' }, 400); }
  const catalog = await storeCatalog();
  let cart;
  try { cart = priceCart(body.items, catalog); } catch (e) {
    if (e instanceof CartError) return json({ error: e.message }, 400);
    throw e;
  }
  if (cart.total < 50) return json({ error: 'Your cart total is too low to check out.' }, 400);
  const origin = originOf(request);

  const params = {
    mode: 'payment',
    success_url: `${origin}/order?session_id={CHECKOUT_SESSION_ID}`,
    cancel_url: `${origin}/${cart.hasMerch ? 'merch' : 'beats'}?checkout=cancelled`,
    billing_address_collection: 'auto',
    customer_creation: 'if_required',
    consent_collection: undefined,
    line_items: cart.lines.map(l => ({
      quantity: l.quantity,
      price_data: { currency: 'usd', unit_amount: l.amount, product_data: { name: l.name, description: l.description, metadata: l.meta } },
    })),
    metadata: { store: '4700', merch: cart.hasMerch ? '1' : '0', digital: cart.hasDigital ? '1' : '0', free_cents: String(cart.free) },
    payment_intent_data: { description: `4700 Enterprises order (${cart.lines.length} item${cart.lines.length > 1 ? 's' : ''})`, metadata: { store: '4700' } },
  };

  if (cart.hasMerch) {
    const ship = body.ship || {};
    const country = String(ship.country || 'US').toUpperCase();
    if (!shipCountries().includes(country)) return json({ error: 'We can only ship merch to the United States right now.' }, 400);
    if (!/^[A-Za-z0-9 -]{3,10}$/.test(String(ship.zip || ''))) return json({ error: 'Add your ZIP code so we can work out shipping.', need: 'ship' }, 400);
    if (country === 'US' && !/^[A-Z]{2}$/.test(String(ship.state || ''))) return json({ error: 'Pick your state so we can work out shipping.', need: 'ship' }, 400);
    const { found, missing } = await variantsFor(cart.lines, catalog);
    if (missing.length) return json({ error: `This item can't be ordered right now: ${missing.join(', ')}. Please email us and we'll sort it out.` }, 409);
    const quote = await shippingQuote(found, { country, state: ship.state, zip: ship.zip });
    if (!quote) return json({ error: 'Printful has no shipping to that address. Please check the ZIP code.' }, 409);
    params.shipping_address_collection = { allowed_countries: [country] };
    params.phone_number_collection = { enabled: true };
    params.shipping_options = [{ shipping_rate_data: {
      type: 'fixed_amount', display_name: 'Standard shipping (printed to order)',
      fixed_amount: { amount: quote.amount, currency: 'usd' },
      metadata: { printful_method: quote.id },
      delivery_estimate: quote.min && quote.max ? { minimum: { unit: 'business_day', value: quote.min + 2 }, maximum: { unit: 'business_day', value: quote.max + 5 } } : undefined,
    } }];
    params.metadata.ship_quote = `${country}-${ship.state || ''}-${ship.zip}`.slice(0, 40);
  }

  try {
    const s = await stripe('POST', '/checkout/sessions', params);
    return json({ url: s.url });
  } catch (e) {
    console.error('checkout', e.message, e.stripe?.code);
    return json({ error: 'Checkout couldn\'t start. Please try again in a minute.' }, 502);
  }
}

export function GET() { return json({ error: 'Use POST.' }, 405); }
