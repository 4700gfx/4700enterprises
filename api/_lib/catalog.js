// The store catalog, read from the same files the site is built from (content/ and beats/beats.csv),
// so prices on the server always match the site and the Label OS dashboard keeps working.
// Prices here are the only ones checkout trusts. The cart in the browser only says what was picked.
import { createHash } from 'node:crypto';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOTS = [process.cwd(), path.resolve(HERE, '..', '..')];
const ROOT = ROOTS.find(r => existsSync(path.join(r, 'content'))) || ROOTS[0];

// The three lease tiers, in the order they appear in content/settings/beat-store.json.
// files: what the buyer downloads for that tier.
export const TIERS = [
  { key: 'basic', files: ['mp3'] },
  { key: 'premium', files: ['mp3', 'wav'] },
  { key: 'unlimited', files: ['mp3', 'wav', 'trackouts'] },
];
export const PACK_PRICE = 2499; // cents, the price shown on the site for every sample pack

export const FILE_LABEL = { mp3: 'MP3', wav: 'WAV', trackouts: 'Track outs (ZIP)', pack: 'Sample pack (ZIP)' };

const readJson = rel => {
  const p = path.join(ROOT, rel);
  return existsSync(p) ? JSON.parse(readFileSync(p, 'utf8')) : null;
};
const folder = rel => {
  const d = path.join(ROOT, rel);
  if (!existsSync(d)) return [];
  return readdirSync(d).filter(f => f.endsWith('.json')).sort()
    .map(f => ({ ...JSON.parse(readFileSync(path.join(d, f), 'utf8')), _file: f.replace(/\.json$/, '') }));
};
export const cents = s => Math.round(parseFloat(String(s).replace(/[^0-9.]/g, '')) * 100);
export const slug = s => String(s).toLowerCase().normalize('NFKD').replace(/[^\w\s-]/g, '').trim().replace(/[\s_]+/g, '-').replace(/-+/g, '-');

// small CSV reader (handles quoted fields with commas and doubled quotes)
export function parseCsv(text) {
  const rows = []; let row = [], f = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) {
      if (c === '"' && text[i + 1] === '"') { f += '"'; i++; }
      else if (c === '"') q = false;
      else f += c;
    } else if (c === '"') q = true;
    else if (c === ',') { row.push(f); f = ''; }
    else if (c === '\n' || c === '\r') { if (c === '\r' && text[i + 1] === '\n') i++; row.push(f); rows.push(row); row = []; f = ''; }
    else f += c;
  }
  if (f || row.length) { row.push(f); rows.push(row); }
  const [head, ...rest] = rows.filter(r => r.some(x => x.trim()));
  if (!head) return [];
  return rest.map(r => Object.fromEntries(head.map((h, i) => [h.trim(), (r[i] || '').trim()])));
}

const fromName = name => {
  const parts = String(name || '').replace(/\.[A-Za-z0-9]+$/, '').split(' - ').map(x => x.trim());
  return parts.length === 5 ? parts : ['', '', '', '', ''];
};

let cache = null;
export function loadCatalog({ fresh = false } = {}) {
  if (cache && !fresh) return cache;
  const store = readJson('content/settings/beat-store.json') || { licenses: [], packs: [] };
  const tiers = {};
  TIERS.forEach((t, i) => {
    const l = store.licenses[i];
    if (l && /\d/.test(l.price)) tiers[t.key] = { key: t.key, name: l.name, price: cents(l.price), text: l.text, files: t.files };
  });

  const beats = {};
  const csv = path.join(ROOT, 'beats', 'beats.csv');
  if (existsSync(csv)) {
    for (const r of parseCsv(readFileSync(csv, 'utf8'))) {
      if ((r.status || '').toLowerCase() !== 'live' || !r.code) continue;
      beats[r.code] = { code: r.code, title: r.title, producer: r.producer };
    }
  }
  for (const x of folder('content/beats')) {
    if ((x.status || 'live') !== 'live') continue;
    const [t, pr] = fromName(path.basename(String(x.preview || '')));
    // same short code the site gives a beat with no code (src/cms_content.py)
    const code = String(x.code || '').trim() || 'B-' + createHash('sha1').update(x._file).digest('hex').slice(0, 4).toUpperCase();
    if (!beats[code]) beats[code] = { code, title: x.title || t, producer: x.producer || pr };
  }

  const packs = {};
  for (const p of store.packs || []) {
    if (p.hidden || !p.on_sale) continue; // a pack is sold only once its file is ready
    const s = slug(p.title);
    packs[s] = { slug: s, title: p.title, price: p.price ? cents(p.price) : PACK_PRICE };
  }

  const merch = {};
  const merchRaw = folder('content/merch');
  for (const m of merchRaw) {
    if (m.hidden) continue;
    merch[m.id] = {
      id: m.id, title: m.title, category: m.category || '', colors: m.colors || [],
      prices: Object.fromEntries((m.sizes || []).map(s => [s.size, Math.round(parseFloat(s.price) * 100)])),
      printful: m.printful_product || '',
    };
  }
  cache = { tiers, beats, packs, merch, merchRaw };
  return cache;
}
