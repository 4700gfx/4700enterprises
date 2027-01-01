// Order emails through Resend (resend.com, free tier). Needs RESEND_API_KEY and EMAIL_FROM,
// for example: 4700 Enterprises <orders@4700enterprises.net> (the domain must be verified in Resend).
// Without them no email goes out, and buyers still get their links on the order page and in Stripe's receipt.
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export const emailReady = () => !!(process.env.RESEND_API_KEY && process.env.EMAIL_FROM);

export function orderEmail({ orderNo, digital, merch, total, orderUrl, support }) {
  const money = c => '$' + (c / 100).toFixed(2);
  const dl = digital.map(d => `<tr><td style="padding:12px 0;border-bottom:1px solid #ddd"><b>${esc(d.name)}</b>${d.credit ? `<br><span style="color:#666">Credit: ${esc(d.credit)}</span>` : ''}<br>${d.files.map(f => `<a href="${esc(f.url)}" style="color:#4355D6">Download ${esc(f.label)}</a>`).join(' &nbsp;·&nbsp; ')}</td></tr>`).join('');
  const mh = merch.map(m => `<tr><td style="padding:8px 0;border-bottom:1px solid #ddd">${esc(m.name)} × ${m.quantity}</td></tr>`).join('');
  const html = `<div style="font-family:Arial,Helvetica,sans-serif;max-width:560px;margin:auto;color:#111">
<h1 style="font-size:22px">Thanks for your order</h1>
<p>Order ${esc(orderNo)} · Total ${money(total)} USD</p>
${digital.length ? `<h2 style="font-size:16px;margin-top:24px">Your downloads</h2><table style="width:100%;border-collapse:collapse">${dl}</table><p style="color:#666;font-size:13px">Links work for 30 days. Your order page has them too: <a href="${esc(orderUrl)}" style="color:#4355D6">view your order</a>.</p>` : ''}
${merch.length ? `<h2 style="font-size:16px;margin-top:24px">Merch</h2><table style="width:100%;border-collapse:collapse">${mh}</table><p style="color:#666;font-size:13px">Printed to order. You'll get tracking by email when it ships.</p>` : ''}
<p style="margin-top:24px;font-size:13px;color:#666">Questions or a missing file? Reply to this email or write to ${esc(support)} with your order number.</p>
<p style="font-size:13px;color:#666">4700 Enterprises · South Florida</p></div>`;
  const text = [`Thanks for your order. Order ${orderNo}, total ${money(total)} USD.`, '',
    ...digital.flatMap(d => [d.name, ...(d.credit ? [`Credit: ${d.credit}`] : []), ...d.files.map(f => `${f.label}: ${f.url}`), '']),
    ...(merch.length ? ['Merch (printed to order, tracking comes by email):', ...merch.map(m => `${m.name} x ${m.quantity}`), ''] : []),
    `Your order page: ${orderUrl}`, `Questions: ${support}`].join('\n');
  return { subject: `Your 4700 Enterprises order ${orderNo}`, html, text };
}

export async function sendEmail({ to, subject, html, text, replyTo }) {
  if (!emailReady()) return { skipped: true };
  const res = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${process.env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ from: process.env.EMAIL_FROM, to: [to], subject, html, text, reply_to: replyTo || undefined,
      bcc: process.env.ORDER_COPY_TO ? [process.env.ORDER_COPY_TO] : undefined }),
  });
  if (!res.ok) throw new Error(`Resend answered ${res.status}: ${await res.text()}`);
  return res.json();
}
