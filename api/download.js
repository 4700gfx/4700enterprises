// GET /api/download?t=...  ->  redirect to one purchased file, after checking the link and that the order is still paid
import { readDownload, fileLocation } from './_lib/delivery.js';
import { getSession, isPaid, refunded } from './_lib/fulfill.js';
import { SUPPORT } from './_lib/http.js';

const page = (msg, status) => new Response(`<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Download</title><body style="font-family:Arial,sans-serif;background:#000;color:#eee;padding:40px;max-width:560px;margin:auto"><h1 style="font-size:20px">${msg}</h1><p>Email ${SUPPORT()} with your order number and we'll send working links.</p><p><a style="color:#3FCFEF" href="/">4700 Enterprises</a></p></body>`,
  { status, headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' } });

export async function GET(request) {
  const t = readDownload(new URL(request.url).searchParams.get('t'));
  if (!t) return page('This download link has expired or isn\'t valid.', 410);
  const s = await getSession(t.s);
  if (!s || !isPaid(s) || refunded(s)) return page('This order isn\'t available for download.', 403);
  try {
    const url = await fileLocation(t.f);
    return new Response(null, { status: 302, headers: { Location: url, 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer' } });
  } catch (e) {
    console.error('download', t.f, e.message);
    return page('That file isn\'t ready yet.', 503);
  }
}
