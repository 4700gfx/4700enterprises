// The catalog checkout uses: beats, licenses and packs from the site's files, and merch from the
// Printful store when a Printful token is set (so every product added in Printful can be bought).
// Falls back to content/merch if Printful can't be reached or has no products.
import { loadCatalog } from './catalog.js';
import { printfulMerch } from './printful.js';

export async function storeCatalog() {
  const c = loadCatalog();
  if (!process.env.PRINTFUL_API_TOKEN || process.env.PRINTFUL_SYNC === '0') return c;
  try {
    const merch = await printfulMerch(c.merchRaw);
    if (Object.keys(merch).length) return { ...c, merch, merchFrom: 'printful' };
  } catch (e) {
    console.error('printful merch', e.message);
  }
  return c;
}
