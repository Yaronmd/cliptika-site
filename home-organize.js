/* Desktop homepage: Organize Folder, shown before anyone clicks, then the full demo in place.
   The Before → After preview is computed by the SAME planner and sample Downloads folder the demo uses (organize.js,
   window.__cliptikaOrganize), so it always shows what Organize Folder really does: kinds of files grouped into folders, an
   existing folder reused, items that stay where they are, nothing replaced. "Try the interactive demo" swaps the preview
   for the full demo (markup read from organize-folder.html, run by organize.js) inside the same card; the same button
   (now "Close the demo") or Escape swaps
   back and returns focus to it. Phones never see this section (d-only) and keep the Organize Folder page; without JavaScript the
   button is a link to that page. */
(() => {
  'use strict';
  const show = document.querySelector('[data-org-show]'), box = document.getElementById('org-inline');
  const cta = document.querySelector('[data-org-expand]');
  const O = window.__cliptikaOrganize;
  if (!show || !box || !cta || !O) return;
  const phone = window.matchMedia('(max-width: 760px)');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  const calm = () => reduce.matches || /[?&]motion=reduce\b/.test(location.search);
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const $ = (s) => show.querySelector(s);

  /* ---------- the preview, from the real planner ---------- */
  const p = O.plan(O.FILES, O.EXISTING, 'type');
  const loose = O.FILES.filter((f) => !f.dir && f.name.charAt(0) !== '.');   // what a visitor sees in Finder
  const FOLDER = '<svg class="org-fold" viewBox="0 0 20 16" aria-hidden="true"><path d="M1 3.2C1 2 2 1 3.2 1h4.3l1.8 1.9h7.5C18 2.9 19 3.9 19 5.1v7.7c0 1.2-1 2.2-2.2 2.2H3.2C2 15 1 14 1 12.8z"/></svg>';
  $('[data-org-before]').innerHTML = loose.map((f, i) =>
    `<li style="--i:${i}">${O.fileIcon(f)}<span title="${esc(f.name)}">${esc(f.name)}</span></li>`).join('');
  $('[data-org-after]').innerHTML = p.groups.map((g, i) => {
    const kind = g.folder, n = g.moves.length;
    return `<li style="--i:${i};--tint:${O.TINT[kind] || O.TINT.Other}">${FOLDER}<span>${esc(kind)}</span><b>${n}</b>${g.isNew ? '' : '<small>already there</small>'}</li>`;
  }).join('');
  const s = p.stats, staysTotal = p.skipped.length;
  $('[data-org-stay]').textContent = `${staysTotal} stay where they are: a folder, a hidden file, a download in progress`;
  $('[data-org-facts]').textContent = `${s.files} files into ${s.folders} folders · Nothing replaced · Undo anytime`;
  $('[data-org-ba-desc]').textContent = `Before: ${loose.length} files loose in Downloads. After Organize Folder: ${p.groups.map((g) => `${g.folder} (${g.moves.length})`).join(', ')}`
    + `; ${staysTotal} items stay where they are.`;

  // the After side settles in once, when the section comes into view
  if (!calm() && 'IntersectionObserver' in window) {
    show.classList.add('is-ready');
    const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { show.classList.add('is-on'); io.disconnect(); } }, { threshold: 0.5 });
    io.observe(show);
  }

  /* ---------- the full demo, in place ---------- */
  const slot = box.querySelector('[data-org-slot]');
  const label = cta.querySelector('[data-org-cta-label]');
  let loading = null;
  function load() {
    if (loading) return loading;
    loading = fetch(cta.getAttribute('href'), { cache: 'no-cache' })
      .then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.text(); })
      .then((html) => {
        const doc = new DOMParser().parseFromString(html, 'text/html');
        const demo = doc.querySelector('[data-org]'), src = doc.querySelector('script[src^="organize.js"]');
        if (!demo || !src) throw new Error('demo markup not found');
        slot.appendChild(document.importNode(demo, true));
        return new Promise((resolve, reject) => {   // organize.js binds to the first [data-org] when it runs
          const sc = document.createElement('script'); sc.src = src.getAttribute('src'); sc.onload = resolve; sc.onerror = reject;
          document.body.appendChild(sc);
        });
      });
    loading.catch(() => { loading = null; });
    return loading;
  }
  function setOpen(open) {
    show.classList.toggle('is-open', open);
    box.hidden = !open;
    cta.setAttribute('aria-expanded', String(open));
    label.textContent = open ? 'Close the demo' : 'Try the interactive demo';
  }
  function collapse() {
    setOpen(false);
    cta.focus({ preventScroll: true });
    show.scrollIntoView({ block: 'nearest', behavior: calm() ? 'auto' : 'smooth' });
  }
  cta.addEventListener('click', (e) => {
    if (phone.matches) return;                         // phones: the Organize Folder page
    e.preventDefault();
    if (cta.getAttribute('aria-expanded') === 'true') { collapse(); return; }
    cta.setAttribute('aria-busy', 'true');
    load().then(() => {
      setOpen(true);
      box.scrollIntoView({ block: 'nearest', behavior: calm() ? 'auto' : 'smooth' });
      (box.querySelector('[data-org-step][tabindex="0"]') || cta).focus({ preventScroll: true });
    }).catch(() => { location.href = cta.href; })    // demo unavailable: open its page instead
      .finally(() => cta.removeAttribute('aria-busy'));
  });
  box.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.stopPropagation(); collapse(); } });
})();
