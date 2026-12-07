// Language switch keeps the reader's place (regression: a stale #hash in the URL, e.g. #free-pro left by the "Free & Pro"
// nav link or #download, made a switch from the top of the page jump to the bottom). Real clicks in headless Chrome.
// Run through tests/lang-switch.test.mjs (it starts a local server and builds the launch preview). BASE = server root.
const BASE = process.env.BASE;
const MODES = [['coming-soon', ''], ['direct-preview', '_preview/launch/']];
// en→he (LTR→RTL), he→de (RTL→LTR), de→ru, ru→es, es→en
const HOPS = [['en', 'he'], ['he', 'de'], ['de', 'ru'], ['ru', 'es'], ['es', 'en']];
// [page, stale hash in the URL, a section to read mid-page (must exist and be visible at that width)]
const PAGES = [['index.html', '#free-pro', 'free-pro'], ['quick-visuals.html', '#download', 'how-it-works'],
  ['smart-paste.html', '#download', 'download'], ['download.html', '#faq', 'install'], ['support.html', '', '']];
const dir = (l) => (l === 'en' ? '' : l + '/');
let failures = 0, checks = 0;
const expect = (cond, msg) => { checks++; if (!cond) { failures++; console.log('FAIL', msg); } };

async function click(t, sel) {
  const p = await t.evaluate(`const e=document.querySelector(${JSON.stringify(sel)}); e.scrollIntoView({block:'nearest'}); const r=e.getBoundingClientRect(); return {x:r.x+r.width/2,y:r.y+r.height/2}`);
  for (const type of ['mousePressed', 'mouseReleased']) await t.s('Input.dispatchMouseEvent', { type, x: p.x, y: p.y, button: 'left', clickCount: 1 });
}
const state = (t) => t.evaluate('return {path: location.pathname, hash: location.hash, y: Math.round(scrollY), max: document.documentElement.scrollHeight - innerHeight, lang: document.documentElement.lang}');

export default async ({ open, sleep }) => {
  for (const [mode, pre] of MODES) for (const [w, h] of [[1440, 900], [390, 844]]) for (const [i, [from, to]] of HOPS.entries()) {
    const [page, stale, section] = PAGES[i % PAGES.length];
    const tag = `${mode} ${w}px ${from}→${to} ${page}`;
    const switchTo = async (t) => {
      await click(t, '[data-lang-switch] summary'); await sleep(250);
      await click(t, `[data-lang-switch] a[data-lang=${to}]`); await sleep(2200);
    };
    // 1. At the top, with a stale hash left in the URL: stay at the top of the localized page.
    let t = await open(`${BASE}${pre}${dir(from)}${page}${stale}`, { width: w, height: h, mobile: w < 600 });
    await t.evaluate('localStorage.clear(); scrollTo(0, 0); await new Promise(r => setTimeout(r, 300)); return 1');
    await switchTo(t);
    let s = await state(t);
    expect(s.path === `/${pre}${dir(to)}${page}` && s.lang === to, `${tag}: equivalent localized page (${s.path}, lang ${s.lang})`);
    expect(s.y === 0 && s.hash === '', `${tag}: from the top stays at the top (y=${s.y} of ${s.max}, hash '${s.hash}')`);
    // 2. Back and Forward: each returns to its own page and language, never bounced by the remembered choice.
    await t.evaluate('history.back(); return 1'); await sleep(1800);
    s = await state(t);
    expect(s.path === `/${pre}${dir(from)}${page}` && s.lang === from, `${tag}: Back returns to the ${from} page (${s.path})`);
    expect(s.y < s.max - 40 || s.max < 40, `${tag}: Back does not land at the bottom (y=${s.y} of ${s.max})`);
    await t.evaluate('history.forward(); return 1'); await sleep(1800);
    s = await state(t);
    expect(s.path === `/${pre}${dir(to)}${page}` && s.lang === to, `${tag}: Forward returns to the ${to} page (${s.path})`);
    await t.close();
    // 3. Reading a section mid-page: land on the same section of the localized page, not at the top or the bottom.
    if (!section) continue;
    t = await open(`${BASE}${pre}${dir(from)}${page}`, { width: w, height: h, mobile: w < 600 });
    const ok = await t.evaluate(`localStorage.clear(); const e=document.getElementById(${JSON.stringify(section)}); if(!e||!e.getBoundingClientRect().height) return false;
      scrollTo(0, e.getBoundingClientRect().top + scrollY - 100); await new Promise(r => setTimeout(r, 300)); return true`);
    expect(ok, `${tag}: section #${section} exists and is visible`);
    await switchTo(t);
    s = await state(t);
    const r = await t.evaluate(`const e=document.getElementById(${JSON.stringify(section)}); const b=e.getBoundingClientRect(); return {top: Math.round(b.top), bottom: Math.round(b.bottom)}`);
    expect(s.hash === '#' + section, `${tag}: keeps section #${section} (hash '${s.hash}')`);
    expect(r.top < h - 40 && r.bottom > 64, `${tag}: #${section} is in view after the switch (top ${r.top}, bottom ${r.bottom})`);
    await t.close();
  }
  console.log(failures ? `${failures} of ${checks} checks failed` : `=== language switch: ${checks} checks passed ===`);
  if (failures) process.exitCode = 1;
};
