// Fix Text Direction on the 0.7.0 staging site (app D-46/D-47): navigation, demo data, accuracy and messaging.
// Run: node tests/text-direction.test.js   (rendering is checked in a browser: open tests/text-direction.render.html)
'use strict';
const fs = require('fs'), path = require('path'), assert = require('assert'), vm = require('vm');
const root = path.join(__dirname, '..');
const read = (f) => fs.readFileSync(path.join(root, f), 'utf8');
let n = 0; const ok = (name, cond) => { assert.ok(cond, name); n += 1; console.log('PASS  ' + name); };
const index = read('index.html'), sp = read('smart-paste.html'), js = read('showcase.js'), css = read('showcase.css'), wn = read('whats-new.html');
const between = (s, a, b) => { const i = s.indexOf(a); return i < 0 ? '' : s.slice(i, s.indexOf(b, i + a.length)); };

// ---- navigation: desktop and mobile routes to the feature page and the demo
const navD = between(index, '<nav class="nav-links"', '</nav>'), navM = between(index, 'id="mnav"', '</nav>');
const showcase = between(index, 'id="showcase"', '</section>'), csSec = between(index, 'id="capture-stack"', '</section>');
ok('desktop nav keeps the in-page Smart Paste anchor (design unchanged)', /href="#smart-paste">Smart Paste</.test(navD));
ok('desktop homepage: Smart Paste demo card links to the feature page', /class="sc-card" id="smart-paste"[\s\S]*?<a class="text-link sc-more" href="smart-paste\.html">More about Smart Paste →<\/a>/.test(showcase));
ok('desktop homepage: Lens card and Capture Stack link to their pages (consistent)', /href="lens\.html">More about Lens →/.test(showcase) && /href="capture-stack\.html">More about Capture Stack →/.test(csSec));
ok('desktop links live in desktop-only sections (phones keep their simplified homepage)', /<section class="work showcase d-only"/.test(index) && /<section class="work cs-sec d-only"/.test(index));
ok('mobile: menu and Features list still go to the Smart Paste page', /href="smart-paste\.html"/.test(navM) && /<li><a class="mf-row" href="smart-paste\.html">/.test(index));
ok('feature pages: nav links to smart-paste.html', ['lens.html', 'capture-stack.html', 'organize-folder.html', 'smart-paste.html'].every((f) => /<nav class="nav-links"[^]*?href="smart-paste\.html"/.test(read(f))));
ok("What's New and the Free list deep-link to the demo", /smart-paste\.html#fix-text-direction/.test(wn) && /<a href="#fix-text-direction">Try it<\/a>/.test(sp));
ok('deep link: an anchor above the demo, and the page opens the Hebrew + English tab for it', /<span class="xp-anchor" id="fix-text-direction" aria-hidden="true"><\/span>\s*<article class="sc-card"[^>]*data-demo-explore/.test(sp)
   && /location\.hash === '#fix-text-direction'/.test(js) && /\{ start: wantsDirection\(\) \? 'direction' : null \}/.test(js) && /addEventListener\('hashchange', \(\) => \{ if \(wantsDirection\(\)\)/.test(js));
ok('discoverable without its name: a "Hebrew + English" tab in BOTH the homepage and the feature-page demo', /id: 'direction', tab: 'Hebrew \+ English'/.test(js)
   && /Demo\(el, el\.dataset\.demo === 'lens' \? LENS : SP/.test(js) && /const pick = \['links', 'direction', 'lines', 'case', 'json'\]/.test(js));
ok('no new homepage section and no duplicate long demo', (index.match(/<section /g) || []).length === 9 && !/Fix Text Direction/.test(index) && !/class="xps xtd"/.test(sp) && !fs.existsSync(path.join(root, 'direction-demo.js'))
   && !/direction-demo/.test(read('.github/workflows/pages.yml')));

// ---- demo data: the app engine's verbatim output, real characters only
const block = between(js, '  const dirIn1 =', '  const dirRows');
const ctx = {}; vm.runInNewContext(block.replace(/const /g, 'var ') + '\nthis.dirIn1=dirIn1;this.dirIn2=dirIn2;this.DIR=DIR;', ctx);
const APP = {   // HaloTextDirectionFixer.fix (develop/0.7.0), U+200F = RLM, U+200E = LRM
  'בפרויקט החדש נעבוד עם .NET ו-C++, לא עם Java.': { auto: '‏בפרויקט החדש נעבוד עם ‎.NET ו-C++‎, לא עם Java.', rtl: '‏בפרויקט החדש נעבוד עם ‎.NET ו-C++‎, לא עם Java.', ltr: '‎בפרויקט החדש נעבוד עם .NET ו-C++, לא עם Java.' },
  'Cliptika עובדת מצוין עם .NET ו-C++.': { auto: '‏Cliptika עובדת מצוין עם ‎.NET ו-C++‎.', rtl: '‏Cliptika עובדת מצוין עם ‎.NET ו-C++‎.', ltr: '‎Cliptika עובדת מצוין עם .NET ו-C++.' } };
ok('two realistic samples: Hebrew message with .NET, C++ and Java; one starting in English', ctx.dirIn1 in APP && ctx.dirIn2 in APP && /\.NET/.test(ctx.dirIn1) && /C\+\+/.test(ctx.dirIn1) && /^Cliptika/.test(ctx.dirIn2));
ok('every After string (Auto Detect / Right to Left / Left to Right) equals the app engine output exactly', Object.keys(APP).every((k) => ['auto', 'rtl', 'ltr'].every((m) => ctx.DIR[k][m] === APP[k][m])));
ok('no fake reversal: After = Before + only U+200E/U+200F; Before has no invisible characters', Object.keys(APP).every((k) => ['auto', 'rtl', 'ltr'].every((m) => ctx.DIR[k][m].replace(/[‎‏]/g, '') === k) && !/[​-‏‪-‮⁦-⁩]/.test(k)));
ok('highlights are <mark> only (no dir, no unicode-bidi), so they cannot move a glyph', /<mark class="\$\{cls\}">/.test(js) && !/mark\.bd-[a-z]+\{[^}]*(unicode-bidi|direction)/.test(css));
ok('preview and pasted text use real bidi (dir="auto"), the message field follows the first strong character', /r\.bidi \? ' dir="auto"'/.test(js) && /ins\.dir = 'auto'/.test(js) && /ins\.parentElement\.dir = firstStrong\(content\)/.test(js) && /s\.bidiIn \? ' dir="auto"'/.test(js));

// ---- interaction: one obvious action, Auto Detect default, modes secondary
ok('one suggested action first: Fix Text Direction › Auto Detect, then Right to Left / Left to Right', /t: 'Fix Text Direction', s: 'arrow\.left\.arrow\.right', suggested: true,\s*sub: \[\{ t: 'Auto Detect'[\s\S]*?\{ t: 'Right to Left'[\s\S]*?\{ t: 'Left to Right'/.test(js)
   && /const dirRows = \(input, tr\) => \[fixDirection\(input\)/.test(js));
ok('script: ⌥V → open Fix Text Direction → paste Auto Detect (explicit steps, nothing automatic)', (js.match(/rows: dirRows\([^)]*\), script: \[\['key'\], \['exec'\], \['exec'\]\]/g) || []).length === 2);
ok('keyboard: tabs are buttons with arrow-key handling; panel rows are buttons; 1–9 / ↩ / esc', /<button class="sc-tab" role="tab"/.test(js) && /ArrowRight: 1, ArrowLeft: -1, Home: -99, End: 99/.test(js) && /<button type="button" class="row/.test(js) && /e\.key === 'Enter'\) execute\(\)/.test(js));

// ---- copy and messaging
const cap = (js.match(/id: 'direction', tab: 'Hebrew \+ English', cap: '([^']*)'/) || [])[1] || '';
const note = between(sp, '<p class="m-note xp-note xp-dir-note">', '</p>');
ok('caption: value first, mentions the suggestion, Free; short', /Hebrew \+ English, fixed/.test(cap) && /Smart Paste suggests it/.test(cap) && /Free\.$/.test(cap) && cap.length < 140);
ok('no Unicode-mark explanation in the demo copy; limitation in one short note', !/unicode|marks?\b|U\+/i.test(cap) && /never changes a letter/.test(note) && /may still need it/.test(note) && note.length < 240);
ok('no universal-compatibility promise anywhere on the page or in the demo', !/\b(every app|all apps|any app|works everywhere|always works)\b/i.test(sp + cap));
ok('Free/Pro: Fix Text Direction rows carry no Pro flag; Free list names it; Translate stays Pro', !/t: 'Fix Text Direction'[^\n]*pro: true/.test(js) && !/t: '(Auto Detect|Right to Left|Left to Right)'[^\n]*pro: true/.test(js)
   && /<div class="xp-group"><h3>Free<\/h3>[\s\S]*?<strong>Text direction\.<\/strong> Fix Text Direction/.test(sp) && /const translate = \(lang, out\) => [^\n]*pro: true/.test(js));
ok("What's New item stays Free", /id="fix-text-direction"><h2>Fix Text Direction<\/h2>[\s\S]*?<p class="wn-plan"><span>Free<\/span><\/p>/.test(wn));

// ---- presentation
ok('prose preview face, readable Before, highlight colours, reduced motion inherited from the demo', /\.cmp p\.is-prose\{font:/.test(css) && /\.cmp p\.dim\.is-prose\{color:/.test(css) && /mark\.bd-was\{/.test(css) && /mark\.bd-now\{/.test(css)
   && /prefers-reduced-motion:reduce/.test(css));
ok('shared CSS/JS cache keys identical on every page that loads them', new Set(fs.readdirSync(root).filter((f) => f.endsWith('.html')).map((f) => (read(f).match(/showcase\.js\?v=[\w-]+/) || [''])[0]).filter(Boolean)).size === 1);
ok('render check page exists, is noindex, and is never deployed (Pages copies an explicit file list)', /<meta name="robots" content="noindex">/.test(read('tests/text-direction.render.html')) && !/tests\//.test(read('.github/workflows/pages.yml').split('cp ')[1].split('\n')[0]));
console.log(`=== Fix Text Direction (site): ${n} passed ===`);
