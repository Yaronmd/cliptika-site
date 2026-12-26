// Organize Folder demo (0.7.0 staging): planner accuracy vs. Cliptika 0.7.0 rules, page wiring, and safety.
// Run: node tests/organize.test.js
'use strict';
const fs = require('fs'), path = require('path'), assert = require('assert');
const root = path.join(__dirname, '..');
const o = require(path.join(root, 'organize.js'));
let n = 0; const ok = (name, cond) => { assert.ok(cond, name); n += 1; console.log('PASS  ' + name); };

const t = o.plan(o.FILES, o.EXISTING, 'type'), m = o.plan(o.FILES, o.EXISTING, 'month'), y = o.plan(o.FILES, o.EXISTING, 'year');
ok('File type: 12 files into 8 folders, 7 new, 3 stay, 1 renamed', JSON.stringify(t.stats) === JSON.stringify({ files: 12, folders: 8, newFolders: 7, stay: 3, renamed: 1 }));
ok('File type folders use the app names', t.groups.map((g) => g.folder).join(',') === 'Archives,Documents,Images,Installers,PDFs,Screenshots,Spreadsheets,Text');
ok('existing Images folder (Header mockup.png + Header mockup 2.png) → incoming Header mockup.png becomes Header mockup 3.png',
   t.groups.find((g) => g.folder === 'Images').isNew === false && t.moves.find((x) => x.name === 'Header mockup.png').dest === 'Header mockup 3.png');
ok('the reason names both files already in Images (same wording as the app)',
   o.renameNote(t.moves.find((x) => x.name === 'Header mockup.png'), 'Images') === 'Renamed because “Header mockup.png” and “Header mockup 2.png” are already in Images.');
ok('existing destination files: same-name first, then the rest; never listed as moves',
   JSON.stringify(t.groups.find((g) => g.folder === 'Images').existing) === JSON.stringify(['Header mockup.png', 'Header mockup 2.png', 'Logo.svg'])
     && t.groups.find((g) => g.folder === 'Images').sameCount === 2 && !t.moves.some((x) => x.name === 'Logo.svg'));
ok('new folders have nothing already in them', t.groups.filter((g) => g.isNew).every((g) => g.existing.length === 0));
ok('one existing name / another incoming file wording', o.renameNote({ blocked: ['a.png'] }, 'Images') === 'Renamed because this name is already in Images.'
   && o.renameNote({ blocked: [] }, 'X') === 'Renamed because another file moving here has the same name.');
ok('what stays lists the item names per reason', JSON.stringify(t.stayNames) === JSON.stringify({ hidden: ['.DS_Store'], directory: ['Images'], partialDownload: ['Xcode_16.2.xip.download'] }));
ok('zero conflicts: nothing renamed when no names are taken', o.plan([{ name: 'a.pdf', date: '2026-01-01' }, { name: 'b.png', date: '2026-01-01' }], {}, 'type').stats.renamed === 0);
ok('screenshots go to Screenshots, other images to Images', t.moves.filter((x) => x.folder === 'Screenshots').every((x) => /^Screenshot /.test(x.name)) && t.moves.find((x) => x.name === 'IMG_2041.heic').folder === 'Images');
ok('stays where it is: the folder, the hidden file and the download in progress', JSON.stringify(t.stays) === JSON.stringify({ hidden: 1, directory: 1, partialDownload: 1 }));
ok('Month: nested Year/Month folders', m.groups.map((g) => g.folder).join(',') === '2025/08,2025/12,2026/09,2026/10,2026/11' && m.stats.folders === 5);
ok('Year: 2 folders', y.groups.map((g) => g.folder).join(',') === '2025,2026' && y.stats.files === 12);
ok('button label matches the app', o.moveLabel(t.stats) === 'Move 12 Files into 8 Folders' && o.moveLabel({ files: 1, folders: 1 }) === 'Move 1 File' && o.moveLabel({ files: 3, folders: 1 }) === 'Move 3 Files');
ok('a file whose name equals a folder name gets "Name 2" as folder', o.plan([{ name: 'Text', date: '2026-01-01' }, { name: 'a.txt', date: '2026-01-01' }], {}, 'type').moves.find((x) => x.name === 'a.txt').folder === 'Text 2');
ok('nothing to move → zero moves (a no-op run never counts)', o.plan([{ name: 'Images', dir: true }], {}, 'type').stats.files === 0);

const page = fs.readFileSync(path.join(root, 'organize-folder.html'), 'utf8');
const js = fs.readFileSync(path.join(root, 'organize.js'), 'utf8');
ok('page loads the demo script and styles', page.includes('src="organize.js') && page.includes('href="organize.css'));
ok('four steps as tabs with Before / Preview / Organize / Undo', ['Before', 'Preview', 'Organize', 'Undo'].every((w, i) => page.includes(`data-org-step="${i}"`) && page.includes(w)));
ok('play and reset controls, live region for screen readers', page.includes('data-org-play') && page.includes('data-org-reset') && page.includes('aria-live="polite" data-org-live'));
ok('labelled as an interactive demo with sample files only', page.includes('Interactive Demo') && page.includes('Sample files only'));
ok('Free/Pro copy matches the app (3 runs, previews free, only real runs count, Pro unlimited + rules)',
   page.includes('3 organizing runs') && page.includes('Unlimited previews') && page.includes('nothing to move doesn’t') && page.includes('Unlimited organizing runs') && page.includes('extension, name, age or size'));
ok('preview copy matches the app: Files to organize, N files moving, renamed safely, existing files collapsed',
   js.includes("Files to organize") && js.includes("L('{0} files moving'") && js.includes("L('renamed safely')") && js.includes('<details class="og-have">') && !js.includes('og-have" open'));
ok('phones: comfortable touch targets and bounded lists', /max-width:760px[\s\S]*min-height:36px/.test(fs.readFileSync(path.join(root, 'organize.css'), 'utf8'))
   && /\.og-body\{max-height:420px\}/.test(fs.readFileSync(path.join(root, 'organize.css'), 'utf8')));
ok('no em dashes in the demo or the new page copy (titles excepted)', !/—/.test(js.replace(/\/\*[\s\S]*?\*\/|\/\/.*$/gm, '')) && !/—/.test(page.replace(/<title>.*?<\/title>|<meta[^>]*>|<link[^>]*>/g, '')));
ok('demo never touches files, clipboard, storage or network', !/showDirectoryPicker|FileSystem|navigator\.clipboard|localStorage|sessionStorage|indexedDB|fetch\(|XMLHttpRequest|webkitdirectory/.test(js));
ok('reduced motion respected (no autoplay, no glide)', js.includes("prefers-reduced-motion: reduce") && js.includes('!calm()'));
ok('free runs: a run uses one, Undo never gives one back, previews free, Pro after 3',
   js.includes('runsLeft -= 1') && js.includes('Undo never uses (or gives back) a run') && js.includes('runsLeft === 0'));
const lens = fs.readFileSync(path.join(root, 'lens.html'), 'utf8'), wn = fs.readFileSync(path.join(root, 'whats-new.html'), 'utf8'), home = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
ok('Lens page and Home link to the demo (0.8 What’s New covers Quick Visuals only)', [lens, home].every((s) => s.includes('href="organize-folder.html"')) && !!wn);
const toolkit = home.split('id="work"')[1].split('</section>')[0];
ok('v4 homepage: the demo lives on its page, and the Organize card opens it (desktop and phones)',
   !/id="organize-folder"/.test(home) && !home.includes('organize.js') && toolkit.includes('href="organize-folder.html"') && !home.includes('data-org '));
const yml = fs.readFileSync(path.join(root, '.github/workflows/pages.yml'), 'utf8') + fs.readFileSync(path.join(root, 'tools/assemble_site.py'), 'utf8');   // workflow + its assembly step
ok('deploy list includes the new page and its files (and What’s New)', ['organize-folder.html', 'organize.css', 'organize.js', 'whats-new.html', 'whats-new.css', 'whats-new.js'].every((f) => yml.includes(f)));
ok('deploy runs only from main (staging is never published by a push to site/0.7.0)', /branches: \[main\]/.test(yml));
console.log(`=== Organize Folder demo: ${n} checks passed ===`);
