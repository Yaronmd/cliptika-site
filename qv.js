/* Cliptika site: Quick Visuals demo (Cliptika 0.8 · Instant Chart and Instant Flow).
   A deterministic synthetic fixture drawn as inline SVG. Nothing here reads or writes the visitor's clipboard, calls a
   server or uses AI. Chart types, palette names, colours and Free/Pro rules mirror the app (QVChartRenderer,
   QVEditorStrings, QVEditorText): Bar, Line and Donut with Accent and Graphite are Free; Horizontal, Area and Stacked and
   the Vivid and Mono palettes are Pro. */
(() => {
  'use strict';
  const L = window.CLIPTIKA_L || ((s, ...a) => String(s).replace(/\{(\d+)\}/g, (m, i) => (a[+i] !== undefined ? a[+i] : m)));
  const lang = document.documentElement.lang || 'en';
  const rtl = document.documentElement.dir === 'rtl';
  const dark = window.matchMedia('(prefers-color-scheme: dark)');
  const NS = 'http://www.w3.org/2000/svg';

  // Palettes exactly as QVChartRenderer.palettes (first six of twelve), light and dark.
  const PAL = {
    accent: { light: ['#5856D6', '#E8590C', '#0B8A7E', '#D6336C', '#2F9E44', '#1971C2'], dark: ['#8E8CFF', '#F2B24C', '#9AEBE0', '#DB478B', '#8AE79D', '#69CEF8'] },
    graphite: { light: ['#49649E', '#766730', '#57906B', '#683860', '#664136', '#638D99'], dark: ['#8094AD', '#BBA672', '#81D5B0', '#BE62C8', '#B77D7B', '#9EC3C9'] },
    vivid: { light: ['#0545DE', '#96440A', '#149750', '#8A0F52', '#AA8F0A', '#0477A9'], dark: ['#2C62FB', '#FE510E', '#53EF7E', '#E4368B', '#FEF22D', '#38BCFC'] },
    mono: { light: ['#2D2B7F', '#8583E6', '#5856D6', '#1D1D1F', '#5C5C66', '#8A8A94'], dark: ['#C9C8FF', '#5E5CE6', '#8E8CFF', '#F2F2F7', '#B4B4BE', '#7C7C88'] }
  };
  const FREE_PALETTES = ['accent', 'graphite'];
  const TYPES = ['bar', 'line', 'donut', 'horizontalBar', 'area', 'stacked'];
  const FREE_TYPES = ['bar', 'line', 'donut'];
  // The app's own names (QVEditorStrings / QVEditorText); keys are the English names, translated through the site catalog.
  const TYPE_NAME = { bar: 'Bar', horizontalBar: 'Horizontal', line: 'Line', area: 'Area', stacked: 'Stacked', donut: 'Donut' };
  const PAL_NAME = { accent: 'Accent', graphite: 'Graphite', vivid: 'Vivid', mono: 'Mono' };

  // Sample data: six months of revenue and costs (thousands).
  const REVENUE = [32.4, 35.1, 38.9, 41.2, 39.8, 45.6];
  const COSTS = [21.0, 22.4, 23.9, 24.1, 25.2, 26.0];
  const months = (() => {
    let f; try { f = new Intl.DateTimeFormat(lang, { month: 'short' }); } catch (e) { f = new Intl.DateTimeFormat('en', { month: 'short' }); }
    return [0, 1, 2, 3, 4, 5].map((m) => f.format(new Date(Date.UTC(2026, m, 15))).replace(/\.$/, ''));
  })();
  const nf = (() => { try { return new Intl.NumberFormat(lang, { maximumFractionDigits: 0 }); } catch (e) { return new Intl.NumberFormat('en'); } })();
  const money = (k) => nf.format(Math.round(k * 1000));
  const axisK = (k) => { try { return new Intl.NumberFormat(lang, { notation: 'compact', maximumFractionDigits: 0 }).format(k * 1000); } catch (e) { return k + 'K'; } };

  // Sample flow: an order process with one decision. Positions are a fixed layered layout (left to right; mirrored for
  // right-to-left data, as the app chooses direction from the data, never from the UI language).
  const FLOW = {
    nodes: [
      { id: 'a', t: 'Order received', x: 0, y: 1, k: 'start' },
      { id: 'b', t: 'Check stock', x: 1, y: 1, k: 'decision' },
      { id: 'c', t: 'Pack and ship', x: 3, y: 1 },
      { id: 'd', t: 'Notify customer', x: 2, y: 2 },
      { id: 'e', t: 'Delivered', x: 4, y: 1, k: 'end' }
    ],
    links: [['a', 'b'], ['b', 'c', 'In stock'], ['b', 'd', 'Back-ordered'], ['d', 'c'], ['c', 'e']]
  };

  const el = (tag, attrs = {}, text) => {
    const n = document.createElementNS(NS, tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (text !== undefined) n.textContent = text;
    return n;
  };
  const colors = (pal) => PAL[pal][dark.matches ? 'dark' : 'light'];

  function chartSVG(type, pal, compact) {
    const W = 560, H = compact ? 260 : 300;
    const s = el('svg', { viewBox: `0 0 ${W} ${H}`, class: 'qv-svg', role: 'img', direction: 'ltr' });
    const c = colors(pal);
    const title = L('Revenue and costs, first half of 2026');
    s.appendChild(el('title', {}, title));
    s.appendChild(el('text', { x: 24, y: 30, class: 'qv-t' }, title));
    const series = [{ name: L('Revenue'), v: REVENUE }, { name: L('Costs'), v: COSTS }];
    // Legend (not for the donut, which labels its slices).
    if (type !== 'donut') {
      let lx = 24;
      series.forEach((se, i) => {
        s.appendChild(el('rect', { x: lx, y: 44, width: 10, height: 10, rx: 3, fill: c[i] }));
        const t = el('text', { x: lx + 16, y: 53, class: 'qv-l' }, se.name); s.appendChild(t);
        lx += 24 + se.name.length * 7.2;
      });
    }
    const top = 72, bottom = H - 34, left = 58, right = W - 22;
    const plotH = bottom - top, plotW = right - left;
    const max = type === 'stacked' ? 80 : 50, step = type === 'stacked' ? 20 : 10;
    const y = (v) => bottom - (v / max) * plotH;
    const grid = (horizontal) => {
      for (let g = 0; g <= max; g += step) {
        if (horizontal) {
          const gx = left + (g / max) * plotW;
          s.appendChild(el('line', { x1: gx, x2: gx, y1: top, y2: bottom, class: g ? 'qv-g' : 'qv-axis' }));
          s.appendChild(el('text', { x: gx, y: bottom + 18, class: 'qv-a', 'text-anchor': 'middle' }, axisK(g)));
        } else {
          s.appendChild(el('line', { x1: left, x2: right, y1: y(g), y2: y(g), class: g ? 'qv-g' : 'qv-axis' }));
          s.appendChild(el('text', { x: left - 8, y: y(g) + 4, class: 'qv-a', 'text-anchor': 'end' }, axisK(g)));
        }
      }
    };
    const n = months.length, band = plotW / n;
    if (type === 'bar' || type === 'stacked') {
      grid(false);
      months.forEach((m, i) => {
        const bx = left + i * band;
        if (type === 'bar') {
          const bw = band * 0.3;
          series.forEach((se, j) => {
            const v = se.v[i];
            s.appendChild(el('rect', { x: bx + band * 0.18 + j * (bw + 4), y: y(v), width: bw, height: bottom - y(v), rx: 3, fill: c[j], class: 'qv-mark' }));
          });
        } else {
          let acc = 0;
          series.forEach((se, j) => {
            const v = se.v[i];
            s.appendChild(el('rect', { x: bx + band * 0.22, y: y(acc + v), width: band * 0.56, height: y(acc) - y(acc + v) - (j ? 0 : 1), rx: j === series.length - 1 ? 3 : 0, fill: c[j], class: 'qv-mark' }));
            acc += v;
          });
        }
        s.appendChild(el('text', { x: bx + band / 2, y: bottom + 18, class: 'qv-a', 'text-anchor': 'middle' }, m));
      });
    } else if (type === 'line' || type === 'area') {
      grid(false);
      const px = (i) => left + band * (i + 0.5);
      series.forEach((se, j) => {
        const pts = se.v.map((v, i) => `${px(i).toFixed(1)},${y(v).toFixed(1)}`);
        if (type === 'area') {
          s.appendChild(el('path', { d: `M${px(0)},${bottom} L${pts.join(' L')} L${px(n - 1)},${bottom} Z`, fill: c[j], 'fill-opacity': 0.22, class: 'qv-mark' }));
        }
        s.appendChild(el('polyline', { points: pts.join(' '), fill: 'none', stroke: c[j], 'stroke-width': 2.5, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', class: 'qv-mark' }));
        if (type === 'line') se.v.forEach((v, i) => s.appendChild(el('circle', { cx: px(i), cy: y(v), r: 3.5, fill: c[j], class: 'qv-dot' })));
      });
      months.forEach((m, i) => s.appendChild(el('text', { x: px(i), y: bottom + 18, class: 'qv-a', 'text-anchor': 'middle' }, m)));
    } else if (type === 'horizontalBar') {
      const hLeft = left + 4, hb = plotH / n;
      for (let g = 0; g <= max; g += step) {
        const gx = hLeft + (g / max) * (right - hLeft);
        s.appendChild(el('line', { x1: gx, x2: gx, y1: top, y2: bottom, class: g ? 'qv-g' : 'qv-axis' }));
        s.appendChild(el('text', { x: gx, y: bottom + 18, class: 'qv-a', 'text-anchor': 'middle' }, axisK(g)));
      }
      months.forEach((m, i) => {
        const by = top + i * hb, bh = hb * 0.32;
        series.forEach((se, j) => {
          const w = (se.v[i] / max) * (right - hLeft);
          s.appendChild(el('rect', { x: hLeft, y: by + hb * 0.16 + j * (bh + 2), width: w, height: bh, rx: 3, fill: c[j], class: 'qv-mark' }));
        });
        s.appendChild(el('text', { x: hLeft - 8, y: by + hb / 2 + 4, class: 'qv-a', 'text-anchor': 'end' }, m));
      });
    } else if (type === 'donut') {
      const cx = 170, cy = top + plotH / 2 + 6, r = Math.min(plotH / 2 + 8, 104), ir = r * 0.58;
      const total = REVENUE.reduce((a, b) => a + b, 0);
      let a0 = -Math.PI / 2;
      REVENUE.forEach((v, i) => {
        const a1 = a0 + (v / total) * Math.PI * 2, large = a1 - a0 > Math.PI ? 1 : 0;
        const p = (a, rr) => `${(cx + rr * Math.cos(a)).toFixed(2)},${(cy + rr * Math.sin(a)).toFixed(2)}`;
        s.appendChild(el('path', { d: `M${p(a0, r)} A${r},${r} 0 ${large} 1 ${p(a1, r)} L${p(a1, ir)} A${ir},${ir} 0 ${large} 0 ${p(a0, ir)} Z`, fill: c[i % c.length], class: 'qv-mark qv-slice' }));
        a0 = a1;
      });
      s.appendChild(el('text', { x: cx, y: cy - 2, class: 'qv-big', 'text-anchor': 'middle' }, money(total)));
      s.appendChild(el('text', { x: cx, y: cy + 16, class: 'qv-a', 'text-anchor': 'middle' }, L('Revenue')));
      REVENUE.forEach((v, i) => {
        const ly = top + 10 + i * 28;
        s.appendChild(el('rect', { x: 330, y: ly - 9, width: 10, height: 10, rx: 3, fill: c[i % c.length] }));
        s.appendChild(el('text', { x: 348, y: ly, class: 'qv-l' }, months[i]));
        s.appendChild(el('text', { x: 520, y: ly, class: 'qv-l qv-num', 'text-anchor': 'end' }, money(v)));
      });
    }
    return s;
  }

  function flowSVG(pal, compact) {
    const W = 660, H = compact ? 250 : 300;
    const s = el('svg', { viewBox: `0 0 ${W} ${H}`, class: 'qv-svg', role: 'img', direction: 'ltr' });
    s.appendChild(el('title', {}, L('Order process flow')));
    const c = colors(pal);
    const colW = (W - 24) / 5, nodeW = colW - 26, nodeH = 46;
    const pos = {};
    FLOW.nodes.forEach((nd) => {
      const col = rtl ? 4 - nd.x : nd.x;
      pos[nd.id] = { x: 12 + col * colW + 13, y: (compact ? 70 : 92) + (nd.y - 1) * (compact ? 84 : 96) - nodeH / 2, nd };
    });
    const defs = el('defs');
    const mk = el('marker', { id: 'qv-arrow', viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse' });
    mk.appendChild(el('path', { d: 'M0,0 L10,5 L0,10 z', class: 'qv-arrowhead' }));
    defs.appendChild(mk); s.appendChild(defs);
    const mid = (p) => ({ x: p.x + nodeW / 2, y: p.y + nodeH / 2 });
    FLOW.links.forEach(([from, to, label]) => {
      const a = pos[from], b = pos[to], ma = mid(a), mb = mid(b);
      let d;
      const fwd = rtl ? -1 : 1;
      if (Math.abs(a.y - b.y) < 1) {
        const x1 = ma.x + fwd * nodeW / 2, x2 = mb.x - fwd * nodeW / 2;
        d = `M${x1},${ma.y} L${x2 - fwd * 2},${mb.y}`;
        if (label) { s.appendChild(el('text', { x: (x1 + x2) / 2, y: ma.y - 8, class: 'qv-el', 'text-anchor': 'middle' }, L(label))); }
      } else if (b.y > a.y) {
        d = `M${ma.x},${a.y + nodeH} L${ma.x},${mb.y} L${mb.x - fwd * nodeW / 2 - fwd * 2},${mb.y}`;
        if (label) { s.appendChild(el('text', { x: ma.x + fwd * 8, y: (a.y + nodeH + mb.y) / 2 + 6, class: 'qv-el', 'text-anchor': rtl ? 'end' : 'start' }, L(label))); }
      } else {
        d = `M${ma.x + fwd * nodeW / 2},${ma.y} L${mb.x},${ma.y} L${mb.x},${b.y + nodeH + 2}`;
      }
      s.appendChild(el('path', { d, class: 'qv-link', 'marker-end': 'url(#qv-arrow)' }));
    });
    FLOW.nodes.forEach((nd, i) => {
      const p = pos[nd.id];
      const g = el('g', { class: 'qv-node' + (nd.k ? ' is-' + nd.k : '') });
      const rx = nd.k === 'start' || nd.k === 'end' ? nodeH / 2 : nd.k === 'decision' ? 4 : 9;
      g.appendChild(el('rect', { x: p.x, y: p.y, width: nodeW, height: nodeH, rx, fill: c[0], 'fill-opacity': nd.k === 'decision' ? 0.2 : 0.12, stroke: c[0], 'stroke-width': nd.k === 'decision' ? 1.6 : 1.2 }));
      const label = L(nd.t);
      const words = label.split(' ');
      const lines = label.length > 11 && words.length > 1 ? [words.slice(0, Math.ceil(words.length / 2)).join(' '), words.slice(Math.ceil(words.length / 2)).join(' ')] : [label];
      lines.forEach((ln, k) => g.appendChild(el('text', { x: p.x + nodeW / 2, y: p.y + nodeH / 2 + 4 + (k - (lines.length - 1) / 2) * 13, class: 'qv-n', 'text-anchor': 'middle', direction: rtl ? 'rtl' : 'ltr' }, ln)));
      s.appendChild(g);
      void i;
    });
    return s;
  }

  const sourceText = (mode) => {
    if (mode === 'chart') {
      return [[L('Month'), L('Revenue'), L('Costs')].join('\t')].concat(months.map((m, i) => [m, money(REVENUE[i]), money(COSTS[i])].join('\t'))).join('\n');
    }
    const t = (k) => L(k);
    return [
      `${t('Order received')} -> ${t('Check stock')}`,
      `${t('Check stock')} -(${t('In stock')})-> ${t('Pack and ship')}`,
      `${t('Check stock')} -(${t('Back-ordered')})-> ${t('Notify customer')}`,
      `${t('Notify customer')} -> ${t('Pack and ship')}`,
      `${t('Pack and ship')} -> ${t('Delivered')}`
    ].join('\n');
  };

  function mount(root) {
    const compact = root.hasAttribute('data-qv-compact');
    const st = { mode: 'chart', type: 'bar', pal: 'accent' };
    const $ = (q) => root.querySelector(q);
    const stage = $('[data-qv-stage]'), src = $('[data-qv-src]'), cap = $('[data-qv-cap]');
    const types = $('[data-qv-types]'), pals = $('[data-qv-pals]'), title = $('[data-qv-title]');
    const modeBtns = [...root.querySelectorAll('[data-qv-mode]')];

    const proBadge = () => { const b = document.createElement('span'); b.className = 'pro'; b.textContent = L('Pro'); return b; };
    function buildControls() {
      if (types) {
        types.textContent = '';
        TYPES.forEach((t) => {
          const b = document.createElement('button');
          b.type = 'button'; b.className = 'qv-chip'; b.dataset.type = t;
          b.setAttribute('aria-pressed', String(t === st.type));
          b.appendChild(document.createTextNode(L(TYPE_NAME[t])));
          if (!FREE_TYPES.includes(t)) b.appendChild(proBadge());
          b.addEventListener('click', () => { st.type = t; render(true); });
          types.appendChild(b);
        });
      }
      if (pals) {
        pals.textContent = '';
        Object.keys(PAL).forEach((p) => {
          const b = document.createElement('button');
          b.type = 'button'; b.className = 'qv-swatch'; b.dataset.pal = p;
          b.setAttribute('aria-pressed', String(p === st.pal));
          const name = L(PAL_NAME[p]) + (FREE_PALETTES.includes(p) ? '' : ' · ' + L('Pro'));
          b.setAttribute('aria-label', name); b.title = name;
          const sw = document.createElement('span'); sw.className = 'qv-sw';
          sw.style.background = `linear-gradient(135deg, ${colors(p)[0]} 0 50%, ${colors(p)[1]} 50% 100%)`;
          b.appendChild(sw);
          b.addEventListener('click', () => { st.pal = p; render(true); });
          pals.appendChild(b);
        });
      }
    }

    function caption() {
      if (st.mode === 'flow') return L('Copied steps become a flow diagram. Choose its direction, then paste it or save it.');
      const proType = !FREE_TYPES.includes(st.type), proPal = !FREE_PALETTES.includes(st.pal);
      if (proType && proPal) return L('{0} and the {1} palette are part of Cliptika Pro.', L(TYPE_NAME[st.type]), L(PAL_NAME[st.pal]));
      if (proType) return L('{0} charts are part of Cliptika Pro.', L(TYPE_NAME[st.type]));
      if (proPal) return L('The {0} palette is part of Cliptika Pro.', L(PAL_NAME[st.pal]));
      return L('A copied table becomes a chart. Pick a type and colors, then paste it as an image or save it.');
    }

    function render(fromUser) {
      modeBtns.forEach((b) => {
        const on = b.dataset.qvMode === st.mode;
        b.setAttribute('aria-selected', String(on)); b.tabIndex = on ? 0 : -1;
      });
      root.dataset.mode = st.mode;
      if (title) title.textContent = st.mode === 'chart' ? 'Instant Chart' : 'Instant Flow';
      if (src) {
        src.textContent = '';
        if (st.mode === 'chart') {
          // The copied table as a spreadsheet would show it (tab-separated cells).
          const t = document.createElement('table'); t.className = 'qv-grid';
          sourceText('chart').split('\n').forEach((line, r) => {
            const tr = document.createElement('tr');
            line.split('\t').forEach((cell) => { const td = document.createElement(r ? 'td' : 'th'); td.textContent = cell; tr.appendChild(td); });
            t.appendChild(tr);
          });
          src.appendChild(t);
        } else {
          const pre = document.createElement('pre'); pre.textContent = sourceText('flow'); src.appendChild(pre);
        }
      }
      if (types) {
        types.hidden = st.mode !== 'chart';
        types.querySelectorAll('[data-type]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.type === st.type)));
      }
      if (pals) pals.querySelectorAll('[data-pal]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.pal === st.pal)));
      if (stage) {
        stage.textContent = '';
        stage.appendChild(st.mode === 'chart' ? chartSVG(st.type, st.pal, compact) : flowSVG(st.pal, compact));
        if (fromUser) { stage.classList.remove('is-fresh'); void stage.offsetWidth; stage.classList.add('is-fresh'); }
      }
      if (cap) cap.textContent = caption();
    }

    modeBtns.forEach((b, i) => {
      b.addEventListener('click', () => { st.mode = b.dataset.qvMode; render(true); });
      b.addEventListener('keydown', (e) => {
        const k = e.key, dir = rtl ? -1 : 1;
        if (k !== 'ArrowRight' && k !== 'ArrowLeft') return;
        e.preventDefault();
        const next = modeBtns[(i + (k === 'ArrowRight' ? dir : -dir) + modeBtns.length) % modeBtns.length];
        next.focus(); next.click();
      });
    });
    buildControls();
    render(false);
    const rerender = () => { buildControls(); render(false); };
    if (dark.addEventListener) dark.addEventListener('change', rerender); else if (dark.addListener) dark.addListener(rerender);
  }

  document.querySelectorAll('[data-qv]').forEach(mount);
})();
