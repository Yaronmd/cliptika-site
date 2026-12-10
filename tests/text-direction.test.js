// Smart Paste text fixes on the 0.7.0 staging site: Fix Keyboard Layout (0.6.0, restored) and Fix Text Direction (0.7.0,
// app D-46/D-47); the approved desktop/mobile architecture; the desktop Organize Folder demo opened in place; the local
// preview server. Run: node tests/text-direction.test.js   (rendering: open tests/text-direction.render.html in a browser)
'use strict';
const fs = require('fs'), path = require('path'), assert = require('assert'), vm = require('vm');
const root = path.join(__dirname, '..');
const read = (f) => fs.readFileSync(path.join(root, f), 'utf8');
let n = 0; const ok = (name, cond) => { assert.ok(cond, name); n += 1; console.log('PASS  ' + name); };
const index = read('index.html'), sp = read('smart-paste.html'), js = read('showcase.js').replace(/\bL\('((?:[^'\\]|\\.)*)'\)/g, "'$1'"),   /* i18n: L('…') wraps the same English labels */ css = read('showcase.css'), wn = read('whats-new.html');
const deployed = read('tools/assemble_site.py').split("FILES = '''")[1].split("'''")[0];   // the published file list
const between = (s, a, b) => { const i = s.indexOf(a); return i < 0 ? '' : s.slice(i, s.indexOf(b, i + a.length)); };
const lines = js.split('\n');

// ---- homepage navigation, responsive showcase and feature-page links
const navD = between(index, '<nav class="nav-links"', '</nav>'), navM = between(index, 'id="mnav"', '</nav>');
const showcase = between(index, 'id="showcase"', '</section>'), csSec = between(index, 'id="capture-stack"', '</section>');
const orgSec = between(index, 'id="organize-folder"', '</section>');
const toolkit = between(index, 'id="work"', '</section>');
for (const nav of [navD, navM]) {
  ok('homepage navigation links to the toolkit and plans in place', /href="#work">Toolkit</.test(nav) && /href="#free-pro"/.test(nav));
}
ok('desktop demos stay on the homepage', !/href="(smart-paste|lens|capture-stack)\.html"/.test(showcase + csSec)
   && /<section class="work showcase d-only" id="showcase"/.test(index)
   && /<section class="work cs-sec d-only" id="capture-stack"/.test(index)
   && /<section class="work org-sec d-only" id="organize-folder"/.test(index));
ok('each toolkit card is one link to its feature page (whole card, desktop and phones), chips stay clickable',
   JSON.stringify([...toolkit.matchAll(/<h3><a class="pillar-link" href="([^"]+)">([^<]+)<\/a><\/h3>/g)].map((m) => m[1] + ' ' + m[2]))
     === JSON.stringify(['capture-stack.html Capture', 'organize-folder.html Organize', 'smart-paste.html Transform', 'quick-visuals.html Create'])
   && /\.pillar-link::after\{[^}]*position:absolute;inset:0/.test(read('qv.css')) && /\.pillar li a\{position:relative;z-index:1\}/.test(read('qv.css'))
   && ['capture-stack.html', 'organize-folder.html', 'smart-paste.html', 'quick-visuals.html', 'lens.html#what-lens-does'].every((url) => toolkit.includes(`href="${url}"`))
   && /<section class="work toolkit" id="work"/.test(index));
ok('feature pages kept, with their nav to every feature page', ['smart-paste.html', 'lens.html', 'capture-stack.html', 'organize-folder.html', 'quick-visuals.html'].every((f) => /<nav class="nav-links"[^]*?href="smart-paste\.html"/.test(read(f))));

// ---- Smart Paste categories: every approved one kept, plus Fix Text (both text fixes)
const ids = [...js.matchAll(/^    \{ id: '([a-z]+)', tab: '([^']+)'/gm)].map((m) => [m[1], m[2]]);
const sp7 = ids.slice(0, 7);
ok('homepage Smart Paste demo: all approved categories in their approved labels and order, plus Fix Text', JSON.stringify(sp7) === JSON.stringify([
  ['json', 'JSON & Developer'], ['case', 'Case & Naming'], ['translate', 'Translate'], ['fixtext', 'Fix Text'], ['lines', 'Lines & Cleanup'], ['links', 'Links & URLs'], ['images', 'Images']])
   && /Demo\(el, el\.dataset\.demo === 'lens' \? LENS : SP, el\.dataset\.demo\)/.test(js) && !/HOME_SP/.test(js));
ok('Smart Paste page: its approved four (Links, Lines, Case, JSON) plus Fix Text', /const pick = \['links', 'fixtext', 'lines', 'case', 'json'\]/.test(js));
const fix = between(js, "    { id: 'fixtext', tab: 'Fix Text',", "    { id: 'lines', tab:");
ok('Fix Text holds two clearly named examples: Wrong keyboard (Fix Keyboard Layout) and Hebrew + English (Fix Text Direction)', /label: 'Wrong keyboard'[\s\S]*fixLayout\(fixIn1, 'he', true\)/.test(fix)
   && /label: 'Hebrew \+ English'[\s\S]*fixDirection/.test(fix) && /cap: 'Typed Hebrew with the English keyboard on\? Fix Keyboard Layout/.test(fix) && /cap: 'A Hebrew message that starts with an English name/.test(fix));
ok('each example shows its own caption', /capEl\.textContent = s\.cap \|\| c\.cap;/.test(js));
ok('deep links open the right example: #fix-keyboard-layout and #fix-text-direction', /const FIX = \{ '#fix-keyboard-layout': 0, '#fix-text-direction': 1 \}/.test(js)
   && /<span class="xp-anchor" id="fix-text-direction" aria-hidden="true"><\/span><span class="xp-anchor" id="fix-keyboard-layout" aria-hidden="true"><\/span>/.test(sp)
   && !!wn);   // 0.8: What's New covers Quick Visuals; the deep links stay on the Smart Paste page
ok('Free list names both fixes with links', /<strong>Text fixes\.<\/strong> Fix Keyboard Layout for text typed on the wrong keyboard \(<a href="#fix-keyboard-layout">try it<\/a>\), and Fix Text Direction for mixed Hebrew and English \(<a href="#fix-text-direction">try it<\/a>\)/.test(sp));

// ---- Fix Keyboard Layout: the site's Apple Hebrew key map turns the sample into real Hebrew
const toHe = new Function(lines.find((l) => l.trim().startsWith('const EN = ')) + '\n' + lines.find((l) => l.trim().startsWith('const toHe = ')) + '\nreturn toHe;')();
ok("Fix Keyboard Layout: 'akuo nv bang' (Hebrew typed on English keys) converts to 'שלום מה נשמע'", /const fixIn1 = 'akuo nv bang'/.test(js) && toHe('akuo nv bang') === 'שלום מה נשמע');
ok('Fix Keyboard Layout row: suggested, To Hebrew, with a Before/After preview; Free', /t: 'Fix Keyboard Layout', s: 'keyboard', suggested,/.test(js) && /\{ t: 'To Hebrew', s: 'keyboard', out: toHe\(input\), fix: 'English → Hebrew'/.test(js)
   && !/t: 'Fix Keyboard Layout'[^\n]*pro: true/.test(js) && !/not shown until it ships/.test(js));

// ---- Fix Text Direction: the app engine's verbatim output, real characters only
const block = between(js, '  const dirIn =', '  // Auto Detect is the suggested row');
const ctx = {}; vm.runInNewContext(block.replace(/const /g, 'var ') + '\nthis.dirIn=dirIn;this.DIR=DIR;', ctx);
const MSG = 'Alex, אפשר לדחות את הפגישה למחר ב-10:30?';   // HaloTextDirectionFixer.fix (develop/0.7.0); U+200F RLM, U+200E LRM
const APP = { auto: '‏' + MSG, rtl: '‏' + MSG, ltr: '‎Alex, אפשר לדחות את הפגישה למחר ב-10:30‏?' };
ok('Fix Text Direction: the approved message', ctx.dirIn === MSG);
ok('every After (Auto Detect / Right to Left / Left to Right) equals the app engine output exactly', ['auto', 'rtl', 'ltr'].every((m) => ctx.DIR[m] === APP[m]));
ok('no fake reversal: After = Before + only U+200E/U+200F', ['auto', 'rtl', 'ltr'].every((m) => ctx.DIR[m].replace(/[‎‏]/g, '') === MSG) && !/[​-‏‪-‮⁦-⁩]/.test(MSG));
ok('suggested Fix Text Direction › Auto Detect first, Right to Left / Left to Right secondary; Free', /t: 'Fix Text Direction', s: 'arrow\.left\.arrow\.right', suggested: true,\s*sub: \[\{ t: 'Auto Detect'[\s\S]*?\{ t: 'Right to Left'[\s\S]*?\{ t: 'Left to Right'/.test(js)
   && !/t: '(Fix Text Direction|Auto Detect|Right to Left|Left to Right)'[^\n]*pro: true/.test(js));
ok('real bidi rendering (dir="auto"), the message field follows the first strong character, boxes align by their own direction', /r\.bidi \? ' dir="auto"'/.test(js) && /ins\.parentElement\.dir = firstStrong\(content\)/.test(js)
   && /s\.bidiIn \? ' dir="auto"'/.test(js) && /\.cmp p\.is-prose\{font:[^}]*text-align:start\}/.test(css));
const DEV = /\.NET|C\+\+|\bJava\b|JavaScript|Python|\bSwift\b|\bJSON\b|\bcode\b|developer|programming|Aroma|Noa|דנה/i;
ok('no developer terms or invented scenes in the Fix Text examples, note or What\'s New item', !DEV.test(fix) && !DEV.test(between(sp, '<p class="m-note xp-note xp-dir-note">', '</p>'))
   && !DEV.test(between(wn, 'id="fix-text-direction"', '</article>')) && !/hotHTML|bd-was|bd-now/.test(js + css));
ok('no universal-compatibility promise', !/\b(every app|all apps|any app|works everywhere|always works)\b/i.test(sp + fix));
// 0.8: the 0.7 What's New entry was replaced; the Smart Paste page's Free list is where this is stated now.
ok("Fix Text Direction stays Free (Smart Paste page, Free list)", /<div class="xp-group"><h3>Free<\/h3><ul>(?:(?!<\/ul>)[\s\S])*Fix Text Direction for mixed Hebrew and English/.test(sp)
   && !/<div class="xp-group xp-pro">(?:(?!<\/ul>)[\s\S])*Fix Text Direction/.test(sp));

// ---- desktop Organize Folder: Before → After always visible (computed by the real planner), full demo in the same card
const ho = read('home-organize.js').replace(/\bL\('((?:[^'\\]|\\.)*)'\)/g, "'$1'"), ocss = read('organize.css'), org = require(path.join(root, 'organize.js'));
ok('section describes previewing moves; its link opens the in-card demo on desktop', /<h3 id="org-band-h">See where your files will go\.<\/h3>/.test(orgSec)
   && /<p>Preview every move, organize your files in one click, and undo when you need to\.<\/p>/.test(orgSec)
   && /<a class="org-cta" href="organize-folder\.html" data-org-expand aria-expanded="false" aria-controls="org-inline"><span data-org-cta-label>Try the interactive demo<\/span><\/a>/.test(orgSec));
ok('Before → After figure is visible by default, with a text alternative; the demo region sits inside the same card, collapsed', /<figure class="org-ba" data-org-ba aria-labelledby="org-ba-desc">/.test(orgSec)
   && /<em>Before<\/em>/.test(orgSec) && /<em>After<\/em>/.test(orgSec) && /<kbd>⌥A<\/kbd><\/span><span>Organize Folder<\/span>/.test(orgSec)
   && /<\/figure>\s*<div class="org-inline" id="org-inline" role="region" aria-label="Organize Folder interactive demo" hidden>/.test(orgSec) && !/org-teaser|org-mini|data-org-close/.test(index));
ok('preview = the real planner on the demo\'s own sample folder (no hand-drawn result)', /const p = O\.plan\(O\.FILES, O\.EXISTING, 'type'\);/.test(ho) && /O\.fileIcon\(f\)/.test(ho) && /p\.groups\.map/.test(ho)
   && !/function plan\(/.test(ho) && /fileIcon: fileIcon, kindFolder: kindFolder, TINT: TINT/.test(read('organize.js')));
const pl = org.plan(org.FILES, org.EXISTING, 'type');
ok('what the preview shows is true: 12 files into 8 folders, Images already there, 3 stay, nothing replaced', pl.stats.files === 12 && pl.groups.length === 8 && pl.groups.find((g) => g.folder === 'Images').isNew === false
   && pl.skipped.length === 3 && pl.moves.every((m) => !m.replaces) && /Nothing replaced · Undo available/.test(ho));
ok('no duplicate demo: markup read from organize-folder.html, run by organize.js; same card, one close control', !/data-org-step/.test(index) && /doc\.querySelector\('\[data-org\]'\)/.test(ho)
   && /script\[src\^="organize\.js"\]/.test(ho) && /\.org-show>\.org-inline\{grid-column:1 \/ -1/.test(ocss) && /\.org-show \.org-card\{border:0/.test(ocss));
ok('the button toggles open/close (label + aria-expanded), Escape closes, focus returns, no history entries; phones use the page', /label\.textContent = open \? 'Close the demo' : 'Try the interactive demo'/.test(ho)
   && /cta\.setAttribute\('aria-expanded', String\(open\)\)/.test(ho) && /e\.key === 'Escape'/.test(ho) && /cta\.focus\(\{ preventScroll: true \}\)/.test(ho)
   && /if \(phone\.matches\) return;/.test(ho) && !/pushState|replaceState|location\.hash\s*=/.test(ho));
ok('organize.js and home-organize.js load on the homepage and are deployed', /<script src="organize\.js\?v=[\w-]+" defer><\/script>\s*<script src="home-organize\.js\?v=[\w-]+" defer><\/script>/.test(index) && /home-organize\.js/.test(deployed) && /organize\.js/.test(deployed));
ok('reduced motion: no settle animation and no open animation', /@media\(prefers-reduced-motion:no-preference\)\{\n  \.org-show\.is-ready/.test(ocss) && /if \(!calm\(\) && 'IntersectionObserver' in window\)/.test(ho)
   && /@media\(prefers-reduced-motion:no-preference\)\{\.org-inline:not\(\[hidden\]\)\{animation:org-in/.test(css));

// ---- local preview server (stale homepage): no-cache, Clear-Site-Data on pages, both loopback addresses, never deployed
const srv = read('tools/serve-local.py');
ok('preview server: no-cache, Clear-Site-Data on pages, listens on 127.0.0.1 and ::1, not deployed', /send_header\('Cache-Control', 'no-cache'\)/.test(srv)
   && /send_header\('Clear-Site-Data', '"cache"'\)/.test(srv) && /\('127\.0\.0\.1', port\)/.test(srv) && /\('::1', port\)/.test(srv) && !/tools\//.test(deployed));

// ---- housekeeping
ok('shared CSS/JS cache keys identical on every page that loads them', new Set(fs.readdirSync(root).filter((f) => f.endsWith('.html')).map((f) => (read(f).match(/showcase\.js\?v=[\w-]+/) || [''])[0]).filter(Boolean)).size === 1
   && new Set(fs.readdirSync(root).filter((f) => f.endsWith('.html')).map((f) => (read(f).match(/showcase\.css\?v=[\w-]+/) || [''])[0]).filter(Boolean)).size === 1);
ok('render check page is noindex and never deployed', /<meta name="robots" content="noindex">/.test(read('tests/text-direction.render.html')) && !/tests\//.test(deployed));
console.log(`=== Smart Paste text fixes + site architecture: ${n} passed ===`);
