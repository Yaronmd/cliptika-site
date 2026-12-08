// Launch-readiness browser QA in headless Chrome: every page in every language, desktop/tablet/phone, in the
// coming-soon site and the local launch preview (_preview/launch/). Checks horizontal overflow, console and network
// errors, broken internal links, lang/dir, the Release History state, and that no download/checkout link exists
// before launch. SHOTS=<dir> also saves review screenshots. Run through tests/launch-qa.test.mjs.
import { readFileSync } from 'node:fs';
import path from 'node:path';

const BASE = process.env.BASE, SHOTS = process.env.SHOTS;
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');
const cfg = JSON.parse(readFileSync(path.join(ROOT, 'i18n/languages.json'), 'utf8'));
const MODES = [['coming-soon', ''], ['launch', '_preview/launch/']];
const WIDTHS = [[1440, 900], [768, 1024], [390, 844]];
let failures = 0, checks = 0;
const expect = (cond, msg) => { checks++; if (!cond) { failures++; console.log('FAIL', msg); } };
const linkOK = new Map();

export default async ({ open, sleep }) => {
  for (const [mode, pre] of MODES) for (const [w, h] of WIDTHS) for (const lang of cfg.languages) for (const page of cfg.pages) {
    const url = `${BASE}${pre}${lang.path}${page}`;
    const tag = `${mode} ${w}px ${lang.code}/${page}`;
    const t = await open(url, { width: w, height: h, mobile: w < 600 });
    const r = await t.evaluate(`
      const d = document.documentElement;
      const wide = [...document.querySelectorAll('body *')].filter((e) => { const b = e.getBoundingClientRect(); return b.width && b.right > innerWidth + 1 && getComputedStyle(e).position !== 'fixed' && !e.closest('[hidden],.sr-only,.skip,.qvw,.sc-stage,.cs-win') }).slice(0, 3).map((e) => e.tagName + '.' + e.className);
      const links = [...new Set([...document.querySelectorAll('a[href]')].map((a) => a.href).filter((u) => u.startsWith(location.origin)).map((u) => u.split('#')[0]))];
      return { lang: d.lang, dir: d.dir, overflow: d.scrollWidth - innerWidth, layout: innerWidth, wide, links,
        dl: document.querySelectorAll('[data-umami-event="download_click"],[data-umami-event="download_previous_click"]').length,
        buy: document.querySelectorAll('[data-umami-event="buy_click"]').length,
        rows: document.querySelectorAll('.rh-item').length, empty: !!document.querySelector('.rh-empty'),
        notes: document.querySelector('.rh-notes li')?.textContent || '' }`);
    expect(r.lang === lang.hreflang && (r.dir || 'ltr') === lang.dir, `${tag}: lang/dir ${r.lang}/${r.dir}`);
    expect(r.overflow <= 1, `${tag}: horizontal overflow ${r.overflow}px ${r.wide.join(' ')}`);
    // a phone widens the layout viewport to fit content that cannot shrink, so overflow alone reads 0: check the width too
    expect(r.layout <= w, `${tag}: layout is ${r.layout}px wide on a ${w}px screen ${r.wide.join(' ')}`);
    expect(!t.errors.length, `${tag}: errors ${t.errors.join(' | ')}`);
    if (mode === 'coming-soon') expect(r.dl === 0 && r.buy === 0, `${tag}: no download/checkout before launch (${r.dl}/${r.buy})`);
    else expect(r.dl > 0, `${tag}: launch offers the download`);
    if (page === 'releases.html') {
      if (mode === 'coming-soon') expect(r.empty && r.rows === 0, `${tag}: coming soon lists no version`);
      else expect(r.rows === 1 && r.notes.length > 5, `${tag}: one version with its notes (${r.rows}, "${r.notes.slice(0, 30)}")`);
    }
    if (w === 1440) for (const u of r.links) {
      if (!linkOK.has(u)) linkOK.set(u, (await fetch(u.replace(/^http:\/\/[^/]+\//, BASE))).ok);
      expect(linkOK.get(u), `${tag}: broken link ${u}`);
    }
    if (SHOTS && w !== 768 && ((lang.code === 'en' && ['releases.html', 'download.html', 'support.html', 'lens.html', 'terms.html'].includes(page))
        || (lang.code === 'he' && ['releases.html', 'support.html', 'terms.html'].includes(page)) || (lang.code === 'de' && page === 'releases.html'))) {
      await t.shot(`${SHOTS}/${mode}-${lang.code}-${page.replace('.html', '')}-${w}.png`, true);
    }
    await t.close();
  }
  // Launch offer (the preview starts it today): offer shown, regular price hidden; at data-offer-ends site.js swaps them
  for (const lang of cfg.languages) for (const [page, sel] of [['index.html', '.plan-buy'], ['download.html', '.dl-pro-buy']]) for (const [w, h] of [[1440, 900], [390, 844]]) {
    const tag = `offer ${w}px ${lang.code}/${page}`;
    const o = await open(`${BASE}_preview/launch/${lang.path}${page}`, { width: w, height: h, mobile: w < 600 });
    const vis = (q) => `[...document.querySelectorAll('${q}')].filter((e) => e.offsetParent).length`;
    const before = await o.evaluate(`document.querySelector('${sel}').scrollIntoView({block: 'center'}); return { offer: ${vis('.plan-offer')}, regular: ${vis('.plan-regular')}, text: document.querySelector('${sel} .plan-offer-note')?.textContent || '' }`);
    expect(before.offer === 1 && before.regular === 0 && /\$14\.99|\$19\.99/.test(before.text) === true, `${tag}: offer visible, regular hidden (${JSON.stringify(before)})`);
    if (SHOTS && (lang.code === 'en' || lang.code === 'he' || (lang.code === 'de' && w === 390))) { await sleep(300); await o.shot(`${SHOTS}/launch-${lang.code}-offer-${page.replace('.html', '')}-${w}.png`); }
    const after = await o.evaluate(`document.querySelectorAll('[data-offer-ends]').forEach((e) => e.setAttribute('data-offer-ends', '2000-01-01T00:00:00Z'));
      eval(await (await fetch('${BASE}site.js')).text()); return { offer: ${vis('.plan-offer')}, regular: ${vis('.plan-regular')}, price: document.querySelector('${sel} .plan-regular strong')?.textContent }`);
    expect(after.offer === 0 && after.regular === 1 && after.price === '$19.99', `${tag}: regular price after the offer ends (${JSON.stringify(after)})`);
    expect(!o.errors.length, `${tag}: errors ${o.errors.join(' | ')}`);
    await o.close();
  }
  // Localized 404 (GitHub Pages serves /404.html for any missing address; tools/serve-local.py does the same)
  for (const [addr, want, storage] of [['no-such-page', 'en'], ['de/old/page.html', 'de'], ['he/missing.html', 'he'], ['es/x', 'es'],
    ['ru/nope.html', 'ru'], ['missing-root.html', 'he', 'he']]) for (const [w, h] of [[1440, 900], [390, 844]]) {
    const tag = `404 ${w}px /${addr}${storage ? ' (saved ' + storage + ')' : ''}`;
    const res = await fetch(BASE + addr);
    expect(res.status === 404, `${tag}: HTTP ${res.status}`);
    const o = await open(BASE + addr, { width: w, height: h, mobile: w < 600, storage });
    const r = await o.evaluate(`const on = [...document.querySelectorAll('[data-nf]')].filter((s) => s.offsetParent);
      return { lang: document.documentElement.lang, dir: document.documentElement.dir, shown: on.map((s) => s.dataset.nf), layout: innerWidth,
        robots: document.querySelector('meta[name=robots]')?.content, links: [...document.querySelectorAll('a[href^="/"]')].filter((a) => a.offsetParent).map((a) => a.getAttribute('href')),
        home: document.querySelector('[data-nf-home]').getAttribute('href') }`);
    const dir = want === 'he' ? 'rtl' : 'ltr', pre = want === 'en' ? '/' : `/${want}/`;
    expect(r.lang === want && r.dir === dir && r.shown.join() === want, `${tag}: ${want} shown (${JSON.stringify(r.shown)} ${r.lang}/${r.dir})`);
    expect(r.robots === 'noindex' && r.layout <= w && r.home === pre, `${tag}: noindex, fits, home ${r.home}`);
    for (const u of r.links) {
      if (!linkOK.has(u)) linkOK.set(u, (await fetch(BASE + u.slice(1))).ok);
      expect(linkOK.get(u), `${tag}: broken link ${u}`);
    }
    const errs = o.errors.filter((e) => !e.endsWith('/' + addr));   // the page itself answers 404 by design
    expect(!errs.length, `${tag}: errors ${errs.join(' | ')}`);
    if (SHOTS && w === 390 && (want === 'he' || want === 'de') && !storage) await o.shot(`${SHOTS}/404-${want}-390.png`);
    if (storage) await o.evaluate(`localStorage.removeItem('cliptika.lang'); return 1`);   // the profile is shared with later checks
    await o.close();
  }
  // Dark mode and keyboard on the launched Release History
  const t = await open(`${BASE}_preview/launch/releases.html`, { width: 1440, height: 900, scheme: 'dark' });
  if (SHOTS) await t.shot(`${SHOTS}/launch-en-releases-dark-1440.png`, true);
  const focus = [];
  for (let i = 0; i < 14; i++) { await t.s('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 }); await t.s('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 }); await sleep(40); focus.push(await t.evaluate('const e=document.activeElement; return e.tagName + (e.className ? "." + e.className : "") + ":" + (e.textContent||"").trim().slice(0,24)')); }
  expect(focus.some((f) => f.startsWith('A.text-link:Download')), `keyboard reaches the Release History download link (${focus.join(' / ')})`);
  expect(!t.errors.length, `dark releases errors ${t.errors.join(' | ')}`);
  await t.close();
  console.log(failures ? `${failures} of ${checks} checks failed` : `=== launch QA: ${checks} checks passed ===`);
  if (failures) process.exitCode = 1;
};
