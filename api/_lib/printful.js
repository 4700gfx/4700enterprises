// Printful (API v1): find the store's product variant for each merch item, quote shipping, and send paid orders.
// Products are matched by name to the products in the Printful store the token belongs to.
// A merch file in content/merch can pin one with "printful_product": the Printful product id, or "@" + its external id.
const API = 'https://api.printful.com';
const norm = s => String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();

function token() {
  const t = process.env.PRINTFUL_API_TOKEN || '';
  if (!t) throw new Error('PRINTFUL_API_TOKEN is not set.');
  return t;
}

export async function printful(method, path, body) {
  const headers = { Authorization: `Bearer ${token()}`, 'Content-Type': 'application/json' };
  if (process.env.PRINTFUL_STORE_ID) headers['X-PF-Store-Id'] = process.env.PRINTFUL_STORE_ID;
  const res = await fetch(API + path, { method, headers, body: body ? JSON.stringify(body) : undefined });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err = new Error(data?.error?.message || data?.result || `Printful answered ${res.status}`);
    err.status = res.status; err.printful = data;
    throw err;
  }
  return data.result;
}

let products = null, productsAt = 0;
const details = new Map();
const TTL = 10 * 60 * 1000;
export function clearPrintfulCache() { products = null; details.clear(); }

async function storeProducts() {
  if (products && Date.now() - productsAt < TTL) return products;
  const all = [];
  for (let offset = 0; offset < 1000; offset += 100) {
    const page = await printful('GET', `/store/products?limit=100&offset=${offset}`);
    all.push(...page);
    if (page.length < 100) break;
  }
  products = all; productsAt = Date.now();
  return all;
}

async function productVariants(id) {
  const hit = details.get(id);
  if (hit && Date.now() - hit.at < TTL) return hit.v;
  const r = await printful('GET', `/store/products/${encodeURIComponent(id)}`);
  const v = r.sync_variants || [];
  details.set(id, { at: Date.now(), v });
  return v;
}

export async function findProduct(item) {
  if (item.printful) return item.printful;
  const list = await storeProducts();
  const want = norm(item.title);
  const exact = list.filter(p => norm(p.name) === want && !p.is_ignored);
  const p = exact[0] || list.find(p => norm(p.name).includes(want) && !p.is_ignored);
  return p ? String(p.id) : null;
}

// the Printful sync variant for one merch item, color and size, or null
export async function findVariant(item, color, size) {
  const pid = await findProduct(item);
  if (!pid) return null;
  const vs = (await productVariants(pid)).filter(v => !v.is_ignored);
  const c = norm(color), s = norm(size);
  return vs.find(v => { const [vc, vsz] = colorSize(v); return norm(vc) === c && norm(vsz) === s; }) || null;
}

// a variant's color and size; older variants only carry "Product / Color / Size" in the name.
// Same rule as variant_color_size in src/printful_sync.py, so the site and checkout agree.
export function colorSize(v) {
  if (v.color && v.size) return [v.color, v.size];
  const parts = String(v.name || '').split('/').map(x => x.trim());
  if (parts.length >= 3) return [parts[parts.length - 2], parts[parts.length - 1]];
  if (parts.length === 2) return [parts[1], 'One size'];
  return [v.color || 'Default', v.size || 'One size'];
}

const SIZE_ORDER = ['XXS', 'XS', 'S', 'M', 'L', 'XL', '2XL', 'XXL', '3XL', 'XXXL', '4XL', '5XL', '6XL', 'OS', 'One size'];
const sizeRank = s => (SIZE_ORDER.indexOf(s) < 0 ? 99 : SIZE_ORDER.indexOf(s));

// every product in the Printful store as checkout merch, the same way the site build lists them
// (src/printful_sync.py): content/merch entries matched by name keep their id and can hide a product.
export async function printfulMerch(overrides = []) {
  const byName = new Map(overrides.map(o => [norm(o.title), o]));
  const out = {};
  for (const p of await storeProducts()) {
    if (p.is_ignored) continue;
    const o = byName.get(norm(p.name)) || {};
    if (o.hidden) continue;
    const colors = [], prices = {};
    for (const v of (await productVariants(String(p.id))).filter(v => !v.is_ignored)) {
      const [c, s] = colorSize(v);
      if (!colors.includes(c)) colors.push(c);
      const cents = Math.round(parseFloat(v.retail_price || 0) * 100) || 0;
      prices[s] = Math.max(prices[s] || 0, cents);
    }
    const sizes = Object.keys(prices).filter(s => prices[s] > 0).sort((a, b) => sizeRank(a) - sizeRank(b) || a.localeCompare(b));
    if (!sizes.length) continue;
    const id = o.id || `PF-${p.id}`;
    out[id] = { id, title: p.name, category: o.category || '', colors, prices: Object.fromEntries(sizes.map(s => [s, prices[s]])), printful: String(p.id) };
  }
  return out;
}

// variants for every merch line, or a list of the ones that can't be found
export async function variantsFor(lines, catalog) {
  const found = [], missing = [];
  for (const l of lines.filter(l => l.kind === 'merch')) {
    const v = await findVariant(catalog.merch[l.meta.merch_id], l.meta.color, l.meta.size);
    if (v) found.push({ line: l, variant: v }); else missing.push(`${l.name} (${l.meta.color}, ${l.meta.size})`);
  }
  return { found, missing };
}

// cheapest rate Printful offers for these items to this address (cents), with its method id
export async function shippingQuote(found, ship) {
  const rates = await printful('POST', '/shipping/rates', {
    recipient: { country_code: ship.country, state_code: ship.state || undefined, zip: ship.zip || undefined },
    items: found.map(f => ({ variant_id: f.variant.variant_id, quantity: f.line.quantity })),
    currency: 'USD', locale: 'en_US',
  });
  if (!rates?.length) return null;
  const usd = rates.filter(r => (r.currency || 'USD') === 'USD');
  const best = usd.sort((a, b) => parseFloat(a.rate) - parseFloat(b.rate))[0];
  if (!best) return null;
  return { id: best.id, name: best.name, amount: Math.round(parseFloat(best.rate) * 100), min: best.minDeliveryDays, max: best.maxDeliveryDays };
}

// send a paid order to Printful. external_id makes it safe to run twice: Printful refuses a second order with the same id.
export async function createOrder({ externalId, recipient, found, shipping, confirm }) {
  const body = {
    external_id: externalId,
    shipping: shipping?.method || 'STANDARD',
    recipient,
    items: found.map(f => ({ sync_variant_id: f.variant.id, quantity: f.line.quantity, retail_price: (f.line.amount / 100).toFixed(2) })),
    retail_costs: shipping?.amount != null ? { shipping: (shipping.amount / 100).toFixed(2) } : undefined,
  };
  try {
    return await printful('POST', `/orders${confirm ? '?confirm=true' : ''}`, body);
  } catch (e) {
    if (e.status === 400 && /external.?id/i.test(e.message)) {
      return await printful('GET', `/orders/@${encodeURIComponent(externalId)}`);
    }
    throw e;
  }
}
