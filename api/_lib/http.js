export const json = (data, status = 200, headers = {}) =>
  new Response(JSON.stringify(data), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', ...headers } });

// the site's own address: SITE_URL when set (the live domain), else the address this request came in on
export function originOf(request) {
  if (process.env.SITE_URL) return process.env.SITE_URL.replace(/\/$/, '');
  const u = new URL(request.url);
  const host = request.headers.get('x-forwarded-host') || request.headers.get('host') || u.host;
  const proto = request.headers.get('x-forwarded-proto') || u.protocol.replace(':', '') || 'https';
  return `${proto}://${host}`;
}

export const SUPPORT = () => process.env.SUPPORT_EMAIL || 'publishingfor4700@gmail.com';

// shipping countries Checkout offers for merch (Printful ships to more; add codes to SHIP_COUNTRIES, comma separated)
export const shipCountries = () => (process.env.SHIP_COUNTRIES || 'US').split(',').map(s => s.trim().toUpperCase()).filter(Boolean);
