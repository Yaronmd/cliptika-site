/* Cliptika site: compact section menu for phones. Closes on selection, Escape or a tap outside. */
(() => {
  const L = window.CLIPTIKA_L || ((t) => t);   // i18n.js
  const btn = document.querySelector('[data-menu]'), nav = btn && document.getElementById(btn.getAttribute('aria-controls'));
  if (!btn || !nav) return;
  const set = (open, focusBtn) => {
    btn.setAttribute('aria-expanded', String(open)); nav.hidden = !open;
    btn.setAttribute('aria-label', open ? L('Close menu') : L('Open menu'));
    if (!open && focusBtn) btn.focus();
  };
  btn.addEventListener('click', () => set(nav.hidden));
  nav.addEventListener('click', (e) => { if (e.target.closest('a')) set(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !nav.hidden) set(false, true); });
  document.addEventListener('click', (e) => { if (!nav.hidden && !nav.contains(e.target) && !btn.contains(e.target)) set(false); });
  matchMedia('(max-width: 760px)').addEventListener('change', (m) => { if (!m.matches) set(false); });
})();

/* Launch offer: the build bakes in the offer while it runs (tools/distribution.py); this switches to the regular price
   at the exact instant the offer and its Polar discount end, until the next daily rebuild removes the offer markup. */
(() => {
  const now = Date.now();
  document.querySelectorAll('[data-offer-ends]').forEach((el) => {
    const end = Date.parse(el.getAttribute('data-offer-ends')), regular = el.nextElementSibling;
    if (!(now >= end) || !regular || !regular.hasAttribute('data-offer-regular')) return;
    el.hidden = true; regular.hidden = false;
  });
})();
