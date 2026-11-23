/* Desktop homepage: the Organize Folder teaser opens the interactive demo in place instead of leaving the page.
   Nothing is duplicated: the demo's markup is read from organize-folder.html and run by the same organize.js engine
   (which binds to the first [data-org] on the page). Collapsed by default; Close (or Escape) hides it and returns focus.
   Phones never see this section (d-only) and keep the Organize Folder page; without JavaScript the link still goes there. */
(() => {
  'use strict';
  const link = document.querySelector('[data-org-expand]'), box = document.getElementById('org-inline');
  if (!link || !box || !window.fetch || !window.DOMParser) return;
  const slot = box.querySelector('[data-org-slot]'), close = box.querySelector('[data-org-close]');
  const phone = window.matchMedia('(max-width: 760px)');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  const OPEN_LABEL = link.textContent, CLOSE_LABEL = 'Hide the demo';
  let loading = null;

  function load() {
    if (loading) return loading;
    loading = fetch(link.getAttribute('href'), { cache: 'no-cache' })
      .then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.text(); })
      .then((html) => {
        const doc = new DOMParser().parseFromString(html, 'text/html');
        const demo = doc.querySelector('[data-org]');
        const src = doc.querySelector('script[src^="organize.js"]');
        if (!demo || !src) throw new Error('demo markup not found');
        slot.appendChild(document.importNode(demo, true));
        return new Promise((resolve, reject) => {
          const s = document.createElement('script');
          s.src = src.getAttribute('src'); s.onload = resolve; s.onerror = reject;
          document.body.appendChild(s);
        });
      });
    loading.catch(() => { loading = null; });
    return loading;
  }
  function setOpen(open) {
    box.hidden = !open;
    link.setAttribute('aria-expanded', String(open));
    link.textContent = open ? CLOSE_LABEL : OPEN_LABEL;
  }
  function collapse() { setOpen(false); link.focus(); }

  link.addEventListener('click', (e) => {
    if (phone.matches) return;                       // phones: the Organize Folder page
    e.preventDefault();
    if (link.getAttribute('aria-expanded') === 'true') { collapse(); return; }
    link.setAttribute('aria-busy', 'true');
    load().then(() => {
      setOpen(true);
      box.scrollIntoView({ block: 'nearest', behavior: reduce.matches ? 'auto' : 'smooth' });
      const first = box.querySelector('[data-org-step][tabindex="0"]') || close;
      first.focus({ preventScroll: true });
    }).catch(() => { location.href = link.href; })   // demo unavailable: open its page instead
      .finally(() => link.removeAttribute('aria-busy'));
  });
  close.addEventListener('click', collapse);
  box.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.stopPropagation(); collapse(); } });
})();
