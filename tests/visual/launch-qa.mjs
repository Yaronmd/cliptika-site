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
      return { lang: d.lang, dir: d.dir, overflow: d.scrollWidth - innerWidth, wide, links,
        dl: document.querySelectorAll('[data-umami-event="download_click"],[data-umami-event="download_previous_click"]').length,
        buy: document.querySelectorAll('[data-umami-event="buy_click"]').length,
        rows: document.querySelectorAll('.rh-item').length, empty: !!document.querySelector('.rh-empty'),
        notes: document.querySelector('.rh-notes li')?.textContent || '' }`);
    expect(r.lang === lang.hreflang && (r.dir || 'ltr') === lang.dir, `${tag}: lang/dir ${r.lang}/${r.dir}`);
    expect(r.overflow <= 1, `${tag}: horizontal overflow ${r.overflow}px ${r.wide.join(' ')}`);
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
    if (SHOTS && w !== 768 && ((lang.code === 'en' && ['releases.html', 'download.html', 'support.html', 'lens.html'].includes(page))
        || (lang.code === 'he' && ['releases.html', 'support.html'].includes(page)) || (lang.code === 'de' && page === 'releases.html'))) {
      await t.shot(`${SHOTS}/${mode}-${lang.code}-${page.replace('.html', '')}-${w}.png`, true);
    }
    await t.close();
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
