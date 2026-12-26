// Site navigation: every menu label opens its own page, on every page in every language, and only the current page is marked.
//   node tests/navigation.test.js
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert');
const root = path.join(__dirname, '..');
const cfg = JSON.parse(fs.readFileSync(path.join(root, 'i18n/languages.json'), 'utf8'));
const HOME = ['#work', 'index.html#free-pro', 'privacy.html', 'support.html'];   // the homepage lists its own sections first
const WANT = ['smart-paste.html', 'lens.html', 'capture-stack.html', 'index.html#free-pro', 'privacy.html', 'support.html'];
for (const lang of cfg.languages) for (const page of cfg.pages) {
  const h = fs.readFileSync(path.join(root, lang.path, page), 'utf8'), at = `${lang.code}/${page}`;
  for (const re of [/<nav class="mnav"[^>]*>(.*?)<\/nav>/s, /<nav class="nav-links"[^>]*>(.*?)<\/nav>/s]) {
    const nav = h.match(re);
    if (!nav && re.source.includes('mnav')) continue;
    assert.ok(nav, at + ': navigation');
    const links = [...nav[1].matchAll(/<a href="([^"]+)"([^>]*)>/g)].map((m) => [m[1], m[2]]).filter(([u]) => u !== 'index.html');
    assert.deepStrictEqual(links.map(([u]) => (u === '#free-pro' ? 'index.html#free-pro' : u)), page === 'index.html' ? HOME : WANT, at + ': menu targets');
    for (const [u, attrs] of links) assert.strictEqual(/aria-current="page"/.test(attrs), u === page, `${at}: aria-current on ${u}`);
  }
}
console.log('PASS navigation: menu targets and current page, all pages and languages');
