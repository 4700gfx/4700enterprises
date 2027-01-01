// 4700 Enterprises site behavior. Plain script, no build step.
// SITE_CONFIG (set in each page): formEndpoint (empty = forms send nothing yet), checkout (on when the site is built with CHECKOUT_LIVE=1, see CHECKOUT.md), email.
{
  const cfg = window.SITE_CONFIG || {};
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* storage off */ } },
  };
  const money = c => '$' + (c / 100).toFixed(2);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  // palette switcher (preview only)
  const pal = $('.pal');
  if (pal) {
    const setPal = p => {
      document.documentElement.dataset.palette = p;
      $$('button', pal).forEach(b => b.setAttribute('aria-pressed', b.dataset.p === p));
      store.set('4700-palette', p);
    };
    $$('button', pal).forEach(b => b.addEventListener('click', () => setPal(b.dataset.p)));
    setPal(store.get('4700-palette', document.documentElement.dataset.palette || 'chrome'));
  }

  // header and menu
  const top = $('.top'), nav = $('#mnav');
  let lastY = scrollY;
  const onScroll = () => {
    if (!top) return;
    const y = scrollY;
    top.classList.toggle('scrolled', y > 80);
    const h = document.documentElement.scrollHeight - innerHeight;
    top.style.setProperty('--sp', h > 0 ? Math.min(1, y / h) : 0);
    if (!nav?.classList.contains('open')) top.classList.toggle('hide', y > 160 && y > lastY + 2);
    if (y < lastY - 2) top.classList.remove('hide');
    lastY = y;
  };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  const btn = $('.menu-btn');
  if (btn && nav) {
    const setOpen = o => {
      nav.classList.toggle('open', o); nav.setAttribute('aria-hidden', String(!o)); nav.inert = !o;
      btn.setAttribute('aria-expanded', String(o)); document.body.style.overflow = o ? 'hidden' : '';
      if (o) $('.mnav-x', nav).focus(); else btn.focus({ preventScroll: true });
    };
    btn.addEventListener('click', () => setOpen(true));
    $('.mnav-x', nav).addEventListener('click', () => setOpen(false));
    nav.addEventListener('click', e => {
      if (e.target.closest('a')) {
        nav.classList.remove('open'); nav.setAttribute('aria-hidden', 'true'); nav.inert = true;
        btn.setAttribute('aria-expanded', 'false'); document.body.style.overflow = '';
      }
    });
    addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) setOpen(false); });
    matchMedia('(min-width: 1100px)').addEventListener('change', q => { if (q.matches && nav.classList.contains('open')) setOpen(false); });
  }

  // reveal on scroll, count-up numbers, timeline dots
  const countUp = el => {
    const end = +el.dataset.count, plain = el.dataset.plain === '1';
    if (reduce || plain) { el.textContent = end; return; }
    const t0 = performance.now(), dur = 1400;
    const tick = t => { const k = Math.min(1, (t - t0) / dur); el.textContent = Math.round(end * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  };
  const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => {
    for (const en of es) if (en.isIntersecting) {
      en.target.classList.add('in');
      if (en.target.dataset.count) countUp(en.target);
      io.unobserve(en.target);
    }
  }, { rootMargin: '0px 0px -8% 0px' }) : null;
  const watch = () => $$('.rv:not(.in), [data-count]:not(.in), .chapter:not(.in), .split:not(.in), .wipe:not(.in), .photo.reveal:not(.in)').forEach(el => io ? io.observe(el) : el.classList.add('in'));
  watch();
  window.__watch = watch;

  // CD follows the pointer a little
  const cd = $$('.cd').find(c => c.closest('section'));
  if (cd && !reduce) {
    const hero = cd.closest('section');
    hero.addEventListener('pointermove', e => {
      const r = hero.getBoundingClientRect();
      cd.style.setProperty('--px', ((e.clientX - r.left) / r.width - .5) * 24 + 'px');
      cd.style.setProperty('--py', ((e.clientY - r.top) / r.height - .5) * 18 + 'px');
    });
    hero.addEventListener('pointerleave', () => { cd.style.setProperty('--px', '0px'); cd.style.setProperty('--py', '0px'); });
  }

  // spotlight cards
  $$('.card.spot').forEach(c => c.addEventListener('pointermove', e => {
    const r = c.getBoundingClientRect();
    c.style.setProperty('--mx', e.clientX - r.left + 'px');
    c.style.setProperty('--my', e.clientY - r.top + 'px');
  }));

  // carousels
  $$('.car-wrap').forEach(w => {
    const car = $('.car', w), items = [...car.children], dots = $('.dots', w);
    if (dots) dots.innerHTML = items.map(() => '<i></i>').join('');
    const cur = () => { const mid = car.scrollLeft + car.clientWidth / 2; let best = 0, bd = 1e9; items.forEach((it, i) => { const d = Math.abs(it.offsetLeft + it.offsetWidth / 2 - mid); if (d < bd) { bd = d; best = i; } }); return best; };
    const mark = () => { const i = cur(); if (dots) [...dots.children].forEach((d, j) => d.classList.toggle('on', j === i)); };
    const go = d => { const i = Math.max(0, Math.min(items.length - 1, cur() + d)); car.scrollTo({ left: items[i].offsetLeft - (car.clientWidth - items[i].offsetWidth) / 2, behavior: reduce ? 'auto' : 'smooth' }); };
    $('[data-prev]', w)?.addEventListener('click', () => go(-1));
    $('[data-next]', w)?.addEventListener('click', () => go(1));
    car.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); } if (e.key === 'ArrowRight') { e.preventDefault(); go(1); } });
    car.addEventListener('scroll', () => requestAnimationFrame(mark), { passive: true });
    mark();
  });

  // filters: releases (artist chips, type, search) and beats (genre chips, search)
  $$('[data-filterable]').forEach(box => {
    const items = $$('[data-item]', box), chips = $$('.chip', box), q = $('input[type=search]', box), kind = $('select[data-kind]', box);
    const keySel = $('select[data-key]', box), bpmMax = $('input[data-bpm-max]', box), bpmOut = $('[data-bpm-out]', box);
    const yearSel = $('select[data-year]', box);
    const count = $('.count', box), empty = $('.empty', box);
    let who = 'all';
    const apply = () => {
      const term = (q?.value || '').trim().toLowerCase(), k = kind?.value || 'all';
      let n = 0;
      for (const it of items) {
        const key = keySel?.value || 'all', max = bpmMax ? +bpmMax.value : 1e9;
        const on = (who === 'all' || it.dataset.tags.split(' ').includes(who)) && (k === 'all' || it.dataset.kind === k) && (!term || it.dataset.text.includes(term))
          && (key === 'all' || it.dataset.key === key) && (!it.dataset.bpm || +it.dataset.bpm <= max)
          && (!yearSel || yearSel.value === 'all' || it.dataset.year === yearSel.value);
        it.hidden = !on; if (on) n++;
      }
      chips.forEach(c => c.setAttribute('aria-pressed', c.dataset.filter === who));
      if (count) count.textContent = n + (n === 1 ? ' result' : ' results') + (count.dataset.suffix || '');
      if (empty) empty.hidden = n > 0;
    };
    chips.forEach(c => c.addEventListener('click', () => { who = c.dataset.filter; apply(); }));
    q?.addEventListener('input', apply); kind?.addEventListener('change', apply); keySel?.addEventListener('change', apply); yearSel?.addEventListener('change', apply);
    bpmMax?.addEventListener('input', () => { if (bpmOut) bpmOut.textContent = bpmMax.value; apply(); });
    apply();
  });

  // cart: leases, sample packs and merch. Buy any two leases, get a third free (cheapest of each three).
  // Each item keeps what checkout needs (beat code and tier, pack, product, color and size). The server prices it all again.
  const cartBtn = $('.cart-btn'), drawer = $('.drawer'), shade = $('.shade');
  const packId = t => String(t).toLowerCase().normalize('NFKD').replace(/[^\w\s-]/g, '').trim().replace(/[\s_]+/g, '-').replace(/-+/g, '-');
  const valid = i => (i.kind === 'lease' && i.code && i.tier) || (i.kind === 'pack' && i.pack) || (i.kind === 'merch' && i.id && i.size && i.color);
  let cart = store.get('4700-cart', []).filter(valid);
  const ship = Object.assign({ country: 'US', state: '', zip: '' }, store.get('4700-ship', {}));
  let shipQuote = null, quoteKey = '';
  const hasMerch = () => cart.some(i => i.kind === 'merch');
  const totals = () => {
    const leases = cart.filter(i => i.kind === 'lease').map(i => i.price).sort((a, b) => b - a);
    const free = leases.filter((_, i) => i % 3 === 2).reduce((a, b) => a + b, 0);
    const sub = cart.reduce((a, i) => a + i.price, 0);
    const shipping = hasMerch() && shipQuote ? shipQuote.amount : 0;
    return { sub, free, shipping, total: sub - free + shipping };
  };
  const coMsg = (t, show = true) => { const m = drawer && $('[data-co-msg]', drawer); if (m) { m.textContent = t; m.hidden = !show; } };
  const renderCart = () => {
    if (!drawer) return;
    store.set('4700-cart', cart);
    const t = totals();
    $('ul', drawer).innerHTML = cart.length ? cart.map((i, n) => `<li><div>${esc(i.name)}<small>${esc(i.note)}</small></div><span>${money(i.price)}</span><button class="rm" type="button" data-rm="${n}" aria-label="Remove ${esc(i.name)}">×</button></li>`).join('') : '<li><div>Your cart is empty.<small>Pick a beat, a sample pack or some merch.</small></div></li>';
    $('[data-sub]', drawer).textContent = money(t.sub);
    $('[data-free]', drawer).textContent = '−' + money(t.free);
    const sb = $('[data-ship]', drawer), sr = $('[data-ship-row]', drawer);
    if (sb) sb.hidden = !hasMerch();
    if (sr) { sr.hidden = !hasMerch(); $('[data-ship-amt]', sr).textContent = shipQuote ? money(shipQuote.amount) : 'Add your ZIP'; }
    $('[data-total]', drawer).textContent = money(t.total);
    const leases = cart.filter(i => i.kind === 'lease').length;
    $('[data-hint]', drawer).textContent = leases % 3 === 2 ? 'Add one more lease and the cheapest of the three is free.' : 'Buy any two leases, get a third free.';
    if (cartBtn) { cartBtn.classList.toggle('on', cart.length > 0); $('b', cartBtn).textContent = cart.length; }
    $$('[data-open-cart] b').forEach(x => { x.textContent = '(' + cart.length + ')'; });
  };
  // merch shipping: the cart asks for state and ZIP, and Printful's rate shows before checkout
  const merchItems = () => {
    const out = [];
    for (const i of cart.filter(i => i.kind === 'merch')) {
      const same = out.find(o => o.id === i.id && o.color === i.color && o.size === i.size);
      if (same) same.qty++; else out.push({ kind: 'merch', id: i.id, color: i.color, size: i.size, qty: 1 });
    }
    return out;
  };
  const checkoutItems = () => [...cart.filter(i => i.kind !== 'merch').map(i => i.kind === 'lease' ? { kind: 'lease', code: i.code, tier: i.tier } : { kind: 'pack', pack: i.pack }), ...merchItems()];
  const shipReady = () => /^[A-Z]{2}$/.test(ship.state) && /^\d{5}(-\d{4})?$/.test(ship.zip);
  let quoteTimer = 0;
  const requote = () => {
    clearTimeout(quoteTimer);
    if (!cfg.checkout || !hasMerch() || !shipReady()) { shipQuote = null; renderCart(); return; }
    const key = JSON.stringify([merchItems(), ship]);
    if (key === quoteKey && shipQuote) return;
    quoteTimer = setTimeout(async () => {
      try {
        const r = await fetch('/api/shipping', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ items: merchItems(), ship }) });
        const d = await r.json();
        if (r.ok) { shipQuote = d; quoteKey = key; coMsg('', false); } else { shipQuote = null; coMsg(d.error || 'Shipping will show at checkout.'); }
      } catch (e) { shipQuote = null; }
      renderCart();
    }, 350);
  };
  if (drawer) {
    const st = $('[data-ship-state]', drawer), zp = $('[data-ship-zip]', drawer);
    if (st) st.value = ship.state;
    if (zp) zp.value = ship.zip;
    st?.addEventListener('change', () => { ship.state = st.value; store.set('4700-ship', ship); requote(); });
    zp?.addEventListener('input', () => { ship.zip = zp.value.trim(); store.set('4700-ship', ship); requote(); });
  }
  const openCart = o => { drawer?.classList.toggle('open', o); shade?.classList.toggle('open', o); if (o) { $('.x', drawer)?.focus(); requote(); } };
  cartBtn?.addEventListener('click', () => openCart(true));
  $$('[data-open-cart]').forEach(x => x.addEventListener('click', () => openCart(true)));
  shade?.addEventListener('click', () => openCart(false));
  drawer && $('.x', drawer).addEventListener('click', () => openCart(false));
  drawer?.addEventListener('click', e => { const b = e.target.closest('[data-rm]'); if (b) { cart.splice(+b.dataset.rm, 1); renderCart(); requote(); } });
  addEventListener('keydown', e => { if (e.key === 'Escape') openCart(false); });
  const checkout = $('[data-checkout]');
  checkout?.addEventListener('click', async () => {
    if (!cfg.checkout) { coMsg('Checkout opens here once Stripe is connected. Nothing is charged in this preview.'); return; }
    if (!cart.length) { coMsg('Your cart is empty.'); return; }
    if (hasMerch() && !shipReady()) { coMsg('Add your state and ZIP code so we can work out shipping.'); $('[data-ship-zip]', drawer)?.focus(); return; }
    checkout.disabled = true; const label = checkout.textContent; checkout.textContent = 'Opening checkout…'; coMsg('', false);
    try {
      const r = await fetch('/api/checkout', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ items: checkoutItems(), ship: hasMerch() ? ship : undefined }) });
      const d = await r.json().catch(() => ({}));
      if (r.ok && d.url) { location.href = d.url; return; }
      coMsg(d.error || 'Checkout couldn’t start. Please try again.');
    } catch (e) { coMsg('Checkout couldn’t start. Check your connection and try again.'); }
    checkout.disabled = false; checkout.textContent = label;
  });
  renderCart();
  window.__cart = {
    add(item) { cart.push(item); renderCart(); requote(); },
    open: () => openCart(true),
    clear() { cart = []; renderCart(); },
    has: (code, tier) => cart.some(i => i.kind === 'lease' && i.code === code && i.tier === tier),
  };
  if (new URLSearchParams(location.search).get('checkout') === 'cancelled') setTimeout(() => window.__toast && window.__toast('Checkout cancelled. Your cart is still here.'), 600);

  $$('[data-pack]').forEach(b => b.addEventListener('click', () => {
    const id = packId(b.dataset.pack);
    if (cart.some(i => i.kind === 'pack' && i.pack === id)) { openCart(true); return; }
    cart.push({ kind: 'pack', pack: id, name: b.dataset.pack, note: 'Sample pack', price: +(b.dataset.cents || 2499) });
    renderCart(); window.__toast && window.__toast('Added ' + b.dataset.pack); b.textContent = 'Added'; setTimeout(() => { b.textContent = 'Add to cart'; }, 1500);
  }));

  // order page: downloads and merch for a finished checkout
  const ord = $('[data-order]');
  if (ord) {
    const sid = new URLSearchParams(location.search).get('session_id');
    const show = h => { $('[data-order-body]', ord).innerHTML = h; };
    const load = async (tries = 0) => {
      if (!sid) { show('<p>No order to show. If you just paid, check your email for your links.</p>'); return; }
      try {
        const r = await fetch('/api/order?session_id=' + encodeURIComponent(sid));
        const d = await r.json();
        if (r.status === 202 && tries < 10) { show(`<p>${esc(d.message)}</p>`); setTimeout(() => load(tries + 1), 3000); return; }
        if (!r.ok) { show(`<p>${esc(d.error || d.message || 'We couldn’t load this order.')}</p>`); return; }
        window.__cart?.clear();
        const dl = d.digital.map(x => `<li><div><b>${esc(x.name)}</b>${x.credit ? `<small>Credit: ${esc(x.credit)}</small>` : ''}${x.terms ? `<small>${esc(x.terms)}</small>` : ''}</div><div class="dl">${x.files.map(f => `<a class="btn sm" href="${esc(f.url)}">Download ${esc(f.label)}</a>`).join('')}</div></li>`).join('');
        const mh = d.merch.map(x => `<li><div><b>${esc(x.name)}</b><small>× ${x.quantity} · printed to order, tracking comes by email</small></div></li>`).join('');
        show(`<p class="label">Order ${esc(d.orderNo)} · ${money(d.total)} USD</p>
${d.digital.length ? `<h2 class="h3">Your downloads</h2><ul class="order-list">${dl}</ul><p class="small mute">Links work for 30 days${d.email ? ' and we also sent them to ' + esc(d.email) : ''}.</p>` : ''}
${d.merch.length ? `<h2 class="h3">Merch</h2><ul class="order-list">${mh}</ul>` : ''}
<p class="small mute">Questions or a missing file? Email ${esc(d.support)} with your order number.</p>`);
      } catch (e) { show('<p>We couldn’t load this order. Refresh the page, or check your email for your links.</p>'); }
    };
    load();
  }

  // forms: email signup, project intake, contact
  for (const f of $$('form[data-form]')) {
    f.addEventListener('submit', async e => {
      e.preventDefault();
      if (!f.reportValidity()) return;
      const done = $('.done', f.parentElement);
      let sent = false;
      const sb = $('button[type="submit"], button:not([type])', f);
      if (cfg.formEndpoint) {
        sb?.setAttribute('aria-busy', 'true'); if (sb) sb.disabled = true;
        try { const r = await fetch(cfg.formEndpoint, { method: 'POST', headers: { Accept: 'application/json' }, body: new FormData(f) }); sent = r.ok; } catch (err) { sent = false; }
        sb?.removeAttribute('aria-busy'); if (sb) sb.disabled = false;
        if (!sent) { if (done) { done.textContent = 'Something went wrong. Please email ' + (cfg.email || 'us') + '.'; done.classList.add('show'); } return; }
      }
      if (!cfg.formEndpoint && cfg.email) {
        /* no form service yet: open the visitor's email app with the message to the label inbox */
        const kind = f.dataset.form, fd = new FormData(f), lines = [];
        fd.forEach((v, k) => { if (String(v).trim()) lines.push(k.charAt(0).toUpperCase() + k.slice(1) + ': ' + v); });
        const subj = kind === 'signup' ? 'Add me to the 4700 list' : kind === 'contact' ? 'Website message: ' + (fd.get('reason') || 'Contact') : 'New project from the website';
        location.href = 'mailto:' + cfg.email + '?subject=' + encodeURIComponent(subj) + '&body=' + encodeURIComponent(lines.join('\n'));
        if (done) { done.textContent = 'Your email app should open with this message to ' + cfg.email + '. Press send there and it reaches us.'; done.classList.add('show'); }
        f.classList.add('ok');
        return;
      }
      if (done) { done.classList.add('show'); const note = $('small', done); if (note) note.hidden = true; }
      f.classList.add('ok');
      f.reset();
    });
  }

  // copy buttons (press kit)
  $$('.copy[data-copy]').forEach(b => b.addEventListener('click', async () => {
    const text = $('#' + b.dataset.copy).textContent.trim();
    try { await navigator.clipboard.writeText(text); b.textContent = 'Copied'; } catch (err) { b.textContent = 'Select the text to copy'; }
    setTimeout(() => { b.textContent = 'Copy'; }, 2000);
  }));

  // about timeline progress line
  const tl = $('.timeline');
  if (tl) {
    const bar = $('.bar', tl);
    const upd = () => { const r = tl.getBoundingClientRect(); const p = Math.min(1, Math.max(0, (innerHeight * .6 - r.top) / r.height)); bar.style.setProperty('--p', p); };
    addEventListener('scroll', upd, { passive: true }); addEventListener('resize', upd); upd();
  }

  // single-file preview: one page at a time, routed on the hash (#page or #page--anchor)
  const pages = $$('[data-page]');
  if (pages.length > 1) {
    const show = () => {
      const [id, anchor] = (location.hash.slice(1) || 'home').split('--');
      let page = pages.find(p => p.dataset.page === id);
      if (!page) { if (location.hash && location.hash !== '#') return; page = pages[0]; }
      pages.forEach(p => { p.hidden = p !== page; });
      $$('[data-navlink]').forEach(a => { if (a.getAttribute('href') === '#' + page.dataset.page) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
      const target = anchor && document.getElementById(anchor);
      if (target) target.scrollIntoView(); else scrollTo(0, 0);
      watch();
      const tlx = $('.timeline', page); if (tlx) dispatchEvent(new Event('scroll'));
    };
    addEventListener('hashchange', show);
    show();
  }
}

// Round 2: release and beat sheets, toast, docked player, cursor follower, contact routes
{
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const money = c => '$' + (c / 100).toFixed(2);
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const open = d => { d.showModal ? d.showModal() : d.setAttribute('open', ''); };
  $$('dialog .x').forEach(x => x.addEventListener('click', () => x.closest('dialog').close()));
  $$('dialog').forEach(d => d.addEventListener('click', e => { if (e.target === d) d.close(); }));

  // toast
  const toast = $('.toast');
  let tt;
  window.__toast = msg => {
    if (!toast) return;
    $('[data-toast]', toast).textContent = msg;
    toast.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => toast.classList.remove('on'), 3000);
  };
  $('[data-view-cart]')?.addEventListener('click', () => { toast.classList.remove('on'); window.__cart?.open(); });

  // release sheet: opens from any release card
  const rs = $('#release');
  const openRelease = card => {
    if (!rs) return;
    const title = $('h3', card).textContent, meta = $('.meta', card).textContent.split(' · ');
    $('[data-r-title]', rs).textContent = title;
    $('[data-r-artist]', rs).textContent = meta[0];
    $('[data-r-credit]', rs).textContent = meta[0];
    $('[data-r-year]', rs).textContent = meta[1];
    $('[data-r-type]', rs).textContent = meta[2];
    $('[data-r-kind]', rs).textContent = meta[2] + ' · ' + meta[1];
    $('[data-r-crumb]', rs).textContent = 'Releases / ' + title;
    // listen buttons: the card's own links, so the sheet never shows a button that goes nowhere
    const lbox = $('[data-r-links]', rs);
    if (lbox) lbox.innerHTML = $$('.links a[href]', card).map((a, i) => `<a class="btn sm${i ? ' alt' : ''}" href="${a.getAttribute('href')}" target="_blank" rel="noopener"><span>${i ? '' : 'Listen on '}${a.textContent}</span></a>`).join('');
    const cov = $('[data-r-cover]', rs); cov.innerHTML = ''; cov.append($('.cover', card).firstElementChild.cloneNode(true));
    const who = card.dataset.tags.split(' ')[0];
    const seen = new Set([title]);
    const more = $$('.rel[data-tags]').filter(c => c.dataset.tags.split(' ')[0] === who && !seen.has($('h3', c).textContent) && seen.add($('h3', c).textContent)).slice(0, 4);
    const box = $('[data-r-more]', rs); box.innerHTML = '';
    more.forEach(c => { const n = c.cloneNode(true); n.classList.remove('rv', 'in'); n.hidden = false; box.append(n); });
    open(rs); rs.scrollTop = 0;
  };
  document.addEventListener('click', e => {
    const card = e.target.closest('.rel');
    if (card && !e.target.closest('a,button')) { if (card.closest('#release')) rs.close(); openRelease(card); }
  });
  document.addEventListener('keydown', e => { const card = e.target.closest?.('.rel'); if (card && e.key === 'Enter') openRelease(card); });

  // beat sheet: license picker with a running total
  const bs = $('#beat');
  let curBeat = null;
  const total = () => { const r = $('input[name=tier]:checked', bs); $('[data-b-total]', bs).textContent = money(+r.dataset.cents); };
  const openBeat = data => {
    if (!bs) return;
    curBeat = data;
    $('[data-b-title]', bs).textContent = data.t;
    $('[data-b-tag]', bs).textContent = data.code + ' · ' + data.g;
    $('[data-b-crumb]', bs).textContent = 'Beat store / ' + data.code;
    $('[data-b-bpm]', bs).textContent = data.bpm;
    $('[data-b-key]', bs).textContent = data.k;
    $('[data-b-style]', bs).textContent = data.g;
    $('[data-b-pr]', bs).textContent = data.pr;
    $('[data-b-len]', bs).textContent = data.ln;
    const p = $('[data-b-play]', bs); p.dataset.play = data.t; p.dataset.sub = data.code + ' · ' + data.bpm + ' BPM';
    total(); open(bs);
  };
  if (bs) {
    $$('input[name=tier]', bs).forEach(r => r.addEventListener('change', total));
    $('[data-b-add]', bs).addEventListener('click', () => {
      const r = $('input[name=tier]:checked', bs);
      const same = window.__cart?.has?.(curBeat.code, r.dataset.tier);
      if (!same) window.__cart?.add({ kind: 'lease', code: curBeat.code, tier: r.dataset.tier, name: curBeat.t, note: r.value, price: +r.dataset.cents });
      bs.close(); window.__toast(same ? curBeat.t + ' is already in your cart' : 'Added ' + curBeat.t);
    });
  }
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-open-beat]');
    if (b) { const holder = b.closest('[data-beat]'); if (holder) openBeat(JSON.parse(holder.dataset.beat)); }
  });

  // docked mini player (plays a beat's preview file when the build found one)
  const dock = $('.dock');
  let playing = null, t0 = 0, raf = 0, paused = false, elapsed = 0;
  const LEN = 30000;
  const markRows = () => $$('[data-play]').forEach(p => { const row = p.closest('.beat, .beat-hero'); if (row) row.classList.toggle('playing', !paused && p.dataset.play === playing); });
  const tick = () => { const p = Math.min(1, (elapsed + performance.now() - t0) / LEN); dock.style.setProperty('--p', p * 100 + '%'); $('.prog', dock).style.setProperty('--p', p * 100 + '%'); if (p < 1 && !paused) raf = requestAnimationFrame(tick); };
  // real previews: a play button with data-audio plays that file; without it the dock just shows progress
  const audio = new Audio(); audio.preload = 'none';
  let src = '';
  audio.addEventListener('timeupdate', () => { if (!audio.duration) return; const p = audio.currentTime / audio.duration; dock.style.setProperty('--p', p * 100 + '%'); $('.prog', dock).style.setProperty('--p', p * 100 + '%'); });
  audio.addEventListener('ended', () => pause());
  const play = (t, sub, file) => {
    if (!dock) return;
    if (playing === t && !paused) { pause(); return; }
    if (playing !== t) { elapsed = 0; src = file || ''; if (src) { audio.src = src; } else { audio.removeAttribute('src'); } }
    playing = t; paused = false; t0 = performance.now();
    if (src) { audio.play().catch(() => {}); }
    $('[data-dock-t]', dock).textContent = t; $('[data-dock-s]', dock).textContent = sub || '';
    dock.classList.add('on'); dock.classList.remove('paused'); document.body.classList.add('has-dock');
    cancelAnimationFrame(raf); if (!reduce && !src) tick(); markRows();
  };
  const pause = () => { paused = true; if (src) audio.pause(); elapsed += performance.now() - t0; dock.classList.add('paused'); cancelAnimationFrame(raf); markRows(); };
  document.addEventListener('click', e => { const p = e.target.closest('[data-play]'); if (p && !p.disabled) play(p.dataset.play, p.dataset.sub, p.dataset.audio); });
  $('[data-dock-toggle]', dock)?.addEventListener('click', () => paused ? play(playing, $('[data-dock-s]', dock).textContent) : pause());
  $('[data-dock-close]', dock)?.addEventListener('click', () => { pause(); playing = null; dock.classList.remove('on'); document.body.classList.remove('has-dock'); markRows(); });

  // cursor follower on release art
  const cur = $('.cursor-play');
  if (cur && matchMedia('(hover: hover)').matches && !reduce) {
    document.addEventListener('pointermove', e => {
      const over = e.target.closest?.('.rel .cover');
      cur.style.setProperty('--cx', e.clientX + 'px'); cur.style.setProperty('--cy', e.clientY + 'px');
      cur.classList.toggle('on', !!over && !document.querySelector('dialog[open]'));
    }, { passive: true });
  }

  // contact routes pick the reason in the form
  $$('[data-route]').forEach(r => r.addEventListener('click', () => {
    $$('[data-route]').forEach(x => x.setAttribute('aria-pressed', x === r));
    const sel = $('#ct-reason'); if (sel) { sel.value = r.dataset.route; sel.dispatchEvent(new Event('change', { bubbles: true })); }
    if (r.dataset.route === 'Projects' && location.hash.startsWith('#')) { /* projects still use this form, or the Services intake */ }
    $('#form')?.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth' });
  }));
  $$('a[data-top]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }); }));
}

// Round 3: text and image reveals, parallax, magnetic buttons, tilt (desktop), roster filter
{
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(hover: hover) and (min-width: 960px)').matches;
  if (!reduce) {
    $$('.sec .h1, .split-me').forEach(h => {
      if (h.classList.contains('split')) return;
      const words = h.textContent.trim().split(/\s+/);
      const full = h.textContent.trim().replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
      h.innerHTML = `<span class="vh">${full}</span>` + words.map((w, i) => `<span class="w" aria-hidden="true"><span style="--wi:${i}">${w.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]))}</span></span>`).join(' ');
      h.classList.add('split');
    });
    $$('.hero .display, .phead .display, .display.chrome').forEach(h => h.classList.add('wipe'));
    $$('.photo').forEach(ph => { if (!ph.closest('.rel, dialog, .row, .rs-cover')) ph.classList.add('reveal'); });
    window.__watch && window.__watch();
  }
  if (fine && !reduce) {
    // parallax on large photos
    const par = $$('.statement .photo, .artist .photo.main, .photo.wide, .feature .photo');
    const runPar = () => {
      for (const f of par) {
        if (!f.classList.contains('in') && f.classList.contains('reveal')) continue;
        const r = f.getBoundingClientRect();
        if (r.bottom < 0 || r.top > innerHeight) continue;
        const off = (r.top + r.height / 2 - innerHeight / 2) * -0.06;
        const img = f.querySelector('img'); if (img) img.style.transform = `translateY(${off.toFixed(1)}px) scale(1.12)`;
      }
    };
    addEventListener('scroll', () => requestAnimationFrame(runPar), { passive: true }); runPar();
    // magnetic buttons
    $$('.circle-btn, .acts .cta, .hero .btns .btn').forEach(b => {
      b.classList.add('magnetic');
      b.addEventListener('pointermove', e => { const r = b.getBoundingClientRect(); b.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * .12}px, ${(e.clientY - r.top - r.height / 2) * .16}px)`; });
      b.addEventListener('pointerleave', () => { b.style.transform = ''; });
    });
  }
  // roster page filter: all, artists, producers
  $$('[data-rfilter]').forEach(ch => ch.addEventListener('click', () => {
    const v = ch.dataset.rfilter;
    $$('[data-rfilter]').forEach(x => x.setAttribute('aria-pressed', x === ch));
    $$('.rgroup').forEach(g => { g.hidden = v !== 'all' && g.dataset.group !== v; });
    window.__watch && window.__watch();
  }));
}

// Round 4: black and white versions, merch product sheet
{
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const root = document.documentElement;
  const setMode = m => {
    root.dataset.mode = m;
    try { localStorage.setItem('4700-theme', m); } catch (e) { /* storage off */ }
    $$('[data-theme-toggle]').forEach(b => {
      const next = m === 'light' ? 'Black' : 'White';
      b.setAttribute('aria-label', 'Switch to the ' + next.toLowerCase() + ' version');
      const t = $('.tb-txt', b); if (t) t.textContent = b.classList.contains('big') ? next + ' version' : next;
    });
  };
  $$('[data-theme-toggle]').forEach(b => b.addEventListener('click', () => setMode(root.dataset.mode === 'light' ? 'dark' : 'light')));
  setMode(root.dataset.mode === 'light' ? 'light' : 'dark');

  // product sheet: color, size, quantity, price by size, add to cart
  const ps = $('#prod') || document.createElement('dialog');
  let cur = null, card = null, color = '', size = '', qty = 1;
  const unit = () => (cur.prices && cur.prices[size]) || cur.price;
  const draw = () => {
    const box = $('[data-p-img]', ps); if (!box || !card) return;
    const tpl = $$('template', card).find(t => t.dataset.c === color);
    box.innerHTML = tpl ? tpl.innerHTML : ($('.prod-img svg, .prod-img img', card)?.outerHTML || '');
    box.classList.toggle('has-photo', !!$('img', box));
  };
  const sync = () => {
    $('[data-p-color]', ps).textContent = '· ' + color;
    $$('[data-p-colors] button', ps).forEach(b => b.setAttribute('aria-pressed', b.dataset.c === color));
    $$('[data-p-sizes] button', ps).forEach(b => b.setAttribute('aria-pressed', b.dataset.s === size));
    $('[data-p-qty]', ps).textContent = qty;
    $('[data-p-price]', ps).textContent = '$' + (unit() / 100).toFixed(2) + (size ? ' · ' + size : '');
    $('[data-p-add]', ps).textContent = 'Add to cart · $' + (unit() * qty / 100).toFixed(2);
  };
  const openProd = c => {
    card = c; cur = JSON.parse(c.dataset.prod); color = cur.colors[0]; size = cur.sizes.includes('M') ? 'M' : (cur.sizes[0] || ''); qty = 1;
    $('[data-p-title]', ps).textContent = cur.t;
    $('[data-p-cat]', ps).textContent = cur.cat;
    $('[data-p-crumb]', ps).textContent = 'Merch / ' + cur.t;
    const hex = cur.hex || {};
    $('[data-p-colors]', ps).innerHTML = cur.colors.map(x => `<button type="button" data-c="${x}" style="background:${hex[x] || '#000'}" aria-label="${x}"></button>`).join('');
    $('[data-p-sizes]', ps).innerHTML = cur.sizes.map(x => `<button type="button" data-s="${x}">${x}</button>`).join('');
    $('[data-p-size-wrap]', ps).hidden = !cur.sizes.length;
    const bl = $('[data-p-blank]', ps); if (bl) bl.textContent = (cur.blank || '') + '. Printed to order.';
    const sn = $('[data-p-sizenote]', ps);
    if (sn && cur.prices) {
      const v = Object.entries(cur.prices), base = v[0][1];
      const up = v.filter(([, p]) => p > base).map(([s, p]) => s + ' $' + (p / 100).toFixed(2));
      sn.textContent = 'Sizes ' + v[0][0] + ' to ' + v[v.length - 1][0] + '. ' + (up.length ? 'Larger sizes cost a little more: ' + up.join(', ') + '.' : 'One price for every size.');
    }
    draw(); sync();
    ps.showModal ? ps.showModal() : ps.setAttribute('open', ''); ps.scrollTop = 0;
  };
  ps.addEventListener('click', e => {
    const c = e.target.closest('[data-c]'), s = e.target.closest('[data-s]'), q = e.target.closest('[data-q]');
    if (c) { color = c.dataset.c; draw(); sync(); }
    if (s) { size = s.dataset.s; sync(); }
    if (q) { qty = Math.max(1, Math.min(10, qty + +q.dataset.q)); sync(); }
  });
  $('[data-p-add]', ps)?.addEventListener('click', () => {
    for (let i = 0; i < qty; i++) window.__cart?.add({ kind: 'merch', id: cur.id, color, size, name: cur.t, note: [color, size].filter(Boolean).join(' · '), price: unit() });
    ps.close(); window.__toast && window.__toast('Added ' + cur.t);
  });
  document.addEventListener('click', e => { const card = e.target.closest('.prod'); if (card) openProd(card); });
  document.addEventListener('keydown', e => { const card = e.target.closest?.('.prod'); if (card && e.key === 'Enter') openProd(card); });
}

// Round 6 (Dec 27): lanes, rotator, spin the disc, "why" highlight, jump chips + section rail, quick bar, ripples
{
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const isPreview = $$('[data-page]').length > 1;
  const curPage = () => isPreview ? ($$('[data-page]').find(p => !p.hidden) || document.body) : document.body;
  const pageId = () => isPreview ? (curPage().dataset.page || 'home') : '';
  const hrefFor = id => isPreview ? '#' + pageId() + '--' + id : '#' + id;

  // menu button on the quick bar opens the full menu
  $$('[data-open-menu]').forEach(b => b.addEventListener('click', () => $('.menu-btn')?.click()));

  // lanes: tabs with arrow keys
  $$('.lanes').forEach(box => {
    const tabs = $$('[role="tab"]', box);
    const pick = (t, focus) => {
      tabs.forEach(x => { const on = x === t; x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1; const p = document.getElementById(x.getAttribute('aria-controls')); if (p) p.hidden = !on; });
      if (focus) t.focus();
      t.scrollIntoView?.({ block: 'nearest', inline: 'nearest', behavior: reduce ? 'auto' : 'smooth' });
    };
    tabs.forEach((t, i) => {
      t.addEventListener('click', () => pick(t));
      t.addEventListener('keydown', e => {
        const k = e.key; let j = -1;
        if (k === 'ArrowRight' || k === 'ArrowDown') j = (i + 1) % tabs.length;
        if (k === 'ArrowLeft' || k === 'ArrowUp') j = (i - 1 + tabs.length) % tabs.length;
        if (k === 'Home') j = 0; if (k === 'End') j = tabs.length - 1;
        if (j > -1) { e.preventDefault(); pick(tabs[j], true); }
      });
    });
    if (fine) box.addEventListener('pointermove', e => { const r = box.getBoundingClientRect(); box.style.setProperty('--lx', (e.clientX - r.right + r.width * .3) * .15 + 'px'); box.style.setProperty('--ly', (e.clientY - r.top) * .15 + 'px'); });
  });

  // hero rotator
  $$('[data-rot]').forEach(r => {
    const words = r.dataset.rot.split('|'); let i = 0;
    if (reduce || words.length < 2) return;
    setInterval(() => {
      if (document.hidden) return;
      const old = $('b', r); old.className = 'out';
      setTimeout(() => { i = (i + 1) % words.length; old.textContent = words[i]; old.className = 'in'; }, 320);
    }, 2400);
  });

  // spin the disc: drag to turn it, let go and it keeps spinning, then settles
  $$('[data-spin]').forEach(s => {
    let rot = 0, last = null, vel = 0, raf = 0, cx = 0, cy = 0;
    const set = () => s.style.setProperty('--rot', rot + 'deg');
    const ang = e => Math.atan2(e.clientY - cy, e.clientX - cx) * 180 / Math.PI;
    const coast = () => { vel *= .955; rot += vel; set(); if (Math.abs(vel) > .05) raf = requestAnimationFrame(coast); else s.classList.remove('thrown'); };
    s.addEventListener('pointerdown', e => {
      if (e.button > 0) return;
      const r = s.getBoundingClientRect(); cx = r.left + r.width / 2; cy = r.top + r.height / 2;
      cancelAnimationFrame(raf); last = ang(e); vel = 0; s.classList.add('dragging', 'used'); s.setPointerCapture?.(e.pointerId);
    });
    s.addEventListener('pointermove', e => {
      if (last === null) return;
      const a = ang(e); let d = a - last; if (d > 180) d -= 360; if (d < -180) d += 360;
      rot += d; vel = d; last = a; set();
    });
    const up = () => { if (last === null) return; last = null; s.classList.remove('dragging'); if (!reduce && Math.abs(vel) > .3) { s.classList.add('thrown'); vel = Math.max(-30, Math.min(30, vel)); raf = requestAnimationFrame(coast); } };
    s.addEventListener('pointerup', up); s.addEventListener('pointercancel', up);
  });

  // "why 4700" lights up one by one as it scrolls into the middle of the screen
  const whyIO = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(en => en.target.classList.toggle('on', en.isIntersecting)), { rootMargin: '-20% 0px -20% 0px' }) : null;
  $$('.why-i').forEach(el => whyIO ? whyIO.observe(el) : el.classList.add('on'));

  // jump chips (page heads) and the desktop rail, from the sections on the current page
  let spy = null;
  const build = () => {
    const page = curPage();
    const secs = $$('section[aria-labelledby]', page).filter(sec => !sec.classList.contains('phead')).map(sec => {
      const h = document.getElementById(sec.getAttribute('aria-labelledby'));
      if (!h || !page.contains(h)) return null;
      const label = sec.dataset.railLabel || (h.querySelector('.vh') || h).textContent.trim();
      return { sec, id: h.id, label };
    }).filter(Boolean);
    if (secs.some(s => s.sec.dataset.railLabel)) secs.splice(0, secs.length, ...secs.filter(s => s.sec.dataset.railLabel));
    const jump = $('[data-jump]', page);
    if (jump) jump.innerHTML = secs.length > 1 ? secs.map((s, i) => `<a href="${hrefFor(s.id)}" data-jump-to="${s.id}"><small>0${i + 1}</small>${s.label.replace(/[<>&]/g, '')}</a>`).join('') : '';
    const rail = $('[data-rail]');
    if (rail) rail.innerHTML = secs.length > 2 ? secs.map(s => `<a href="${hrefFor(s.id)}" data-jump-to="${s.id}" aria-label="${s.label.replace(/["<>&]/g, '')}"><span>${s.label.replace(/[<>&]/g, '')}</span><i></i></a>`).join('') : '';
    spy?.disconnect();
    if ('IntersectionObserver' in window && secs.length) {
      spy = new IntersectionObserver(es => es.forEach(en => {
        if (!en.isIntersecting) return;
        const id = secs.find(s => s.sec === en.target)?.id;
        $$('[data-jump-to]').forEach(a => a.classList.toggle('on', a.dataset.jumpTo === id));
      }), { rootMargin: '-45% 0px -50% 0px' });
      secs.forEach(s => spy.observe(s.sec));
    }
  };
  build();
  addEventListener('hashchange', () => setTimeout(build, 0));

  // smooth jump within the page (keeps the hash routing in the preview)
  document.addEventListener('click', e => {
    const a = e.target.closest('[data-jump-to]'); if (!a) return;
    const t = document.getElementById(a.dataset.jumpTo); if (!t) return;
    e.preventDefault();
    t.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
    if (!isPreview) history.replaceState(null, '', '#' + t.id);
  });

  // quick bar hides when you scroll down, comes back when you scroll up
  const qbar = $('.qbar');
  if (qbar) {
    let y0 = scrollY;
    addEventListener('scroll', () => { const y = scrollY; if (Math.abs(y - y0) < 8) return; qbar.classList.toggle('hide', y > y0 && y > 240); y0 = y; }, { passive: true });
    if (isPreview) addEventListener('hashchange', () => {
      const id = pageId();
      $$('a', qbar).forEach(a => a.getAttribute('href') === '#' + id ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
    });
  }

  // tap ripple
  if (!reduce) document.addEventListener('pointerdown', e => {
    const el = e.target.closest('.btn, .chip, .lane-tabs button, .qbar a, .qbar button, .jump a, .route');
    if (!el || el.disabled) return;
    const r = el.getBoundingClientRect();
    const s = document.createElement('span'); s.className = 'rip';
    s.style.left = (e.clientX - r.left) + 'px'; s.style.top = (e.clientY - r.top) + 'px';
    el.appendChild(s); setTimeout(() => s.remove(), 700);
  }, { passive: true });
}

// Round 8 (Dec 27): preloader, sliding nav lens, full-screen image panels, coordinated text reveals, touch color
{
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const touch = matchMedia('(hover: none)').matches;
  const root = document.documentElement;
  if ($('.pbar')) document.body.classList.add('has-pbar');

  // --- text helpers: words for leads, line numbers for split headings, decoding labels
  const esc = s => s.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
  $$('[data-words]').forEach(p => {
    if (p.dataset.wsplit) return;
    const t = p.textContent.trim(); p.dataset.wsplit = 1;
    // screen readers get the sentence once (hidden copy); the animated words are hidden from them
    p.innerHTML = `<span class="vh">${esc(t)}</span>` + t.split(/\s+/).map((w, i) => `<span class="wd" aria-hidden="true" style="--w:${i}">${esc(w)}</span>`).join(' ');
  });
  const lineIndex = () => $$('.split').forEach(h => {
    let top = null, li = -1;
    $$('.w', h).forEach(w => { const y = w.offsetTop; if (top === null || y > top + 4) { li++; top = y; } w.firstElementChild?.style.setProperty('--li', li); });
  });
  // labels and page hooks fade up (they used to scramble their letters, which was hard to read)
  const scramble = el => { el.classList.add('lit'); };

  // --- reveal orchestration: each hero plays its sequence once the preloader is gone; sections as they scroll in
  const goHero = hx => {
    if (!hx || hx.classList.contains('go')) return;
    hx.classList.add('go');
    $$('.hx-t', hx).forEach(t => t.classList.add('in'));
    setTimeout(() => $$('[data-words]', hx).forEach(p => p.classList.add('in')), 120);
    setTimeout(() => $$('[data-scramble]', hx).forEach(scramble), 350);
  };
  const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(en => {
    if (!en.isIntersecting) return;
    const t = en.target; io.unobserve(t);
    if (t.matches('.hx')) goHero(t);
    else if (t.matches('[data-words]')) t.classList.add('in');
    else if (t.matches('.sec .label')) scramble(t);
  }), { rootMargin: '0px 0px -10% 0px' }) : null;
  const watchText = () => {
    $$('[data-words]:not(.in)').forEach(p => { if (!p.closest('.hx')) io ? io.observe(p) : p.classList.add('in'); });
    $$('.sec .label').forEach(l => io ? io.observe(l) : l.classList.add('lit'));
  };
  const heroes = () => $$('.hx').filter(h => !h.closest('[hidden]'));
  const startHeroes = () => { root.classList.add('ready'); heroes().forEach(h => io ? io.observe(h) : goHero(h)); };

  // --- preloader: counts up with the page's images, the disc spins while you wait (drag it), then the curtain opens
  const pre = $('[data-pre]');
  const seen = (() => { try { return sessionStorage.getItem('4700-pre') === '1'; } catch (e) { return false; } })();
  const finishPre = () => {
    if (!pre || pre.classList.contains('out')) return;
    pre.classList.add('done', 'out');
    try { sessionStorage.setItem('4700-pre', '1'); } catch (e) {}
    setTimeout(startHeroes, 380);
    setTimeout(() => pre.classList.add('gone'), 950);
  };
  const isHome = /^\/(index(\.html)?)?$/.test(location.pathname) || $$('[data-page]').length > 1;
  if (!pre || reduce || seen || !isHome) { pre?.classList.add('done', 'gone'); try { sessionStorage.setItem('4700-pre', '1'); } catch (e) {} startHeroes(); }
  else {
    if (seen) pre.classList.add('quick');
    const n = $('[data-pre-n]', pre), bar = $('[data-pre-bar]', pre), disc = $('[data-pre-disc]', pre);
    const imgs = $$('img').filter(i => !i.closest('[hidden]') && i.loading !== 'lazy').slice(0, 4);
    let loaded = 0, shown = 0, t0 = performance.now();
    const minT = seen ? 0 : 600;
    imgs.forEach(i => { if (i.complete) loaded++; else { i.addEventListener('load', () => loaded++, { once: true }); i.addEventListener('error', () => loaded++, { once: true }); } });
    let auto = 0;
    const tick = t => {
      const real = imgs.length ? loaded / imgs.length : 1;
      const timeP = Math.min(1, (t - t0) / minT);
      const target = Math.min(real, timeP) * 100;
      shown += (target - shown) * .22;
      if (n) n.textContent = String(Math.round(shown)).padStart(2, '0');
      if (bar) bar.style.setProperty('--p', shown / 100);
      if (disc && !disc.classList.contains('dragging') && !disc.classList.contains('thrown')) { auto += 2.2 + (1 - shown / 100) * 3; disc.style.setProperty('--rot', auto + 'deg'); }
      if (shown > 97 || t - t0 > 1200) { if (n) n.textContent = '100'; setTimeout(finishPre, seen ? 0 : 140); return; }
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
    pre.addEventListener('dblclick', finishPre);
    addEventListener('keydown', e => { if (e.key === 'Escape') finishPre(); }, { once: true });
  }

  // --- nav: a lens slides to the link under the pointer, and rests on the current page
  $$('[data-navpill]').forEach(ul => {
    const ind = $('.nl-ind', ul); if (!ind) return;
    const moveTo = a => {
      if (!a) { ind.classList.remove('on'); return; }
      const r = a.getBoundingClientRect(), u = ul.getBoundingClientRect();
      ind.style.setProperty('--x', (r.left - u.left) + 'px'); ind.style.width = r.width + 'px'; ind.classList.add('on');
    };
    const cur = () => $('.nl[aria-current="page"]', ul);
    $$('.nl', ul).forEach(a => { a.addEventListener('pointerenter', () => moveTo(a)); a.addEventListener('focus', () => moveTo(a)); });
    ul.addEventListener('pointerleave', () => moveTo(cur()));
    const settle = () => { ind.style.transition = 'none'; moveTo(cur()); ind.offsetWidth; ind.style.transition = ''; };
    addEventListener('resize', settle); addEventListener('hashchange', () => setTimeout(() => moveTo(cur()), 30));
    document.fonts?.ready.then(settle); settle();
  });

  // --- full-screen panels: hover, focus or tap opens a panel in color; they also take turns on their own
  $$('[data-panels]').forEach(box => {
    const ps = $$('[data-panel]', box); if (ps.length < 2) return;
    const hx = box.closest('.hx'), dots = hx && $('[data-hx-dots]', hx);
    let i = 0, timer = 0, paused = false, t0 = performance.now();
    const DUR = 5200;
    if (dots) dots.innerHTML = ps.map((p, k) => `<button type="button" aria-label="Show ${esc(p.getAttribute('aria-label') || 'panel ' + (k + 1))}" aria-pressed="${k === 0}"></button>`).join('');
    const db = dots ? $$('button', dots) : [];
    const open = k => { i = k; ps.forEach((p, j) => p.classList.toggle('on', j === k)); db.forEach((d, j) => d.setAttribute('aria-pressed', j === k)); t0 = performance.now(); };
    ps.forEach((p, k) => {
      if (!touch) p.addEventListener('pointerenter', () => { paused = true; open(k); });
      p.addEventListener('focus', () => { paused = true; open(k); });
      p.addEventListener('click', e => { if (!p.classList.contains('on')) { e.preventDefault(); paused = true; open(k); } });
    });
    db.forEach((d, k) => d.addEventListener('click', () => { open(k); paused = false; }));
    box.addEventListener('pointerleave', () => { paused = false; t0 = performance.now(); });
    // swipe between panels on touch screens
    let sx = null;
    box.addEventListener('touchstart', e => { sx = e.touches[0].clientX; }, { passive: true });
    box.addEventListener('touchend', e => { if (sx === null) return; const dx = e.changedTouches[0].clientX - sx; sx = null; if (Math.abs(dx) > 40) { paused = true; open((i + (dx < 0 ? 1 : -1) + ps.length) % ps.length); setTimeout(() => { paused = false; t0 = performance.now(); }, 6000); } }, { passive: true });
    if (!reduce) {
      const loop = t => {
        const vis = !box.closest('[hidden]') && !document.hidden;
        if (vis && !paused) {
          const p = (t - t0) / DUR;
          if (db[i]) db[i].style.setProperty('--prog', Math.min(100, p * 100) + '%');
          if (p >= 1) open((i + 1) % ps.length);
        }
        timer = requestAnimationFrame(loop);
      };
      timer = requestAnimationFrame(loop);
    }
    // the open photo drifts with the pointer
    if (!touch && !reduce) box.addEventListener('pointermove', e => {
      const r = box.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
      const img = $('.hx-p.on img', box); if (img) { img.style.setProperty('--px', (-x * 18) + 'px'); img.style.setProperty('--py', (-y * 14) + 'px'); }
    });
  });

  // --- on touch screens, photos turn to color when they reach the middle of the screen
  if (touch && 'IntersectionObserver' in window) {
    const mid = new IntersectionObserver(es => es.forEach(en => en.target.classList.toggle('live', en.isIntersecting)), { rootMargin: '-35% 0px -35% 0px' });
    $$('.photo').forEach(p => mid.observe(p));
  }

  // --- after the fonts settle, number the lines of split headings so they rise line by line
  const relines = () => { lineIndex(); };
  document.fonts?.ready.then(relines); relines();
  let rz = 0; addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(relines, 200); });
  watchText();
  // preview: every page change replays its hero
  addEventListener('hashchange', () => setTimeout(() => { relines(); watchText(); if (root.classList.contains('ready')) heroes().forEach(h => io ? io.observe(h) : goHero(h)); }, 40));
}

/* round 9: What we do cards shrink and dim as the next one stacks over them */
(function () {
  var wrap = document.querySelector('[data-stack]');
  if (!wrap || !window.matchMedia || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var cards = Array.prototype.slice.call(wrap.querySelectorAll('[data-stk]'));
  var ticking = false;
  function update() {
    ticking = false;
    for (var i = 0; i < cards.length; i++) {
      var inner = cards[i].firstElementChild;
      if (!inner) continue;
      var next = cards[i + 1];
      var p = 0;
      if (next) {
        var a = cards[i].getBoundingClientRect(), b = next.getBoundingClientRect();
        var h = a.height || 1;
        p = Math.max(0, Math.min(1, 1 - (b.top - a.top) / h));
      }
      inner.style.setProperty('--s', (1 - 0.06 * p).toFixed(4));
      inner.style.setProperty('--b', (1 - 0.5 * p).toFixed(4));
      var r = cards[i].getBoundingClientRect();
      cards[i].classList.toggle('live', r.top < innerHeight * 0.6 && r.bottom > innerHeight * 0.3 && p < 0.5);
    }
  }
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(update); } }
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', onScroll);
  addEventListener('hashchange', function () { setTimeout(update, 60); });
  update();
})();

// the logo always goes home; on the home page it glides back to the top
(function () {
  const brand = document.querySelector('.brand');
  if (!brand) return;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const preview = document.querySelectorAll('[data-page]').length > 1;
  brand.addEventListener('click', e => {
    const onHome = preview ? ['', '#', '#home'].includes(location.hash.split('--')[0]) : /^\/(index(\.html)?)?$/.test(location.pathname);
    if (!onHome) {
      if (preview) { e.preventDefault(); location.hash = '#home'; }
      return;
    }
    e.preventDefault();
    if (preview && location.hash !== '#home') history.replaceState(null, '', '#home');
    else if (!preview && location.hash) history.replaceState(null, '', '/');
    scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
  });
})();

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
