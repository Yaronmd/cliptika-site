// Screenshot Model D (Cliptika 0.7.0, staging): the site states the same Free/Pro screenshot model as the app.
// Run: node tests/screenshot-model.test.js
'use strict';
const fs = require('fs'), path = require('path'), assert = require('assert');
const root = path.join(__dirname, '..');
const read = (f) => fs.readFileSync(path.join(root, f), 'utf8');
let n = 0; const ok = (name, cond) => { assert.ok(cond, name); n += 1; console.log('PASS  ' + name); };
const pages = fs.readdirSync(root).filter((f) => /\.(html|js)$/.test(f)).map((f) => [f, read(f)]);
const all = pages.map(([, s]) => s).join('\n');
const index = read('index.html');
const freePlan = (index.match(/<article class="plan"><h3>Free<\/h3>[\s\S]*?<\/article>/) || [''])[0];
const proPlan = (index.match(/<article class="plan plan-pro">[\s\S]*?<\/article>/) || [''])[0];
const freeCard = (index.match(/<div class="mp-card"><h3>Free forever<\/h3>[\s\S]*?<\/div>/) || [''])[0];
// v4 (OD-W13) shortened the plan lists to 7 + 7; the same facts in the new wording (HOMEPAGE_V4.md §6)
ok('Free plan: Selection and Full Screen screenshots, unlimited', /Selection and Full Screen screenshots, unlimited|Unlimited Selection and Full Screen screenshots/.test(freePlan));
ok('mobile Free card: unlimited Selection and Full Screen screenshots', /Unlimited Selection and Full Screen screenshots/.test(freeCard));
ok('Pro plan no longer sells region / selection capture', !/region capture|selection screenshot|region screenshot/i.test(proPlan));
ok('message: "Screenshots are free" + "Do more with Pro"', /Screenshots are free/.test(index) && /Do more with Pro/.test(index));
ok('nowhere: Selection/Region as Pro or with free trial uses', !/(region capture|region screenshot|selection screenshot)[^.<]{0,60}(pro|free uses|3 free)/i.test(all)
   && !/Selection \(Pro\)/.test(all) && !/full-screen capture &amp; Command Palette/.test(all));
ok('no shortcut copy calls ⌥⇧S / selection capture Pro or a trial', !/⌥⇧S<\/kbd>[^.]{0,40}(Pro|free uses)/.test(all) && !/selection[^.<]{0,40}Cliptika Pro/i.test(all));
ok('support: both screenshots named and free', /Selection Screenshot \(<kbd>⌥⇧S<\/kbd>\) or Full Screen Screenshot \(<kbd>⌥⇧F<\/kbd>\), both free/.test(read('support.html')));
// v4: the homepage Capture Stack demo ("Free holds 3 per Stack; Pro holds 10") moved to capture-stack.html; the limits are
// still asserted in both plan lists and twice on the feature page
ok('Capture Stack limits unchanged: Free 3 / Pro 10', /Capture Stack: up to 3 images|Capture Stacks of up to 3 screenshots/.test(freePlan) && /Up to 10 images per stack|Capture Stacks of up to 10 screenshots/.test(proPlan)
   && /each with up to 3 screenshots/.test(read('capture-stack.html')) && /Up to 10 screenshots per Stack/.test(read('capture-stack.html')));
ok('Capture Stack page: both screenshot kinds free inside a Stack', /Selection or Full Screen, both free/.test(read('capture-stack.html')));
ok('Extract Text stays Pro', /Extract text from your screen|Extract Text/.test(proPlan) && !/Extract text/i.test(freePlan));
ok('image resize/convert stays Pro with 3 free uses', /Resizing and converting are <span class="pro">Pro<\/span>, with 3 free uses/.test(read('smart-paste.html')));
// The 0.7 What's New page that also stated this was replaced by 0.8's; the plans remain the source.
// v4: the 7 + 7 plan lists leave Screenshot Import out; the Free/Pro split is stated on Support (unchanged fact)
ok('Screenshot Import: Free one folder, Pro more folders and rules', (/Import saved screenshots from one folder/.test(freePlan) && /more screenshot folders/.test(proPlan)
   && !/more screenshot folders/.test(freePlan)) || /Free watches one folder; Pro adds more folders and import rules\./.test(read('support.html')));
ok('demo menu bar label matches the app ("Selection")', /\['viewfinder', 'Selection'\]/.test(read('showcase.js')));
console.log(`=== screenshot model (site): ${n} passed ===`);
