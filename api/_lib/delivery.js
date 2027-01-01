// Download links for paid orders.
// Files live in a private Vercel Blob store connected to this project, named after the beat code:
//   B-001.mp3, B-001.wav, B-001-trackouts.zip, and pack-<pack-name>.zip for sample packs.
// A file too big for Blob can live elsewhere (Google Drive, Dropbox): put its link in links.json in the same store,
//   { "B-001-trackouts.zip": "https://..." }
// Buyers get /api/download?t=... links. Each one is signed for one file of one paid order and expires after 30 days;
// the download route checks the order is still paid (not refunded) before it hands over the file.
import { createHmac, timingSafeEqual } from 'node:crypto';
import { FILE_LABEL } from './catalog.js';

export const LINK_DAYS = 30;

export function filesFor(meta, catalog) {
  if (meta.kind === 'lease') {
    const tier = catalog.tiers[meta.tier];
    return (tier?.files || []).map(f => ({ key: f, label: FILE_LABEL[f], name: f === 'trackouts' ? `${meta.code}-trackouts.zip` : `${meta.code}.${f}` }));
  }
  if (meta.kind === 'pack') return [{ key: 'pack', label: FILE_LABEL.pack, name: `pack-${meta.pack}.zip` }];
  return [];
}

function secret() {
  const s = process.env.DOWNLOAD_SECRET || '';
  if (s.length < 24) throw new Error('DOWNLOAD_SECRET is missing or shorter than 24 characters.');
  return s;
}
const b64 = b => Buffer.from(b).toString('base64url');

export function signDownload(sessionId, file, now = Date.now()) {
  const body = b64(JSON.stringify({ s: sessionId, f: file, e: Math.floor(now / 1000) + LINK_DAYS * 86400 }));
  return body + '.' + b64(createHmac('sha256', secret()).update(body).digest());
}

export function readDownload(token, now = Date.now()) {
  const [body, sig] = String(token || '').split('.');
  if (!body || !sig) return null;
  const want = createHmac('sha256', secret()).update(body).digest();
  const got = Buffer.from(sig, 'base64url');
  if (got.length !== want.length || !timingSafeEqual(got, want)) return null;
  const v = JSON.parse(Buffer.from(body, 'base64url').toString());
  if (!v.s || !v.f || v.e * 1000 < now) return null;
  return v;
}

export const downloadUrl = (origin, sessionId, file) => `${origin}/api/download?t=${signDownload(sessionId, file)}`;

// where the browser should go for one file: a link from links.json, or a short-lived signed Blob URL
let links = null, linksAt = 0;
async function blob() { return import('@vercel/blob'); }

async function linkOverrides() {
  if (links && Date.now() - linksAt < 5 * 60 * 1000) return links;
  links = {};
  try {
    const { get } = await blob();
    const r = await get('links.json', { access: 'private' });
    if (r?.statusCode === 200) links = JSON.parse(await new Response(r.stream).text());
  } catch { /* no links.json */ }
  linksAt = Date.now();
  return links;
}

export async function fileLocation(name) {
  const ov = (await linkOverrides())[name];
  if (ov && /^https:\/\//.test(ov)) return ov;
  const { issueSignedToken, presignUrl } = await blob();
  const until = Date.now() + 15 * 60 * 1000;
  const tok = await issueSignedToken({ pathname: name, operations: ['get'], validUntil: until });
  const { presignedUrl } = await presignUrl(tok, { operation: 'get', pathname: name, access: 'private', validUntil: until });
  return presignedUrl;
}

// which of these file names are in the store (for the store check page)
export async function filesPresent(names) {
  const { list } = await blob();
  const have = new Set(Object.keys(await linkOverrides()));
  let cursor;
  do {
    const r = await list({ cursor, limit: 1000 });
    r.blobs.forEach(b => have.add(b.pathname));
    cursor = r.hasMore ? r.cursor : null;
  } while (cursor);
  return Object.fromEntries(names.map(n => [n, have.has(n)]));
}

// every file in the store (names and sizes only), for the store check page
export async function allFiles() {
  const { list } = await blob();
  const out = [];
  let cursor;
  do {
    const r = await list({ cursor, limit: 1000 });
    r.blobs.forEach(b => out.push(`${b.pathname} (${(b.size / 1048576).toFixed(1)} MB)`));
    cursor = r.hasMore ? r.cursor : null;
  } while (cursor);
  return out.sort();
}
