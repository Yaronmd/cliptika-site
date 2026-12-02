// Visual-quality audit: clipped/ellipsized text, text escaping its box, overlapping text, heading line counts and orphans.
import { writeFileSync } from 'node:fs';
const PAGES = ['index.html','smart-paste.html','lens.html','capture-stack.html','organize-folder.html','whats-new.html','privacy.html','support.html'];
const WIDTHS = (process.env.WIDTHS || '375,390,768,1024,1280,1440,1920').split(',').map(Number);
const LANGS = (process.env.LANGS || 'en,de,he,es,ru').split(',');
const OUT = process.env.OUT;
const BASE_URL = process.env.BASE_URL || 'http://localhost:4873';
export const AUDIT = `
const vis = (el) => { const cs = getComputedStyle(el); if (cs.display==='none'||cs.visibility==='hidden'||+cs.opacity===0) return false; const r = el.getBoundingClientRect(); return r.width>0 && r.height>0; };
const txt = (el) => [...el.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('').trim();
const label = (el) => (el.tagName.toLowerCase()+(el.className&&typeof el.className==='string'?'.'+el.className.trim().split(/\\s+/).slice(0,2).join('.'):''));
const sec = (el) => { const s = el.closest('section,header,footer,article'); return s ? (s.id || s.className.split(' ')[0] || s.tagName) : 'body'; };
const res = { clipped: [], escaped: [], overlap: [], headings: [], orphans: [] };
const textEls = [...document.querySelectorAll('body *')].filter(el => !el.closest('svg,script,style,.sr-only,[hidden],details:not([open]) > :not(summary)') && txt(el) && vis(el));
for (const el of textEls) {
  const cs = getComputedStyle(el), t = txt(el).slice(0, 50);
  if (cs.textOverflow === 'ellipsis' && el.scrollWidth > el.clientWidth + 1) res.clipped.push(sec(el)+' '+label(el)+' ELLIPSIS: '+t);
  else if ((cs.overflowX !== 'visible' || cs.overflowY !== 'visible') && (el.scrollWidth > el.clientWidth + 2 || (cs.overflowY !== 'visible' && el.scrollHeight > el.clientHeight + 3 && !/auto|scroll/.test(cs.overflowY)))) res.clipped.push(sec(el)+' '+label(el)+' CLIP: '+t);
  // text runs escaping the element or a clipping ancestor
  const range = document.createRange(); range.selectNodeContents(el);
  const rr = [...range.getClientRects()]; if (!rr.length) continue;
  let a = el.parentElement;
  while (a && a !== document.body) { const acs = getComputedStyle(a); if (acs.overflowX !== 'visible' || acs.overflowY !== 'visible') break; a = a.parentElement; }
  const box = (a && a !== document.body ? a : el).getBoundingClientRect();
  if (rr.some(r => r.width > 0 && (r.right > box.right + 2 || r.left < box.left - 2 || r.bottom > box.bottom + 2))) res.escaped.push(sec(el)+' '+label(el)+' ESCAPES '+label(a||el)+': '+t);
  if (rr.some(r => r.right > innerWidth + 1 || r.left < -1)) res.escaped.push(sec(el)+' '+label(el)+' OFFSCREEN: '+t);
  // spill: text wider than its block container (nowrap text pushing past a column)
  let blk = el; while (blk && blk !== document.body && /^inline/.test(getComputedStyle(blk).display)) blk = blk.parentElement;
  if (blk && blk !== document.body && !blk.closest('.hm-viewport,.sc-tabs,.mf-list') ) { const bb = blk.getBoundingClientRect(), bcs = getComputedStyle(blk);
    const pl = parseFloat(bcs.paddingLeft)||0, pr = parseFloat(bcs.paddingRight)||0;
    if (rr.some(r => r.width > 0 && (r.right > bb.right - pr + 3 || r.left < bb.left + pl - 3))) res.escaped.push(sec(el)+' '+label(el)+' SPILLS '+label(blk)+': '+t); }
  // collision: text over a demo window / media that is not its own container
  for (const box of document.querySelectorAll('.hero-mb .hm-viewport,.sc-stage,.cs-demo,.org-ba,.org-inline,img,video,.csw')) {
    if (box.contains(el) || el.contains(box) || !vis(box)) continue; const b = box.getBoundingClientRect();
    if (rr.some(r => r.width > 0 && Math.min(r.right,b.right)-Math.max(r.left,b.left) > 2 && Math.min(r.bottom,b.bottom)-Math.max(r.top,b.top) > 2)) { res.overlap.push(sec(el)+' '+label(el)+' "'+t.slice(0,25)+'" × BOX '+label(box)); break; }
  }
}
// overlap between distinct text leaves (not ancestor/descendant)
const leaves = textEls.filter(el => !el.closest('[aria-hidden=true] .hm-cursor') && getComputedStyle(el).position !== 'fixed');
const rects = leaves.map(el => { const r = document.createRange(); r.selectNodeContents(el); return [el, [...r.getClientRects()].filter(x=>x.width>1&&x.height>1)]; });
for (let i = 0; i < rects.length; i++) for (let j = i + 1; j < rects.length; j++) {
  const [a, ra] = rects[i], [b, rb] = rects[j]; if (a.contains(b) || b.contains(a)) continue;
  if (ra.some(x => rb.some(y => Math.min(x.right,y.right)-Math.max(x.left,y.left) > 3 && Math.min(x.bottom,y.bottom)-Math.max(x.top,y.top) > 3)))
    res.overlap.push(sec(a)+' '+label(a)+' "'+txt(a).slice(0,25)+'" × '+label(b)+' "'+txt(b).slice(0,25)+'"');
}
for (const h of document.querySelectorAll('h1,h2,h3,.eyebrow,.plan-sub,.btn,button,.download,.mf-t strong,.step-t strong,.sc-tab')) {
  if (!vis(h) || h.closest('[hidden],details:not([open]) > :not(summary)')) continue;
  const lh = parseFloat(getComputedStyle(h).lineHeight) || parseFloat(getComputedStyle(h).fontSize) * 1.2;
  const r = document.createRange(); r.selectNodeContents(h); const lines = new Set([...r.getClientRects()].filter(x=>x.width>2).map(x=>Math.round(x.top/ (lh*0.6)))).size;
  res.headings.push(sec(h)+' '+label(h)+' L'+lines+': '+h.textContent.trim().slice(0,40));
  // orphan: last line holds one short word
  const words = h.textContent.trim().split(/\\s+/); if (lines > 1 && words.length > 2) {
    const tn = [...h.querySelectorAll('*')].concat([h]); 
    const rs = [...r.getClientRects()].filter(x=>x.width>2); const last = rs.sort((p,q)=>p.top-q.top||p.left-q.left); const maxTop = Math.max(...rs.map(x=>x.top));
    const lastW = rs.filter(x=>Math.abs(x.top-maxTop)<3).reduce((s,x)=>s+x.width,0), boxW = h.getBoundingClientRect().width;
    if (lastW < boxW * 0.18 && /^h[123]$/i.test(h.tagName)) res.orphans.push(sec(h)+' '+label(h)+': '+h.textContent.trim().slice(0,60));
  }
}
return res;`;
export default async ({ open }) => {
  const all = {};
  for (const lang of LANGS) for (const page of PAGES) for (const w of WIDTHS) for (const scheme of (process.env.SCHEMES||'light').split(',')) {
    const pre = lang === 'en' ? '' : lang + '/';
    const p = await open(`${BASE_URL}/${pre}${page}`, { width: w, height: 900, mobile: w < 600, scheme });
    const r = await p.evaluate(AUDIT); r.errors = p.errors;
    all[`${lang}|${page}|${w}|${scheme}`] = r;
    if (process.env.SHOTS) await p.shot(`${OUT}/${lang}-${page.replace('.html','')}-${w}-${scheme}.png`, true);
    await p.close();
  }
  writeFileSync(OUT + '/audit.json', JSON.stringify(all, null, 1));
  console.log('audited', Object.keys(all).length);
};
