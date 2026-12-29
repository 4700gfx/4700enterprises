// Round 12 (Dec 29, 2026): refinement layer. Loaded after site.js.
{
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];

  // photos fade in once their file has loaded (CSS hides them until .ld); never leave one hidden
  const mark = img => img.classList.add('ld');
  const watchImg = img => {
    if (img.dataset.ldw) return; img.dataset.ldw = 1;
    if (img.complete && img.naturalWidth) mark(img);
    else { img.addEventListener('load', () => mark(img), { once: true }); img.addEventListener('error', () => mark(img), { once: true }); }
  };
  const scanImgs = () => $$('.photo img').forEach(watchImg);
  scanImgs();
  setTimeout(() => $$('.photo img:not(.ld)').forEach(i => { if (i.complete) mark(i); }), 2500);
  // images added later (release sheet, product sheet, cart) get the same treatment
  if ('MutationObserver' in window) new MutationObserver(scanImgs).observe(document.body, { childList: true, subtree: true });

  // forms: mark fields that fail validation for screen readers, clear the mark once fixed
  $$('form').forEach(f => {
    f.addEventListener('invalid', e => { e.target.setAttribute('aria-invalid', 'true'); }, true);
    f.addEventListener('input', e => { if (e.target.validity?.valid) e.target.removeAttribute('aria-invalid'); });
  });

  // the closed cart sits off screen: keep keyboard and screen readers out of it until it opens
  const drawer = document.querySelector('.drawer');
  if (drawer && 'MutationObserver' in window) {
    const sync = () => { const o = drawer.classList.contains('open'); drawer.inert = !o; drawer.setAttribute('aria-hidden', String(!o)); if (o && !drawer.contains(document.activeElement)) drawer.querySelector('.x')?.focus(); };
    new MutationObserver(sync).observe(drawer, { attributes: true, attributeFilter: ['class'] }); sync();
  }
}
