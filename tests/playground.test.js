// The Playground section (gated): seven lessons in the design's order, consistent with the feature switch, in the catalog of every language.
//   node tests/playground.test.js
const { execFileSync } = require('node:child_process'), fs = require('node:fs'), path = require('node:path'), assert = require('node:assert');
const root = path.join(__dirname, '..');
const html = execFileSync('python3', ['-c', 'import sys; sys.path.insert(0, "tools"); import playground_block as p; print(p.html())'], { cwd: root, encoding: 'utf8' });
const all = (re) => [...html.matchAll(re)].map((m) => m[1]);
const ORDER = ['smart-paste', 'lens', 'history', 'compare', 'quick-visuals', 'capture-stack', 'organize-folder'];
assert.deepStrictEqual(all(/data-pg-lesson="([^"]+)"/g), ORDER, 'lessons');
const cards = all(/class="pg-card" data-pg-open="([^"]+)"/g);
assert.deepStrictEqual(cards, ORDER, 'cards');
for (const id of all(/data-pg-open="([^"]+)"/g)) assert.ok(ORDER.includes(id), 'opens ' + id);
assert.strictEqual(all(/(<div class="pg-lesson"[^>]* hidden>)/g).length, ORDER.length, 'lessons start hidden');
// switched off in release.json: nothing of it on any published page
const on = (JSON.parse(fs.readFileSync(path.join(root, 'release.json'), 'utf8')).features || {}).playground === true;
const cfg = JSON.parse(fs.readFileSync(path.join(root, 'i18n/languages.json'), 'utf8'));
for (const l of cfg.languages) {
  const home = fs.readFileSync(path.join(root, l.path, 'index.html'), 'utf8');
  assert.strictEqual(home.includes('data-pg-home'), on, l.code + ': section follows the switch');
  assert.strictEqual((home.match(/href="#playground">/g) || []).length > 0, on, l.code + ': links follow the switch');
}
console.log('PASS playground: seven lessons, links and switch, ' + cfg.languages.length + ' languages');
