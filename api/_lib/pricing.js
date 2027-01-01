// Turns a cart from the browser into priced lines, using only catalog prices.
// Buy 2 get 1: leases only (no exclusives, no packs). Sorted by price, the cheapest of each three is free,
// the same rule the cart drawer shows.
export class CartError extends Error {}

const MAX_LINES = 30, MAX_QTY = 10;

export function priceCart(items, catalog) {
  if (!Array.isArray(items) || !items.length) throw new CartError('Your cart is empty.');
  if (items.length > MAX_LINES) throw new CartError('That cart is too big for one order. Please split it up.');
  const lines = [];
  for (const it of items) {
    if (it?.kind === 'lease') {
      const beat = catalog.beats[it.code], tier = catalog.tiers[it.tier];
      if (!beat) throw new CartError(`A beat in your cart (${it.code || 'unknown'}) isn't on the store anymore. Remove it and try again.`);
      if (!tier) throw new CartError('Pick a lease type for each beat. Exclusives go through Make an offer.');
      lines.push({ kind: 'lease', name: `${beat.title} (${tier.name})`, description: `${beat.code} · Prod. by ${beat.producer || '4700 Enterprises'}`,
        amount: tier.price, quantity: 1, meta: { kind: 'lease', code: beat.code, tier: tier.key, producer: beat.producer || '' } });
    } else if (it?.kind === 'pack') {
      const p = catalog.packs[it.pack];
      if (!p) throw new CartError('A sample pack in your cart isn\'t on the store anymore. Remove it and try again.');
      lines.push({ kind: 'pack', name: p.title, description: 'Sample pack, instant download', amount: p.price, quantity: 1, meta: { kind: 'pack', pack: p.slug } });
    } else if (it?.kind === 'merch') {
      const m = catalog.merch[it.id];
      const qty = Math.floor(Number(it.qty || 1));
      if (!m) throw new CartError('An item in your cart isn\'t in the merch store anymore. Remove it and try again.');
      if (!m.colors.includes(it.color)) throw new CartError(`${m.title} doesn't come in ${it.color || 'that color'}.`);
      if (!(it.size in m.prices)) throw new CartError(`${m.title} doesn't come in size ${it.size || '?'}.`);
      if (!(qty >= 1 && qty <= MAX_QTY)) throw new CartError('Pick between 1 and 10 of each item.');
      const same = lines.find(l => l.kind === 'merch' && l.meta.merch_id === m.id && l.meta.color === it.color && l.meta.size === it.size);
      if (same) { same.quantity = Math.min(MAX_QTY, same.quantity + qty); continue; }
      lines.push({ kind: 'merch', name: m.title, description: `${it.color} · ${it.size} · Printed to order`, amount: m.prices[it.size], quantity: qty,
        meta: { kind: 'merch', merch_id: m.id, color: it.color, size: it.size } });
    } else {
      throw new CartError('Something in your cart can\'t be bought online. Remove it and try again.');
    }
  }
  // the same beat and license twice is a mistake, not a second copy
  const seen = new Set();
  for (const l of lines) {
    const k = l.kind === 'lease' ? `${l.meta.code}:${l.meta.tier}` : l.kind === 'pack' ? `pack:${l.meta.pack}` : null;
    if (!k) continue;
    if (seen.has(k)) throw new CartError(`${l.name} is in your cart twice. Remove one and try again.`);
    seen.add(k);
  }
  // buy 2 get 1
  const leases = lines.filter(l => l.kind === 'lease').sort((a, b) => b.amount - a.amount);
  let free = 0;
  leases.forEach((l, i) => {
    if (i % 3 === 2) { free += l.amount; l.full = l.amount; l.amount = 0; l.name += ' · Free with buy 2 get 1'; l.meta.free = '1'; }
  });
  const subtotal = lines.reduce((a, l) => a + (l.full ?? l.amount) * l.quantity, 0);
  return { lines, subtotal, free, total: subtotal - free, hasMerch: lines.some(l => l.kind === 'merch'), hasDigital: lines.some(l => l.kind !== 'merch') };
}
