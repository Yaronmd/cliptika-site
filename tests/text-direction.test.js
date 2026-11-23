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
// Approved architecture: desktop = one long page whose nav scrolls in place; phones = short homepage + feature pages.
ok('desktop nav scrolls within the homepage (Smart Paste, Lens, Capture Stack, Free & Pro)', /href="#smart-paste">Smart Paste</.test(navD) && /href="#lens">Lens</.test(navD)
   && /href="#capture-stack">Capture Stack</.test(navD) && /href="#free-pro"/.test(navD) && !/smart-paste\.html|lens\.html|capture-stack\.html/.test(navD));
ok('desktop showcase and Capture Stack sections stay as approved: no links out to feature pages', !/href="(smart-paste|lens|capture-stack)\.html"/.test(showcase + csSec) && !/sc-more/.test(index + css));
ok('the desktop Smart Paste demo is in its homepage section (desktop-only) and offers Hebrew + English', /<section class="work showcase d-only" id="showcase"/.test(index)
   && /<article class="sc-card" id="smart-paste"[^>]*data-demo="smartpaste"/.test(index) && /const HOME_SP = \['links', 'direction'/.test(js));
ok('local preview server sends Cache-Control: no-cache (stale homepage fix) and is never deployed', /send_header\('Cache-Control', 'no-cache'\)/.test(read('tools/serve-local.py'))
   && !/tools\//.test(read('.github/workflows/pages.yml')));
ok('mobile: menu and Features list still go to the Smart Paste page', /href="smart-paste\.html"/.test(navM) && /<li><a class="mf-row" href="smart-paste\.html">/.test(index));
ok('feature pages: nav links to smart-paste.html', ['lens.html', 'capture-stack.html', 'organize-folder.html', 'smart-paste.html'].every((f) => /<nav class="nav-links"[^]*?href="smart-paste\.html"/.test(read(f))));
ok("What's New and the Free list deep-link to the demo", /smart-paste\.html#fix-text-direction/.test(wn) && /<a href="#fix-text-direction">Try it<\/a>/.test(sp));
ok('deep link: an anchor above the demo, and the page opens the Hebrew + English tab for it', /<span class="xp-anchor" id="fix-text-direction" aria-hidden="true"><\/span>\s*<article class="sc-card"[^>]*data-demo-explore/.test(sp)
   && /location\.hash === '#fix-text-direction'/.test(js) && /\{ start: wantsDirection\(\) \? 'direction' : null \}/.test(js) && /addEventListener\('hashchange', \(\) => \{ if \(wantsDirection\(\)\)/.test(js));
ok('discoverable without its name: a "Hebrew + English" tab in BOTH the homepage and the feature-page demo', /id: 'direction', tab: 'Hebrew \+ English'/.test(js)
   && /const HOME_SP = \['links', 'direction', 'lines', 'translate', 'images'\]/.test(js) && /Demo\(el, el\.dataset\.demo === 'lens' \? LENS : HOME_SP/.test(js)
   && /const pick = \['links', 'direction', 'lines', 'case', 'json'\]/.test(js));
ok('homepage demo is five everyday tabs (JSON and Case & Naming stay on the Smart Paste page)', /tab: 'Links'/.test(js) && /tab: 'Lists'/.test(js)
   && !/HOME_SP = \[[^\]]*'(json|case)'/.test(js));
ok('no new homepage section and no duplicate long demo', (index.match(/<section /g) || []).length === 9 && !/Fix Text Direction/.test(index) && !/class="xps xtd"/.test(sp) && !fs.existsSync(path.join(root, 'direction-demo.js'))
   && !/direction-demo/.test(read('.github/workflows/pages.yml')));

// ---- demo data: the app engine's verbatim output, real characters only
const block = between(js, '  const dirIn =', '  // Auto Detect is the suggested row');
const ctx = {}; vm.runInNewContext(block.replace(/const /g, 'var ') + '\nthis.dirIn=dirIn;this.DIR=DIR;', ctx);
// HaloTextDirectionFixer.fix (develop/0.7.0) for the message; U+200F = RLM, U+200E = LRM
const MSG = 'Alex, אפשר לדחות את הפגישה למחר ב-10:30?';
const APP = { auto: '\u200F' + MSG, rtl: '\u200F' + MSG, ltr: '\u200EAlex, אפשר לדחות את הפגישה למחר ב-10:30\u200F?' };
ok('one ordinary message: an English name, a Hebrew sentence, normal punctuation', ctx.dirIn === MSG);
ok('every After string (Auto Detect / Right to Left / Left to Right) equals the app engine output exactly', ['auto', 'rtl', 'ltr'].every((m) => ctx.DIR[m] === APP[m]));
ok('no fake reversal: After = Before + only U+200E/U+200F; Before has no invisible characters', ['auto', 'rtl', 'ltr'].every((m) => ctx.DIR[m].replace(/[\u200E\u200F]/g, '') === MSG)
   && !/[\u200B-\u200F\u202A-\u202E\u2066-\u2069]/.test(MSG));
ok('no invented scene: a single example, an empty Messages window, no second sample', /samples: \[\{ tag: 'Hebrew \+ English', input: dirIn, bidiIn: true, doc: \{ app: 'Messages', chat: ''/.test(js)
   && !/Noa|Aroma|דנה|Friday plans/.test(js + read('whats-new.html')));
const dirBlock = between(js, '/* Fix Text Direction (0.7.0, Free).', '  const SP = [') + between(js, "{ id: 'direction', tab:", "{ id: 'lines', tab:");
const DEV = /\.NET|C\+\+|\bJava\b|JavaScript|Python|\bSwift\b|\bJSON\b|\bcode\b|developer|programming|\bstack\b|סטאק/i;
ok('marketing demo has zero developer terms (data, chat, captions, labels, note, What\'s New)', !DEV.test(dirBlock.replace(/HaloTextDirectionFixer\.fix \(develop\/0\.7\.0\)/, ''))
   && !DEV.test(between(sp, '<p class="m-note xp-note xp-dir-note">', '</p>')) && !DEV.test(between(wn, 'id="fix-text-direction"', '</article>')));
ok('no token highlighting in the demo', !/hotHTML|bd-was|bd-now/.test(js + css));
ok('preview and pasted text use real bidi (dir="auto"), the message field follows the first strong character', /r\.bidi \? ' dir="auto"'/.test(js) && /ins\.dir = 'auto'/.test(js) && /ins\.parentElement\.dir = firstStrong\(content\)/.test(js) && /s\.bidiIn \? ' dir="auto"'/.test(js));

// ---- interaction: one obvious action, Auto Detect default, modes secondary
ok('one suggested action first: Fix Text Direction › Auto Detect, then Right to Left / Left to Right', /t: 'Fix Text Direction', s: 'arrow\.left\.arrow\.right', suggested: true,\s*sub: \[\{ t: 'Auto Detect'[\s\S]*?\{ t: 'Right to Left'[\s\S]*?\{ t: 'Left to Right'/.test(js)
   && /rows: \[fixDirection, caseGroup\(dirIn\), translate\('English'/.test(js));
ok('script: ⌥V → open Fix Text Direction → paste Auto Detect (explicit steps, nothing automatic)', /translate\('English', '[^']*'\)\], script: \[\['key'\], \['exec'\], \['exec'\]\]/.test(js));
ok('keyboard: tabs are buttons with arrow-key handling; panel rows are buttons; 1–9 / ↩ / esc', /<button class="sc-tab" role="tab"/.test(js) && /ArrowRight: 1, ArrowLeft: -1, Home: -99, End: 99/.test(js) && /<button type="button" class="row/.test(js) && /e\.key === 'Enter'\) execute\(\)/.test(js));

// ---- copy and messaging
const cap = (js.match(/id: 'direction', tab: 'Hebrew \+ English', cap: '([^']*)'/) || [])[1] || '';
const note = between(sp, '<p class="m-note xp-note xp-dir-note">', '</p>');
ok('caption: the everyday problem, plain words, Free; short; no RTL/LTR jargon', /^A Hebrew message that starts with an English name can paste with the question mark first and the name last\./.test(cap)
   && /as you wrote it/.test(cap) && /Free\.$/.test(cap) && cap.length < 180 && !/RTL|LTR|right to left|left to right|bidi|out of order/i.test(cap));
ok('no Unicode-mark explanation in the demo copy; limitation in one short note', !/unicode|direction marks?|invisible|U\+/i.test(cap + note) && /never changes a word you wrote/.test(note) && /may still need it/.test(note) && note.length < 200);
ok('no universal-compatibility promise anywhere on the page or in the demo', !/\b(every app|all apps|any app|works everywhere|always works)\b/i.test(sp + cap));
ok('Free/Pro: Fix Text Direction rows carry no Pro flag; Free list names it; Translate stays Pro', !/t: 'Fix Text Direction'[^\n]*pro: true/.test(js) && !/t: '(Auto Detect|Right to Left|Left to Right)'[^\n]*pro: true/.test(js)
   && /<div class="xp-group"><h3>Free<\/h3>[\s\S]*?<strong>Text direction\.<\/strong> Fix Text Direction/.test(sp) && /const translate = \(lang, out\) => [^\n]*pro: true/.test(js));
ok("What's New item stays Free", /id="fix-text-direction"><h2>Fix Text Direction<\/h2>[\s\S]*?<p class="wn-plan"><span>Free<\/span><\/p>/.test(wn));

// ---- presentation
ok('prose preview face, aligned by its own direction like a real field, readable Before, reduced motion inherited', /\.cmp p\.is-prose\{font:[^}]*text-align:start\}/.test(css) && /\.cmp p\.dim\.is-prose\{color:/.test(css) && /prefers-reduced-motion:reduce/.test(css));
ok('shared CSS/JS cache keys identical on every page that loads them', new Set(fs.readdirSync(root).filter((f) => f.endsWith('.html')).map((f) => (read(f).match(/showcase\.js\?v=[\w-]+/) || [''])[0]).filter(Boolean)).size === 1);
ok('render check page exists, is noindex, and is never deployed (Pages copies an explicit file list)', /<meta name="robots" content="noindex">/.test(read('tests/text-direction.render.html')) && !/tests\//.test(read('.github/workflows/pages.yml').split('cp ')[1].split('\n')[0]));
console.log(`=== Fix Text Direction (site): ${n} passed ===`);
