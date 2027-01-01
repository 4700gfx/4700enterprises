// POST /api/shipping  { items, ship: { country, state, zip } }  ->  { amount, name } so the cart can show shipping before checkout
import { storeCatalog } from './_lib/store.js';
import { priceCart, CartError } from './_lib/pricing.js';
import { variantsFor, shippingQuote } from './_lib/printful.js';
import { json, shipCountries } from './_lib/http.js';

export async function POST(request) {
  let body;
  try { body = await request.json(); } catch { return json({ error: 'Bad request.' }, 400); }
  const catalog = await storeCatalog();
  let cart;
  try { cart = priceCart((body.items || []).filter(i => i?.kind === 'merch'), catalog); } catch (e) {
    if (e instanceof CartError) return json({ error: e.message }, 400);
    throw e;
  }
  const ship = body.ship || {};
  const country = String(ship.country || 'US').toUpperCase();
  if (!shipCountries().includes(country)) return json({ error: 'We can only ship merch to the United States right now.' }, 400);
  try {
    const { found, missing } = await variantsFor(cart.lines, catalog);
    if (missing.length) return json({ error: `Can't be ordered right now: ${missing.join(', ')}.` }, 409);
    const q = await shippingQuote(found, { country, state: ship.state, zip: ship.zip });
    if (!q) return json({ error: 'No shipping to that address. Check the ZIP code.' }, 409);
    return json({ amount: q.amount, name: q.name, min: q.min, max: q.max });
  } catch (e) {
    console.error('shipping', e.message);
    return json({ error: 'Shipping couldn\'t be worked out just now. It will show at checkout.' }, 502);
  }
}
