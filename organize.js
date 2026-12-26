/* Cliptika site: Organize Folder interactive demo (0.7.0, staged).
   Sample files only. Nothing here reads, requests or changes files, the clipboard or anything on the device.
   The plan is computed by a small pure planner that mirrors Cliptika 0.7.0's FolderOrganizerPlanner: the same
   kind table and folder names, File type / Month / Year sorting, nested Year/Month folders, " 2" renames instead of
   replacing, and what stays where it is (folders, hidden files, downloads in progress). */
(function () {
  'use strict';
  // UI strings in the page language (i18n.js); in Node (tests) and on English pages the English text
  var L = (typeof window !== 'undefined' && window.CLIPTIKA_L) || function (t) { var a = arguments; return String(t).replace(/\{(\d+)\}/g, function (m, i) { return a[+i + 1] !== undefined ? String(a[+i + 1]) : m; }); };
  // folder names as the app shows them in the page language (the planner keeps the English kind names as keys)
  var FN = function (name) { return L(name); };

  /* ---------- the planner (pure; exported for tests/organize.test.js) ---------- */
  var KINDS = [
    ['Images', 'png jpg jpeg gif heic heif webp tif tiff bmp svg raw cr2 nef arw dng'],
    ['PDFs', 'pdf'], ['Documents', 'doc docx pages rtf rtfd odt epub'], ['Spreadsheets', 'xls xlsx numbers csv tsv ods'],
    ['Presentations', 'ppt pptx key odp'], ['Text', 'txt md markdown log'],
    ['Code', 'swift py js ts tsx jsx json yaml yml xml html css sh rb go rs java kt c h m mm cpp hpp cs php sql toml ipynb'],
    ['Archives', 'zip tar gz tgz bz2 xz 7z rar'], ['Installers', 'dmg pkg mpkg iso'], ['Audio', 'mp3 m4a wav aiff aif flac ogg aac'],
    ['Video', 'mov mp4 m4v avi mkv webm'], ['Fonts', 'ttf otf woff woff2']
  ];
  var KIND = {};
  KINDS.forEach(function (k) { k[1].split(' ').forEach(function (e) { KIND[e] = k[0]; }); });
  var PARTIAL = { crdownload: 1, download: 1, part: 1, partial: 1, opdownload: 1 };
  var REASON = { directory: L('Folders (their contents aren’t touched)'), hidden: L('Hidden files'), partialDownload: L('Still downloading') };
  function ext(n) { var i = n.lastIndexOf('.'); return i > 0 ? n.slice(i + 1).toLowerCase() : ''; }
  function base(n) { var i = n.lastIndexOf('.'); return i > 0 ? n.slice(0, i) : n; }
  function kindFolder(f) { var k = KIND[ext(f.name)] || 'Other'; return k === 'Images' && f.shot ? 'Screenshots' : k; }
  function pad(n) { return (n < 10 ? '0' : '') + n; }

  function plan(entries, existing, strategy) {
    var skipped = [], cand = [];
    entries.slice().sort(function (a, b) { return a.name < b.name ? -1 : a.name > b.name ? 1 : 0; }).forEach(function (e) {
      if (e.name.charAt(0) === '.') skipped.push({ name: e.name, reason: 'hidden' });
      else if (e.dir) skipped.push({ name: e.name, reason: 'directory' });
      else if (PARTIAL[ext(e.name)]) skipped.push({ name: e.name, reason: 'partialDownload' });
      else cand.push(e);
    });
    var top = {}; entries.forEach(function (e) { top[e.name] = e; });
    var resolved = {};
    function resolve(logical) {
      if (resolved[logical]) return resolved[logical];
      var parts = logical.split('/'), first = parts[0], chosen = first, n = 2;
      while ((top[chosen] && !top[chosen].dir) || cand.some(function (c) { return c.name === chosen; })) { chosen = first + ' ' + n; n += 1; }
      return (resolved[logical] = [chosen].concat(parts.slice(1)).join('/'));
    }
    function logical(e) {
      var d = new Date(e.date + 'T12:00:00Z');
      if (strategy === 'month') return d.getUTCFullYear() + '/' + pad(d.getUTCMonth() + 1);
      if (strategy === 'year') return String(d.getUTCFullYear());
      return kindFolder(e);
    }
    var taken = {}; Object.keys(existing).forEach(function (k) { taken[k] = existing[k].slice(); });
    var moves = [];
    cand.forEach(function (e) {
      var folder = resolve(logical(e)), t = taken[folder] || (taken[folder] = []), dest = e.name, n = 2, x = ext(e.name);
      while (t.indexOf(dest) >= 0) { dest = x ? base(e.name) + ' ' + n + '.' + e.name.slice(e.name.lastIndexOf('.') + 1) : e.name + ' ' + n; n += 1; }
      var blocked = [];
      if (dest !== e.name) { var c = e.name, k = 2; while (c !== dest) { if ((existing[folder] || []).indexOf(c) >= 0) blocked.push(c); c = x ? base(e.name) + ' ' + k + '.' + e.name.slice(e.name.lastIndexOf('.') + 1) : e.name + ' ' + k; k += 1; } }
      t.push(dest);
      moves.push({ name: e.name, folder: folder, dest: dest, renamed: dest !== e.name, blocked: blocked });
    });
    var groups = [];
    moves.forEach(function (m) {
      var g = groups.filter(function (x) { return x.folder === m.folder; })[0];
      if (!g) { g = { folder: m.folder, isNew: !existing[m.folder], moves: [], existing: [] }; groups.push(g); }
      g.moves.push(m);
    });
    groups.sort(function (a, b) { return a.folder < b.folder ? -1 : 1; });
    groups.forEach(function (g) {   // files already there: same-name ones first (never moved or changed)
      var have = existing[g.folder] || [], same = [];
      g.moves.forEach(function (m) { m.blocked.forEach(function (n) { if (same.indexOf(n) < 0) same.push(n); }); });
      g.existing = same.concat(have.filter(function (n) { return same.indexOf(n) < 0; }).sort());
      g.sameCount = same.length;
    });
    var stays = {}, stayNames = {};
    skipped.forEach(function (s) { stays[s.reason] = (stays[s.reason] || 0) + 1; (stayNames[s.reason] = stayNames[s.reason] || []).push(s.name); });
    return {
      moves: moves, groups: groups, skipped: skipped, stays: stays, stayNames: stayNames,
      stats: { files: moves.length, folders: groups.length, newFolders: groups.filter(function (g) { return g.isNew; }).length,
               stay: skipped.length, renamed: moves.filter(function (m) { return m.renamed; }).length }
    };
  }
  function renameNote(m, folder) {
    var b = m.blocked || [];
    if (!b.length) return L('Renamed because another file moving here has the same name.');
    if (b.length === 1) return L('Renamed because this name is already in {0}.', FN(folder));
    if (b.length === 2) return L('Renamed because “{0}” and “{1}” are already in {2}.', b[0], b[1], FN(folder));
    return L('Renamed because {0} files with similar names are already in {1}.', b.length, FN(folder));
  }
  function moveLabel(s) {
    if (s.folders === 1) return s.files === 1 ? L('Move 1 File') : L('Move {0} Files', s.files);
    return L('Move {0} Files into {1} Folders', s.files, s.folders);
  }

  /* ---------- sample Downloads folder ---------- */
  var FILES = [
    { name: 'Boarding pass LY 2121.pdf', date: '2026-10-28' },
    { name: 'Budget 2027.xlsx', date: '2026-11-15' },
    { name: 'Contract draft.pages', date: '2025-08-02' },
    { name: 'Figma-126.4.dmg', date: '2026-11-01' },
    { name: 'Header mockup.png', date: '2026-10-07' },
    { name: 'IMG_2041.heic', date: '2026-11-12' },
    { name: 'Images', dir: true },
    { name: 'Invoice November.pdf', date: '2026-11-03' },
    { name: 'meeting-notes.md', date: '2026-11-19' },
    { name: 'photos-export.zip', date: '2025-12-14' },
    { name: 'Quarterly report.docx', date: '2026-09-30' },
    { name: 'Screenshot 2026-11-02 at 09.41.10.png', date: '2026-11-02', shot: true },
    { name: 'Screenshot 2026-11-18 at 10.12.04.png', date: '2026-11-18', shot: true },
    { name: 'Xcode_16.2.xip.download', date: '2026-11-21' },
    { name: '.DS_Store', date: '2026-11-21' }
  ];
  var EXISTING = { Images: ['Header mockup.png', 'Header mockup 2.png', 'Logo.svg'] };   // an Images folder that already holds two of the names

  /* ---------- file and folder glyphs (shared with the homepage preview) ---------- */
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  // file-type glyphs (colored badges, like Finder's document icons)
  var TINT = { Images: '#3b8cf2', Screenshots: '#5aa9f6', PDFs: '#e5484d', Documents: '#3e63dd', Spreadsheets: '#2f9e5b', Text: '#8b8d98',
               Archives: '#a07d3b', Installers: '#6e56cf', Other: '#8b8d98', Code: '#d6409f', Presentations: '#f76b15' };
  function fileIcon(f) {
    if (f.dir) return '<svg class="og-ic" viewBox="0 0 20 16" aria-hidden="true"><path class="og-fold" d="M1 3.2C1 2 2 1 3.2 1h4.3l1.8 1.9h7.5C18 2.9 19 3.9 19 5.1v7.7c0 1.2-1 2.2-2.2 2.2H3.2C2 15 1 14 1 12.8z"/></svg>';
    var k = PARTIAL[ext(f.name)] ? 'Other' : kindFolder(f), c = TINT[k] || TINT.Other, x = ext(f.name).slice(0, 4).toUpperCase();
    return '<svg class="og-ic" viewBox="0 0 16 20" aria-hidden="true"><path class="og-doc" d="M2.5 1h7.2L14 5.3V18a1 1 0 0 1-1 1H2.5a1 1 0 0 1-1-1V2a1 1 0 0 1 1-1z"/><path class="og-dog" d="M9.7 1v4.3H14"/>' +
      '<rect x="1.5" y="11.2" width="12.5" height="5" rx="1" fill="' + c + '"/><text x="7.75" y="15.1" text-anchor="middle" class="og-ext">' + esc(x) + '</text></svg>';
  }
  var api = { plan: plan, moveLabel: moveLabel, renameNote: renameNote, FILES: FILES, EXISTING: EXISTING, REASON: REASON,
              fileIcon: fileIcon, kindFolder: kindFolder, TINT: TINT, folderName: FN };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; }
  if (typeof document === 'undefined') return;
  window.__cliptikaOrganize = api;

  /* ---------- the demo ---------- */
  var root = document.querySelector('[data-org]');
  if (!root) return;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var forceCalm = /[?&]motion=reduce\b/.test(location.search);
  var calm = function () { return forceCalm || reduce.matches || (navigator.connection && navigator.connection.saveData); };
  var $ = function (s, r) { return (r || root).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || root).querySelectorAll(s)); };
  var ICON = {
    pause: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3.5v9M11 3.5v9"/></svg>',
    play: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3.2v9.6L12.6 8z"/></svg>',
    replay: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8a5 5 0 1 0 1.6-3.7"/><path d="M2.6 2.2v2.9h2.9"/></svg>'
  };

  var win = $('[data-org-win]'), title = $('[data-org-title]'), body = $('[data-org-body]'), foot = $('[data-org-foot]');
  var say = $('[data-org-caption]'), play = $('[data-org-play]'), resetBtn = $('[data-org-reset]'), live = $('[data-org-live]');
  var steps = $$('[data-org-step]');
  var strategy = 'type', step = 0, runsLeft = 3, organized = false, timers = [], mode = 'idle', started = false, offscreen = false;
  var SAY = [
    L('A typical Downloads folder: invoices, photos, screenshots and installers, all mixed together. In Finder, press ⌥A on the folder and choose Organize Folder….'),
    L('No files have moved yet. Choose how to sort them and preview their destinations. If a name is already taken, the incoming file gets a new name, so nothing is replaced.'),
    L('One click moves every file into its folder. Files are only moved inside this folder, never replaced or deleted.'),
    L('Changed your mind? Undo puts the files back where they were, without overwriting anything.')
  ];
  var CAL = { '01': L('January'), '02': L('February'), '03': L('March'), '04': L('April'), '05': L('May'), '06': L('June'), '07': L('July'), '08': L('August'), '09': L('September'), '10': L('October'), '11': L('November'), '12': L('December') };
  function folderLabel(path) { var p = path.split('/'); return p.length === 2 ? esc(p[0]) + ' <span class="og-sl">›</span> ' + esc(p[1]) + ' <span class="og-mo">' + CAL[p[1]] + '</span>' : esc(FN(path)); }
  function current() { return plan(FILES, EXISTING, strategy); }

  /* Finder list rows. Flat (before / after Undo) or grouped (after Organize). Keyed, so FLIP can glide each row. */
  function finderRows(grouped) {
    var p = current(), rows = [];
    var visible = FILES.filter(function (f) { return f.name.charAt(0) !== '.'; });
    if (!grouped) {
      visible.forEach(function (f) { rows.push({ key: 'f:' + f.name, f: f, label: f.dir ? FN(f.name) : f.name, depth: 0 }); });   // the sample 'Images' folder carries the app's folder name in the page language
      return rows;
    }
    var stayed = visible.filter(function (f) { return !p.moves.some(function (m) { return m.name === f.name; }); });
    var tops = {};
    p.groups.forEach(function (g) { tops[g.folder.split('/')[0]] = true; });
    var items = [];
    Object.keys(tops).forEach(function (t) { items.push({ folder: t }); });
    stayed.forEach(function (f) { if (!tops[f.name]) items.push({ file: f }); });
    items.sort(function (a, b) { var x = a.folder || a.file.name, y = b.folder || b.file.name; return x.toLowerCase() < y.toLowerCase() ? -1 : 1; });
    items.forEach(function (it) {
      if (it.file) { rows.push({ key: 'f:' + it.file.name, f: it.file, label: it.file.dir ? FN(it.file.name) : it.file.name, depth: 0 }); return; }
      var top = it.folder, existed = !!EXISTING[top];
      rows.push({ key: existed ? 'f:' + top : 'd:' + top, f: { name: top, dir: true }, label: FN(top), depth: 0, open: true, isNew: !existed });
      var subs = p.groups.filter(function (g) { return g.folder.split('/')[0] === top; });
      (EXISTING[top] || []).forEach(function (n) { rows.push({ key: 'x:' + top + '/' + n, f: { name: n }, label: n, depth: 1, old: true }); });
      subs.forEach(function (g) {
        var parts = g.folder.split('/');
        if (parts.length === 2) rows.push({ key: 'd:' + g.folder, f: { name: parts[1], dir: true }, label: parts[1] + ' · ' + CAL[parts[1]], depth: 1, open: true, isNew: true });
        g.moves.forEach(function (m) {
          var f = FILES.filter(function (x) { return x.name === m.name; })[0];
          rows.push({ key: 'f:' + m.name, f: f, label: m.dest, depth: parts.length, renamed: m.renamed });
        });
      });
    });
    return rows;
  }

  var rowEls = {};
  function rowHTML(r) {
    return '<span class="og-tw">' + (r.f.dir ? (r.open ? '▾' : '▸') : '') + '</span>' + fileIcon(r.f) +
      '<span class="og-n">' + esc(r.label) + '</span>' +
      (r.isNew ? '<span class="og-badge">' + L('new') + '</span>' : '') + (r.renamed ? '<span class="og-badge og-warn">' + L('renamed') + '</span>' : '');
  }
  function renderFinder(grouped, animate) {
    var list = $('[data-org-list]');
    if (!list) { body.innerHTML = '<div class="og-cols" aria-hidden="true"><span>' + L('Name') + '</span></div><div class="og-list" data-org-list role="list"></div>'; list = $('[data-org-list]'); rowEls = {}; }
    var rows = finderRows(grouped), before = {};
    var glide = animate && !calm() && !document.hidden;   // a hidden tab pauses animation frames: just show the result
    if (glide) Object.keys(rowEls).forEach(function (k) { if (rowEls[k].isConnected) before[k] = rowEls[k].getBoundingClientRect(); });
    var keep = {};
    rows.forEach(function (r) { keep[r.key] = true; });
    Object.keys(rowEls).forEach(function (k) { if (!keep[k]) { rowEls[k].remove(); delete rowEls[k]; } });
    rows.forEach(function (r) {
      var el = rowEls[r.key];
      if (!el) { el = document.createElement('div'); el.setAttribute('role', 'listitem'); rowEls[r.key] = el; if (glide) el.classList.add('is-new'); }
      el.className = 'og-row' + (r.f.dir ? ' is-dir' : '') + (r.old ? ' is-old' : '') + (glide && !before[r.key] ? ' is-new' : '');
      el.style.setProperty('--d', r.depth);
      el.innerHTML = rowHTML(r);
      list.appendChild(el);
    });
    if (!glide) return;
    rows.forEach(function (r, i) {
      var el = rowEls[r.key], b = before[r.key]; if (!b) { el.style.animationDelay = (120 + i * 18) + 'ms'; return; }
      var a = el.getBoundingClientRect(), dx = b.left - a.left, dy = b.top - a.top; if (!dx && !dy) return;
      el.style.transition = 'none'; el.style.transform = 'translate(' + dx + 'px,' + dy + 'px)';
      requestAnimationFrame(function () { requestAnimationFrame(function () {
        el.style.transition = 'transform .7s cubic-bezier(.22,.7,.2,1) ' + Math.min(i * 22, 300) + 'ms'; el.style.transform = '';
      }); });
    });
  }

  function renderPreview() {
    var p = current(), s = p.stats;
    var seg = ['type', 'month', 'year'].map(function (k) {
      var w = { type: L('File type'), month: L('Month'), year: L('Year') }[k];
      return '<button type="button" data-org-strategy="' + k + '" aria-pressed="' + (k === strategy) + '">' + w + '</button>';
    }).join('');
    var stat = function (v, l, note, warn) { return '<div class="og-stat' + (warn ? ' is-warn' : '') + '"><b>' + v + '</b><span>' + l + (note ? ' <em>' + note + '</em>' : '') + '</span></div>'; };
    var groups = p.groups.map(function (g) {
      var n = g.moves.length;
      var rows = g.moves.map(function (m) {
        return '<li>' + esc(m.name) + (m.renamed ? ' <span class="og-to">→ ' + esc(m.dest) + '</span><small class="og-why">' + esc(renameNote(m, g.folder)) + '</small>' : '') + '</li>';
      }).join('');
      var have = g.existing.length ? '<details class="og-have"><summary>' + esc(L('Already in {0}', FN(g.folder))) + ' <span class="og-c">' + g.existing.length + '</span>' +
        (g.sameCount ? ' <span class="og-same">' + (g.sameCount === 1 ? L('1 with the same name') : L('{0} with the same name', g.sameCount)) + '</span>' : '') + '</summary>' +
        '<ul><li class="og-note">' + L('These files stay as they are.') + '</li>' + g.existing.map(function (x, i) { return '<li>' + esc(x) + (i < g.sameCount ? ' <span class="og-same">' + L('same name') + '</span>' : '') + '</li>'; }).join('') + '</ul></details>' : '';
      return '<details class="og-g"' + (g.moves.some(function (m) { return m.renamed; }) ? ' open' : '') + '><summary>' + fileIcon({ dir: true }) +
        '<span class="og-n">' + folderLabel(g.folder) + '</span>' + (g.isNew ? '<span class="og-badge">' + L('new') + '</span>' : '') +
        '<span class="og-c">' + (n === 1 ? L('1 file moving') : L('{0} files moving', n)) + '</span></summary>' +
        '<ul>' + rows + '</ul>' + have + '</details>';
    }).join('');
    var stays = Object.keys(p.stays).map(function (r) {
      return '<li><details><summary><span>' + REASON[r] + '</span><span class="og-c">' + p.stays[r] + '</span></summary><ul>' +
        p.stayNames[r].map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('') + '</ul></details></li>';
    }).join('');
    body.innerHTML =
      '<div class="og-pv">' +
      '<div class="og-pv-h"><div class="og-where">' + fileIcon({ dir: true }) + '<span><b>' + L('Downloads') + '</b><small>~/Downloads</small></span></div>' +
      '<span class="og-runs">' + (runsLeft === 1 ? L('1 free run left') : L('{0} free runs left', runsLeft)) + '</span></div>' +
      '<div class="og-by"><span>' + L('Sort into folders by') + '</span><div class="og-seg" role="group" aria-label="' + L('Sort into folders by') + '">' + seg + '</div>' +
      '<span class="og-rules" title="' + L('Custom rules are part of Cliptika Pro') + '">' + L('Custom Rules…') + ' <span class="pro">Pro</span></span></div>' +
      '<div class="og-stats">' + stat(s.files, s.files === 1 ? L('file moves') : L('files move')) + stat(s.folders, L('folders'), s.newFolders ? L('{0} new', s.newFolders) : '') +
      stat(s.stay, L('stay in place')) + stat(s.renamed, L('renamed safely'), '', s.renamed > 0) + '</div>' +
      '<div class="og-sec"><h4>' + L('Files to organize') + '</h4>' + groups + '</div>' +
      '<div class="og-sec"><h4>' + L('Stays where it is') + '</h4><ul class="og-stays">' + stays + '</ul></div>' +
      '</div>';
    $$('[data-org-strategy]').forEach(function (b) {
      b.addEventListener('click', function () { stopAuto(); started = true; strategy = b.dataset.orgStrategy; renderPreview(); setFoot(); announce(); $('[data-org-strategy="' + strategy + '"]').focus(); });
    });
  }

  function setFoot() {
    var s = current().stats;
    if (step === 0) foot.innerHTML = '<span class="og-hint">' + L('<kbd>⌥A</kbd> on the folder → Organize Folder…') + '</span><span class="og-sp"></span><button type="button" class="og-btn og-def" data-org-go="1">' + L('Organize Folder…') + '</button>';
    if (step === 1 && proLimit) { foot.innerHTML = '<span class="og-hint">' + L('No free runs left · <span class="pro">Pro</span> organizes without limits') + '</span><span class="og-sp"></span><button type="button" class="og-btn og-def" data-org-reset-runs>' + L('Reset Demo') + '</button>'; $('[data-org-reset-runs]', foot).addEventListener('click', function () { resetBtn.click(); }); return; }
    if (step === 1) foot.innerHTML = '<span class="og-hint">' + L('Previews are free and unlimited.') + '</span><span class="og-sp"></span><button type="button" class="og-btn" data-org-go="0">' + L('Cancel') + '</button><button type="button" class="og-btn og-def" data-org-go="2">' + moveLabel(s) + '</button>';
    if (step === 2) foot.innerHTML = '<span class="og-done"><b>' + L('Moved {0} files', s.files) + '</b> ' + L('Changed your mind? Undo puts the files back.') + '</span><span class="og-sp"></span><button type="button" class="og-btn og-def" data-org-go="3">' + L('Undo') + '</button>';
    if (step === 3) foot.innerHTML = '<span class="og-done"><b>' + L('Moved {0} files back', s.files) + '</b> ' + L('The folder is back the way it was.') + '</span><span class="og-sp"></span><button type="button" class="og-btn" data-org-go="1">' + L('Preview Again') + '</button>';
    $$('[data-org-go]', foot).forEach(function (b) { b.addEventListener('click', function () { stopAuto(); started = true; go(+b.dataset.orgGo, true); }); });
  }

  function announce() {
    var s = current().stats, by = { type: L('file type'), month: L('month'), year: L('year') }[strategy];
    var left = runsLeft === 1 ? L('1 free run left.') : L('{0} free runs left.', runsLeft);
    var t = [
      L('Before: 13 files and 1 folder in Downloads.'),
      L('Preview, sorted by {0}: {1} files move into {2} folders ({3} new), {4} items stay in place, {5} renamed safely because the name is already taken.', by, s.files, s.folders, s.newFolders, s.stay, s.renamed) + ' ' + left,
      L('Organized: moved {0} files.', s.files) + ' ' + left,
      L('Undone: every file is back where it was.')
    ][step];
    live.textContent = t;
  }

  /* k: 0 Before, 1 Preview, 2 Organize, 3 Undo. Steps run in order like the app, so jumping ahead plays the missing ones. */
  var shown = null;   // 'flat' | 'grouped' | null (preview on screen)
  var proLimit = false;
  function go(k, focusFoot) {
    proLimit = false;
    if (k === 2 && !organized && runsLeft === 0) { proLimit = true; k = 1; }   // all 3 free runs used: previews stay free, organizing is Pro
    if (k === 2 && !organized) { runsLeft -= 1; organized = true; }            // a committed run with moves uses one free run
    if (k !== 2) organized = false;                                            // Undo never uses (or gives back) a run
    step = k;
    root.dataset.step = k;
    win.dataset.view = k === 1 ? 'preview' : 'finder';
    title.textContent = k === 1 ? L('Organize “{0}”', L('Downloads')) : L('Downloads');
    if (k === 1) { renderPreview(); shown = null; body.scrollTop = 0; }
    else {
      var want = k === 2 ? 'grouped' : 'flat';
      var from = k === 2 ? 'flat' : k === 3 ? 'grouped' : want;          // Organize glides from flat, Undo glides back from grouped
      if (shown === null) { body.innerHTML = ''; rowEls = {}; renderFinder(from === 'grouped', false); shown = from; }
      if (shown !== want) {
        if (calm() || document.hidden) renderFinder(want === 'grouped', false);
        else requestAnimationFrame(function () { renderFinder(want === 'grouped', true); });
        shown = want;
      }
    }
    setFoot();
    say.textContent = proLimit ? L('All 3 free organizing runs are used. Previews stay free; Cliptika Pro organizes without limits.') : SAY[k];
    steps.forEach(function (b, i) { b.setAttribute('aria-selected', String(i === k)); b.tabIndex = i === k ? 0 : -1; });
    announce();
    if (focusFoot) { var d = $('.og-def', foot) || $('.og-btn', foot); if (d) d.focus(); }
  }

  function bar() {
    var m = mode === 'playing' ? 'pause' : mode === 'paused' ? 'play' : 'replay', w = { pause: L('Pause'), play: L('Resume'), replay: L('Replay') }[m];
    play.innerHTML = ICON[m] + '<span>' + w + '</span>';
    play.setAttribute('aria-label', m === 'pause' ? L('Pause the {0} demo', L('Organize Folder')) : m === 'play' ? L('Resume the {0} demo', L('Organize Folder')) : L('Replay the {0} demo', L('Organize Folder')));
  }
  function clear() { timers.forEach(clearTimeout); timers = []; }
  var SCRIPT = [[0, 0], [3400, 1], [5200, 'press'], [700, 2], [3600, 'pressUndo'], [700, 3], [3200, 'end']];
  var cursor = 0;
  function tick() {
    clear();
    if (mode !== 'playing' || offscreen) return;
    if (cursor >= SCRIPT.length) return;
    var item = SCRIPT[cursor];
    timers.push(setTimeout(function () {
      cursor += 1;
      var a = item[1];
      if (a === 'press' || a === 'pressUndo') { var d = $('.og-def', foot); if (d) d.classList.add('is-pressed'); }
      else if (a === 'end') { mode = 'idle'; bar(); return; }
      else go(a);
      tick();
    }, item[0]));
  }
  function start() { started = true; strategy = 'type'; runsLeft = 3; organized = false; shown = null; cursor = 0; mode = 'playing'; bar(); tick(); }
  function stopAuto() { clear(); if (mode !== 'idle') { mode = 'idle'; bar(); } }

  play.addEventListener('click', function () {
    if (mode === 'playing') { clear(); mode = 'paused'; bar(); return; }
    if (mode === 'paused') { mode = 'playing'; bar(); tick(); return; }
    start();
  });
  resetBtn.addEventListener('click', function () { stopAuto(); started = true; strategy = 'type'; runsLeft = 3; organized = false; body.innerHTML = ''; rowEls = {}; shown = null; go(0); steps[0].focus(); });
  steps.forEach(function (b, i) {
    b.addEventListener('click', function () { stopAuto(); started = true; go(i); });
    b.addEventListener('keydown', function (e) {
      var d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
      if (d != null && /^Arrow(Left|Right)$/.test(e.key) && getComputedStyle(b).direction === 'rtl') d = -d;   // RTL: ← is the next step, as drawn
      var j = e.key === 'Home' ? 0 : e.key === 'End' ? steps.length - 1 : d == null ? null : Math.max(0, Math.min(steps.length - 1, i + d));
      if (j == null) return; e.preventDefault(); stopAuto(); started = true; go(j); steps[j].focus();
    });
  });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        offscreen = !e.isIntersecting;
        if (offscreen) { clear(); return; }
        if (!started && !calm()) { start(); return; }
        if (mode === 'playing') tick();
      });
    }, { threshold: 0.45 }).observe(root);
  }
  // the caption keeps the height of its longest text, so the window never jumps
  function reserve() { say.style.minHeight = ''; var was = say.textContent, m = 0; SAY.forEach(function (t) { say.textContent = t; m = Math.max(m, say.offsetHeight); }); say.textContent = was; say.style.minHeight = m + 'px'; }
  // review links: ?org=before|preview|organize|undo&by=type|month|year opens that step without autoplay
  var q = new URLSearchParams(location.search), at = { before: 0, preview: 1, organize: 2, undo: 3 }[q.get('org')];
  if ({ type: 1, month: 1, year: 1 }[q.get('by')]) strategy = q.get('by');
  if (at != null) { started = true; go(0); if (at >= 2) go(2); if (at === 3) go(3); if (at === 1) go(1); }
  else go(0);
  bar(); reserve();
  var rs = null; window.addEventListener('resize', function () { clearTimeout(rs); rs = setTimeout(reserve, 150); });
})();
