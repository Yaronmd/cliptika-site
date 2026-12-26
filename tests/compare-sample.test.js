// The Compare demo must show a pair the app would really offer, in every language.
// Mirrors CompareSimilarity.isSuggestable (Halo/Compare/ComparePreviousCopy.swift, 0.9.0): both sides at least two
// non-empty lines, at least 3 shared words and a word-set Jaccard similarity of at least 0.6.
//   node tests/compare-sample.test.js
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert');
const root = path.join(__dirname, '..');
const read = (f) => fs.readFileSync(path.join(root, f), 'utf8');
const raw = read('showcase.js');
const start = raw.indexOf('  const CMP = {') + '  const CMP = '.length;
const CMP = new Function('return ' + raw.slice(start, raw.indexOf('\n  };', start) + 4))();
const words = (t) => new Set(t.toLowerCase().match(/[\p{L}\p{N}\p{M}]+/gu) || []);
const strip = (h) => h.replace(/<br>/g, '\n').replace(/<[^>]+>/g, '').replace(/[\u200e\u200f\u2060]/g, '');
const phone = read('tools/distribution.py').match(/(Team sync: [^\n]*?)<\/p><\/div>/g).map((s) => s.replace(/<\/p><\/div>$/, ''));
assert.strictEqual(phone.length, 2, 'the phone card shows the previous copy and the marked result');

for (const lang of ['en', 'de', 'es', 'ru', 'he']) {
  const side = (k) => CMP[lang].map((line) => line.map((p) => (typeof p === 'string' ? p : p[k])).join('')).join('\n');
  const a = side(0), b = side(1), wa = words(a), wb = words(b);
  const shared = [...wa].filter((w) => wb.has(w)).length, similarity = shared / new Set([...wa, ...wb]).size;
  assert.ok([a, b].every((t) => t.split('\n').filter((l) => l.trim()).length >= 2), lang + ': two lines on each side');
  assert.ok(a !== b && shared >= 3 && similarity >= 0.6, `${lang}: similarity ${similarity.toFixed(2)}; the app would not offer Compare`);
  // the phone card on the homepage shows the same pair
  const t = lang === 'en' ? (k) => k : (k) => JSON.parse(read(`i18n/${lang}.json`)).strings[k];
  assert.strictEqual(strip(t(phone[0])), a, lang + ': phone card, previous copy');
  assert.strictEqual(strip(t(phone[1]).replace(/<del>.*?<\/del> ?/g, '')), b, lang + ': phone card, new copy');
}
console.log('PASS Compare sample: offered by the app\'s own rule and identical on phone and desktop, 5 languages');
