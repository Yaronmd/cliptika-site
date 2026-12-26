/* Text-overlap audit for the website demos (run in a browser page; never deployed).

   Load:  await import('/tests/visual/text-overlap-audit.js')  then  await window.textOverlapAudit()
   For every Smart Paste / Lens demo on the page it runs each example's script through the engine's trace() hook and, in
   EVERY state (source, panel open, each selection, result), measures the line boxes of all visible text:
     - in-flow text must not overlap other in-flow text (absolutely positioned layers, e.g. the panel over the document
       window, are an intended overlay and are compared only within themselves);
     - the "Copied" strip must not be covered by the panel;
     - text must not spill out of its strip, panel, window or step bar unless an ancestor clips it.
   Other demos (Capture Stack, Organize Folder, Quick Visuals) are sampled as rendered (call it while they animate).
   Returns [] when clean, else one line per problem: "<demo> <tab>/<sample> @<state>: <detail>". */
(function () {
  const LAYERS = '.clipstrip, [data-hud], .appwin, .story, .demo-steps, .res-callout, .sample-switch, [role=tablist]';
  const visible = (el) => !el.checkVisibility || el.checkVisibility({ opacityProperty: true, visibilityProperty: true });
  const positioned = (el, root) => { for (let e = el; e && e !== root; e = e.parentElement) { const p = getComputedStyle(e).position; if (p === 'absolute' || p === 'fixed') return e; } return null; };
  const clipRect = (el, root) => {
    let r = { left: -1e9, top: -1e9, right: 1e9, bottom: 1e9 };
    for (let e = el; e && e !== root.parentElement; e = e.parentElement) {   // the element itself may clip (ellipsis)
      const cs = getComputedStyle(e);
      if (cs.overflowX !== 'visible' || cs.overflowY !== 'visible' || cs.display === '-webkit-box') {
        const b = e.getBoundingClientRect();
        r = { left: Math.max(r.left, b.left), top: Math.max(r.top, b.top), right: Math.min(r.right, b.right), bottom: Math.min(r.bottom, b.bottom) };
      }
    }
    return r;
  };
  const inter = (a, b) => ({ w: Math.min(a.right, b.right) - Math.max(a.left, b.left), h: Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) });

  function boxes(root) {
    const out = [];
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    let n;
    while ((n = walker.nextNode())) {
      const el = n.parentElement;
      if (!n.textContent.trim() || !el || !visible(el) || el.closest('[aria-hidden="true"] svg, .sr-only, [hidden]')) continue;
      const clip = clipRect(el, root);
      // a multi-column box: each line must fit its own column, or it is painted over the next column's text (Safari)
      let colW = 0;
      for (let e = el; e && e !== root.parentElement; e = e.parentElement) {
        const cs = getComputedStyle(e), k = parseInt(cs.columnCount, 10);
        if (k > 1) { const gap = parseFloat(cs.columnGap) || 0; colW = (e.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight) - (k - 1) * gap) / k; break; }
      }
      // measure each source line of the node on its own: two different lines that collide are a defect, while one line
      // reported twice (an ellipsized run: the full run and the visible run, one inside the other) is not
      const inside = (o, b) => o.left >= b.left - 0.5 && o.right <= b.right + 0.5 && Math.abs(o.top - b.top) < 1;
      let start = 0;
      n.textContent.split('\n').forEach((seg, li) => {
        const range = document.createRange(); range.setStart(n, start); range.setEnd(n, start + seg.length); start += seg.length + 1;
        if (!seg.trim()) return;
        const all = [...range.getClientRects()], full = Math.max(0, ...all.map((b) => b.width));   // the whole run, before any ellipsis
        if (colW && full > colW + 1) out.push({ colOver: true, el, t: seg.trim().slice(0, 22), full, colW });
        const rects = all.filter((b, i, all) => !all.some((o, k) => k !== i && o.width < b.width && inside(o, b)));
        rects.forEach((b, i) => {
          const c = { left: Math.max(b.left, clip.left), top: Math.max(b.top, clip.top), right: Math.min(b.right, clip.right), bottom: Math.min(b.bottom, clip.bottom) };
          if (c.right - c.left < 2 || c.bottom - c.top < 2) return;   // clipped away
          out.push({ b: c, raw: b, colW, el, node: n, i: li + ':' + i, layer: el.closest(LAYERS), pos: positioned(el, root), t: seg.trim().slice(0, 22) });
        });
      });
    }
    return out;
  }

  function check(root) {
    const all = boxes(root), probs = [], bx = all.filter((x) => !x.colOver).concat(all.filter((x) => x.colOver));
    for (let i = 0; i < bx.length; i++) {
      const a = bx[i];
      // spills outside its layer (strip, panel, window, step bar) without being clipped
      if (a.layer) { const L = a.layer.getBoundingClientRect(), o = 1.5;
        if (a.b.left < L.left - o || a.b.right > L.right + o || a.b.top < L.top - o || a.b.bottom > L.bottom + o) probs.push(`"${a.t}" spills out of .${(a.layer.className || a.layer.tagName).toString().split(' ')[0]}`); }
      // Chromium ellipsizes each column's line; Safari paints the whole run over the next column, so the full run must fit
      if (a.colOver) { probs.push(`"${a.t}" overflows its column (${Math.round(a.full)}px run in a ${Math.round(a.colW)}px column)`); continue; }
      for (let j = i + 1; j < bx.length; j++) {
        const b = bx[j];
        if (b.colOver) continue;
        // one wrapped line and the next of the same text: tight display line-height makes their font boxes touch by a
        // few pixels (ascenders/descenders), which is typography, not a collision
        if (a.node === b.node && a.i.split(':')[0] === b.i.split(':')[0] && a.i !== b.i && Math.abs(a.raw.top - b.raw.top) > a.raw.height * 0.6) continue;
        if (a.pos !== b.pos) continue;                       // different overlay layers: intended stacking
        if (a.el.contains(b.el) && a.node === b.node && a.i === b.i) continue;
        const o = inter(a.b, b.b);
        if (o.w > 2 && o.h > 2) probs.push(`"${a.t}" overlaps "${b.t}" (${Math.round(o.w)}×${Math.round(o.h)})`);
      }
    }
    // the copied text must stay readable: the panel may not cover the strip
    const hud = root.querySelector('[data-hud]');
    if (hud && visible(hud) && hud.getBoundingClientRect().height > 0) {
      const H = hud.getBoundingClientRect();
      root.querySelectorAll('.clipstrip').forEach((s) => { const o = inter(s.getBoundingClientRect(), H); if (o.w > 2 && o.h > 2) probs.push(`panel covers the Copied strip (${Math.round(o.w)}×${Math.round(o.h)})`); });
      const bar = root.querySelector('[data-story]');
      if (bar && getComputedStyle(hud).position === 'absolute') { const o = inter(bar.getBoundingClientRect(), H); if (o.w > 2 && o.h > 2) probs.push(`panel runs into the step bar (${Math.round(o.w)}×${Math.round(o.h)})`); }
    }
    return [...new Set(probs)];
  }

  window.textOverlapCheck = check;
  window.textOverlapAudit = async function () {
    const style = document.createElement('style');
    style.textContent = '*,*::before,*::after{transition:none!important;animation:none!important}';   // measure each state's end point
    document.head.appendChild(style);
    const out = [];
    const demos = [...(window.__cliptikaDemos || []), window.__cliptikaExploreDemo, window.__cliptikaLensPage].filter((d) => d && d.trace && d.root && d.root.getBoundingClientRect().height);
    for (const d of demos) {
      d.categories.forEach((c, ci) => c.samples.forEach((sName, si) => {
        d.trace(ci, si, (label) => check(d.root).forEach((p) => out.push(`${d.kind} ${c.id}/${si} @${label}: ${p}`)));
        check(d.root).forEach((p) => out.push(`${d.kind} ${c.id}/${si} @settled: ${p}`));
      }));
    }
    document.querySelectorAll('[data-org], .qv-demo, [data-qv], .xp-cs, [data-cs]').forEach((r) => {
      if (r.getBoundingClientRect().height) check(r).forEach((p) => out.push(`${r.className.toString().split(' ')[0]}: ${p}`));
    });
    style.remove();
    return out;
  };
})();
