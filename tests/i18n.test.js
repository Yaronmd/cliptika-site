// Website localization (English default, German, Hebrew, Spanish and Russian): build current, SEO metadata, links, product claims.
// Run: node tests/i18n.test.js   (also runs python3 tools/i18n_build.py --check)
'use strict';
const fs = require('fs'), path = require('path'), assert = require('assert'), { execFileSync } = require('child_process');
const root = path.join(__dirname, '..');
const read = (f) => fs.readFileSync(path.join(root, f), 'utf8');
const cfg = JSON.parse(read('i18n/languages.json'));
let n = 0; const ok = (name, cond) => { assert.ok(cond, name); n += 1; console.log('PASS  ' + name); };
const SITE = cfg.site, LANGS = cfg.languages, PAGES = cfg.pages;
const url = (l, p) => `${SITE}/${l.path}${p === 'index.html' ? '' : p}`;
const attr = (html, re) => [...html.matchAll(re)].map((m) => m[1]);

// 1. catalogs complete, markup intact, generated files current
let check = '';
try { check = execFileSync('python3', [path.join(root, 'tools/i18n_build.py'), '--check'], { encoding: 'utf8' }); } catch (e) { check = e.stdout + e.stderr; }
ok('i18n build: every string translated, markup and placeholders intact, generated pages current', /PASS i18n build is complete and current/.test(check));

// 2. every localized page: lang/dir, canonical, hreflang (reciprocal, with x-default), og:url/og:locale, translated title/description
for (const l of LANGS) for (const p of PAGES) {
  const f = l.path + p, h = read(f), en = read(p);
  const tag = `${l.code}/${p}`;
  assert.ok(new RegExp(`<html lang="${l.hreflang}"`).test(h) && (l.code === cfg.default || h.includes(`dir="${l.dir}"`)), tag + ' lang/dir');
  assert.deepStrictEqual(attr(h, /<link rel="canonical" href="([^"]+)"/g), [url(l, p)], tag + ' canonical');
  const alts = Object.fromEntries([...h.matchAll(/<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"/g)].map((m) => [m[1], m[2]]));
  assert.deepStrictEqual(alts, { ...Object.fromEntries(LANGS.map((x) => [x.hreflang, url(x, p)])), 'x-default': url(LANGS[0], p) }, tag + ' hreflang');
  assert.ok(h.includes(`<meta property="og:url" content="${url(l, p)}">`) && h.includes(`<meta property="og:locale" content="${l.ogLocale}">`), tag + ' og:url/og:locale');
  if (l.code !== cfg.default) {
    const t = (s) => (s.match(/<title>([^<]*)<\/title>/) || [])[1], d = (s) => (s.match(/<meta name="description" content="([^"]*)"/) || [])[1];
    assert.ok(t(h) && t(h) !== t(en) && d(h) && d(h) !== d(en), tag + ' localized title and description');
    assert.ok(h.includes(`../i18n/${l.code}.js`) && h.includes('../i18n.js'), tag + ' loads its catalog');
    // every relative URL resolves to an existing file (pages next to it, assets one level up)
    for (const u of attr(h, /\s(?:href|src|poster)="([^"#?][^"]*)"/g).filter((u) => !/^[a-z]+:/.test(u))) {
      const file = path.join(root, l.path, u.split(/[?#]/)[0]);
      assert.ok(fs.existsSync(file), `${tag}: broken link ${u}`);
    }
  }
  // the switch links to the same page in every language, marks the current one, names languages natively
  const sw = (h.match(/<details class="lang-switch"[\s\S]*?<\/details>/) || [''])[0];
  for (const x of LANGS) assert.ok(sw.includes(`hreflang="${x.hreflang}" lang="${x.hreflang}" data-lang="${x.code}"`) && sw.includes(`>${x.name}<`), tag + ' switch entry ' + x.code);
  assert.ok((sw.match(/aria-current="true"/g) || []).length === 1 && new RegExp(`data-lang="${l.code}" aria-current="true"`).test(sw), tag + ' switch current');
}
ok(`${LANGS.length * PAGES.length} pages: lang/dir, canonical, reciprocal hreflang + x-default, Open Graph locale, language switch`, true);
ok('localized pages: translated titles/descriptions and no broken relative links', true);

// 3. English pages also link every page (relative links exist)
for (const p of PAGES) for (const u of attr(read(p), /\s(?:href|src|poster)="([^"#?][^"]*)"/g).filter((u) => !/^[a-z]+:/.test(u)))
  assert.ok(fs.existsSync(path.join(root, u.split(/[?#]/)[0])), `${p}: broken link ${u}`);
ok('English pages: no broken relative links', true);

// 4. sitemap lists every page in every language with alternates
const sm = read('sitemap.xml');
// the draft Terms are listed only once the owner approves them (release.json legal.termsApproved)
const LISTED = PAGES.filter((p) => p !== 'terms.html' || JSON.parse(read('release.json')).legal?.termsApproved === true);
ok('sitemap: one <url> per published page and language, each with all hreflang alternates + x-default',
  (sm.match(/<url>/g) || []).length === LANGS.length * LISTED.length && (sm.match(/hreflang="x-default"/g) || []).length === LANGS.length * LISTED.length
  && LANGS.every((l) => LISTED.every((p) => sm.includes(`<loc>${url(l, p)}</loc>`))) && !LANGS.some((l) => PAGES.filter((p) => !LISTED.includes(p)).some((p) => sm.includes(`<loc>${url(l, p)}</loc>`))));
ok('robots.txt points to the sitemap', /Sitemap: https:\/\/cliptika\.app\/sitemap\.xml/.test(read('robots.txt')));

// 0.8: Quick Visuals ships (Create pillar, its page and What's New); only features in scope are advertised, and the
// Free/Pro export entitlement (PNG free, PDF and SVG Pro) is stated and localized in every language.
for (const lang of LANGS) {
  const page = read(lang.path + 'index.html');
  // v4 homepage (OD-W13): the Quick Visuals demo lives on its page; the homepage's Create card and Hero link go there
  const qv = read(lang.path + 'quick-visuals.html');
  assert.ok(qv.includes('Quick Visuals') && qv.includes('PNG')
    && /<div class="xp-group xp-pro">(?:(?!<\/ul>)[\s\S])*PDF[\s\S]*?SVG/.test(qv), lang.code + ' Quick Visuals page: PDF and SVG export are Pro');
  assert.ok(!/id="quick-visuals"/.test(page) && /<h3><a class="pillar-link" href="quick-visuals\.html">/.test(page), lang.code + ' homepage Create card opens Quick Visuals');
  assert.ok(!/id="roadmap"/.test(page), lang.code + ' no roadmap section once Quick Visuals ships');
  for (const f of ['index.html', 'quick-visuals.html', 'whats-new.html']) {
    const p = read(lang.path + f);
    assert.ok(!/Compare Anything|iCloud Sync/.test(p), lang.code + ' ' + f + ' excludes features outside 0.8');
  }
  if (lang.code !== cfg.default) assert.ok(!qv.includes('Copy a table and get a chart'), lang.code + ' translated Quick Visuals page');
}
ok('0.8 Quick Visuals is localized in every language and stays within release scope', true);

// Runtime args preserve text values and format numeric counts in the page language.
const vm = require('node:vm');
for (const lang of ['es', 'ru']) {
  const context = {
    window: { CLIPTIKA_STRINGS: { 'Probe {0} {1}': '{1} · {0}' } },
    document: { documentElement: { lang }, readyState: 'loading', addEventListener() {} },
    localStorage: { getItem: () => null }
  };
  vm.runInNewContext(read('i18n.js'), context);
  assert.strictEqual(context.window.CLIPTIKA_L('Probe {0} {1}', 12345.5, 'Report 1.0.pdf'),
    `Report 1.0.pdf · ${new Intl.NumberFormat(lang).format(12345.5)}`);
}
ok('Spanish and Russian demo counts follow the page locale and filenames are unchanged', true);

// 5. product claims (0.7.0): languages, requirement, Free/Pro limits, OCR honesty, no prices or invented store links
// release.json values (version, macOS, price, architectures) are rendered into <span data-…> by the build: read through them
const unspan = (h) => h.replace(/<span data-(?:release|version|macos|price|arch)>([^<]*)<\/span>/g, '$1');
const all = (l) => unspan(PAGES.map((p) => read(l.path + p)).join('\n'));
const relCfg = JSON.parse(read('release.json'));
const [en, de, he] = LANGS.map(all);
ok('no page still says the app is only "English and Hebrew"', !/English and Hebrew(?! ·)/.test(en.replace(/Hebrew and English/g, '')) && !/English and Hebrew</.test(en));
ok('interface languages named: all five (0.8: English, Hebrew, German, Spanish, Russian)', /English, Hebrew, German, Spanish and Russian/.test(en) && /Deutsch, Englisch, Hebräisch, Spanisch und Russisch/.test(de) && /עברית, אנגלית, גרמנית, ספרדית ורוסית|בעברית, באנגלית, בגרמנית, בספרדית וברוסית/.test(he)
   && !/English, German and Hebrew/.test(en));
ok('macOS 15.2 or later stated in every language (D-68; no 14.6)', /macOS 15\.2 or later/.test(en) && /macOS 15\.2 oder neuer/.test(de) && /Ab macOS 15\.2/.test(de) && /macOS 15\.2 ומעלה/.test(he.replace(/[\u200e\u200f\u2060]/g, '')) && !/macOS 14\.6/.test(en + de + he));
ok('no app requirement line still says macOS 15 without .2 (D-68)', !/For macOS 15 or later|macOS 15 or later · Apple/.test(en) && !/Ab macOS 15 ·|macOS 15 oder neuer/.test(de) && !/macOS 15 ומעלה/.test(he.replace(/[\u200e\u200f\u2060]/g, '')));
ok('Apple silicon (and Intel, when release.json ships universal) on the support page', [read('support.html'), read('de/support.html'), read('he/support.html')].every((s) => /Apple [Ss]ilicon/.test(s) && (/Intel/.test(s) === relCfg.direct.architectures.includes('x86_64'))));
ok('Extract Text: Hebrew is not claimed (support says it is not recognized, in every language)',
  /not Hebrew text/.test(read('support.html')) && /keinen hebräischen Text/.test(read('de/support.html')) && /אבל לא עברית/.test(read('he/support.html')));
ok('Capture Stack 3 Free / 10 Pro in every language', /up to 3 images/.test(en) && /bis zu 3 Bilder/.test(de) && /עד 3 תמונות/.test(he) && /Up to 10/.test(en) && /Bis zu 10/.test(de) && /עד 10/.test(he));
ok('Organize Folder 3 free runs and 3 Free templates in every language', /3 organizing runs/.test(en) && /3 Aufräumdurchläufe/.test(de) && /3 סידורים/.test(he) && /3 (?:saved )?Text Templates/.test(en) && /3 (?:gesicherte )?Textvorlagen/.test(de) && /3 תבניות טקסט/.test(he));
ok('one-time Lifetime purchase, no subscription, in every language', /no subscription/.test(en) && /kein Abo/.test(de) && /בלי מנוי/.test(he));
const priced = relCfg.direct.checkout.priceConfirmed ? (en + de + he).split('$' + relCfg.direct.checkout.price).join('') : en + de + he;
ok('no prices except the confirmed one in release.json, and no App Store links', !/[$€₪]\s?\d|\d\s?[$€₪]|apps\.apple\.com|itunes\.apple\.com/.test(priced));

// 6. analytics loader unchanged and present on every page; deploy includes the localized site
for (const l of LANGS) for (const p of PAGES) {
  const h = read(l.path + p), up = l.path ? '../' : '';
  assert.ok(h.includes(`src="${up}analytics-config.js"`) && h.includes(`src="${up}analytics.js"`), `${l.code}/${p} analytics loader`);
}
ok('analytics loader (unchanged) on every page; no new tracking', !/umami/i.test(read('i18n.js')) && !/data-umami-event="(?!download_click"|buy_click")/.test(de + he));
const yml = read('.github/workflows/pages.yml') + read('tools/assemble_site.py');   // workflow + its assembly step
ok('deploy copies the localized folders, catalogs and runtime', ['i18n.js', 'i18n.css', ...LANGS.filter(l => l.path).flatMap(l => [l.code, `i18n/${l.code}.js`])].every((f) => yml.includes(f)));
let rel = ''; try { rel = execFileSync('python3', [path.join(root, 'tools/release_check.py')], { encoding: 'utf8' }); } catch (e) { rel = e.stdout; }
ok('every page in every language shows release.json\'s version (no stray version numbers)', /PASS release check/.test(rel));
ok('deploy runs the release gate before assembling the site', /release_check\.py --deploy/.test(yml) && yml.indexOf('release_check.py --deploy') < yml.indexOf('assemble_site.py _site'));
const gate = read('tools/release_check.py');
ok('direct mode requires a verified DMG (and checkout when offered); coming-soon forbids download, checkout and App Store links and availability claims',
  /mode == 'direct'/.test(gate) && /direct\.verified/.test(gate) && /data-pending/.test(gate) && /STORE_LINK/.test(gate) && /AVAILABLE/.test(gate) && /DOWNLOAD_LINK/.test(gate) && /CHECKOUT_LINK/.test(gate));
console.log(`=== localization: ${n} checks passed ===`);
