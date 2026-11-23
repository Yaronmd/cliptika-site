// Fix Text Direction (Cliptika 0.7.0 staging): Smart Paste page card + demo match the app (D-46/D-47).
// Run: node tests/text-direction.test.js
'use strict';
const fs = require('fs'), path = require('path'), assert = require('assert'), vm = require('vm');
const root = path.join(__dirname, '..');
const read = (f) => fs.readFileSync(path.join(root, f), 'utf8');
let n = 0; const ok = (name, cond) => { assert.ok(cond, name); n += 1; console.log('PASS  ' + name); };

const sp = read('smart-paste.html'), js = read('direction-demo.js'), wn = read('whats-new.html'), index = read('index.html');
const card = (sp.match(/<article class="xps xtd" id="fix-text-direction"[\s\S]*?<\/article>/) || [''])[0];
const lower = card.toLowerCase();

// The demo's data, evaluated as written (no DOM needed).
const lit = (js.match(/var EXAMPLES = (\[[\s\S]*?\n  \]);/) || [])[1];
ok('demo data found', !!lit);
const EXAMPLES = vm.runInNewContext('(' + lit + ')');

// Verbatim output of the app engine (HaloTextDirectionFixer.fix, develop/0.7.0 f276835) for the three samples.
const APP = [
  { input: 'Cliptika היא אפליקציה.', suggested: true,
    out: { auto: '‏Cliptika היא אפליקציה.', rtl: '‏Cliptika היא אפליקציה.', ltr: '‎Cliptika היא אפליקציה.' } },
  { input: 'אני עובד עם .NET וגם עם C++ בגרסה 8.0', suggested: true,
    out: { auto: '‏אני עובד עם ‎.NET וגם עם C++‎ בגרסה 8.0', rtl: '‏אני עובד עם ‎.NET וגם עם C++‎ בגרסה 8.0', ltr: '‎אני עובד עם .NET וגם עם C++ בגרסה 8.0' } },
  { input: 'נפגשים ב-Zoom מחר בשעה 10:00.', suggested: false,
    out: { auto: '‏נפגשים ב-Zoom מחר בשעה 10:00.', rtl: '‏נפגשים ב-Zoom מחר בשעה 10:00.', ltr: '‎נפגשים ב-Zoom מחר בשעה 10:00.' } }
];
ok('three examples, each with Auto Detect / Right to Left / Left to Right', EXAMPLES.length === 3 && EXAMPLES.every((e) => ['auto', 'rtl', 'ltr'].every((m) => typeof e.out[m] === 'string')));
EXAMPLES.forEach((e, i) => {
  ok(`example ${i + 1}: input and every mode's After equal the app's output exactly`, e.input === APP[i].input && ['auto', 'rtl', 'ltr'].every((m) => e.out[m] === APP[i].out[m]));
  ok(`example ${i + 1}: "Suggested" exactly where the app suggests it`, e.suggested === APP[i].suggested);
  ok(`example ${i + 1}: After only adds U+200E/U+200F (letters never changed)`, ['auto', 'rtl', 'ltr'].every((m) => e.out[m].replace(/[‎‏]/g, '') === e.input));
  ok(`example ${i + 1}: Before has no invisible marks`, !/[‎-‏‪-‮⁦-⁩]/.test(e.input));
});
ok('realistic samples use Hebrew, English, .NET and C++', EXAMPLES.some((e) => /\.NET/.test(e.input) && /C\+\+/.test(e.input) && /[א-ת]/.test(e.input)));
ok('one example is not suggested (no suggestion for every Hebrew line)', EXAMPLES.some((e) => !e.suggested));

ok('card on the Smart Paste page, linked from the Free list', !!card && /<li><strong>Text direction\.<\/strong> Fix Text Direction[^<]*<a href="#fix-text-direction">/.test(sp));
ok('card: Before/After boxes follow the text direction (real browser bidi)', (card.match(/class="xtd-text" dir="auto" lang="he"/g) || []).length === 2);
ok('card: no-JS default state is example 1, Auto Detect', card.includes('data-xtd-after>&#x200F;Cliptika היא אפליקציה.</p>') && /data-xtd-mode="auto" aria-pressed="true"/.test(card));
ok('card: the three mode buttons, toggle semantics', /data-xtd-mode="auto"[^>]*>Auto Detect/.test(card) && /data-xtd-mode="rtl"[^>]*>Right to Left/.test(card) && /data-xtd-mode="ltr"[^>]*>Left to Right/.test(card)
   && (card.match(/aria-pressed=/g) || []).length === 6 && /role="group" aria-label="Direction"/.test(card) && /role="group" aria-label="Example"/.test(card));
ok('card: caption is a polite live region', /data-xtd-cap aria-live="polite"/.test(card));
ok('card: states it is Free and never Pro', /Free\./.test(card) && !/class="pro"|pro\b/i.test(card.replace(/apps that set/gi, '')));
ok('card: explains Smart Paste suggests it, and manual choice', /Smart Paste suggests it when a line looks likely to display wrongly/.test(card) && /pick it yourself/.test(card));
ok('card: no universal-compatibility promise; names the limit', !/\b(every app|all apps|any app|always works|works everywhere|anywhere)\b/.test(lower) && /may still need their own setting/.test(card));
ok('card: honest about method (invisible marks, never changes the letters; code and links untouched)', /invisible Unicode direction marks/.test(card) && /never changes the letters/.test(card) && /Code and links are left exactly as they are/.test(card));
ok('demo never touches the clipboard', !/clipboard|execCommand|navigator\.permissions/i.test(js.replace(/never reads or writes the clipboard/, '')));
ok('demo script loaded on the Smart Paste page and deployed by Pages', /<script src="direction-demo\.js\?v=\w+"><\/script>/.test(sp) && /direction-demo\.js/.test(read('.github/workflows/pages.yml')));
ok("What's New: Fix Text Direction item, Free, links to the demo", /id="fix-text-direction"><h2>Fix Text Direction<\/h2>/.test(wn) && /smart-paste\.html#fix-text-direction/.test(wn) && /<p class="wn-plan"><span>Free<\/span><\/p><\/article>\s*<article class="wn-item" id="collections">/.test(wn));
ok('landing page left uncluttered (no new homepage section)', !/Fix Text Direction/i.test(index));
ok('mobile layout rules present (stacked Before/After, 3-column modes)', /@media\(max-width:640px\)\{[\s\S]*?\.xtd-compare\{grid-template-columns:1fr/.test(read('showcase.css')) && /\.xtd-modes\{display:grid;grid-template-columns:repeat\(3/.test(read('showcase.css')));
ok('reduced motion respected', /prefers-reduced-motion:reduce\)\{\.xp-page \.xtd-chip/.test(read('showcase.css')));
console.log(`=== Fix Text Direction (site): ${n} passed ===`);
