# Localization quality review: handoff (Status: ACTIVE)

Not deployed (the Pages workflow copies an explicit file list). Owner REJECTED the de/he quality of commits 7cc44e9 / 1a8322c.
This review stopped early because the usage limit was reached. No site files have changed since 1a8322c; only this note.

## Confirmed problems (rendered in headless Chrome and reviewed by eye)
- **he hero:** the h1 "מעתיקים פעם אחת." is cut off behind the menu-bar demo at 1280px (Hebrew glyphs are wider; `.hero h1` 5rem,
  line-height 1.02, letter-spacing -.04em). Fix: in `i18n.css` give `[lang=he]` headings their own size, line-height ≈1.15,
  letter-spacing 0, and `text-wrap: balance`.
- **he line breaks:** "ה-Mac" breaks after the hyphen, leaving "Mac." alone on a line. Fix: in `i18n/he.json` insert U+2060
  after every `-` that sits between a Hebrew letter and a Latin letter, digit or ⌘/⌥.
- **he demo panels:** Cliptika's own panels are forced LTR with Hebrew labels, which looks foreign; the real Hebrew app is RTL.
  Decided direction: make `.pop`, `.hud`, `.csw` (including `.og-win`) and `.story` RTL in he. Keep document windows, code,
  the Finder panes and the macOS menu bar LTR, and keep the he menu bar in English (a Mac in English running Cliptika in Hebrew).
  RTL overrides needed (from `showcase.css`): `.pop button`/`.hud`/`:where(.hud) button` text-align right; swap margins for
  `.legend`, `.legend em`, `.sec-head .all`, `.sel-l`, `.sel-l+.all`, `.b-back em`, `.b-foot b`, `.crumb`, `.row .rd`,
  `.hints b`, `.hints .esc`; `.row .rn` text-align left; `.row.is-sel::before` right:0. Chevrons: add `data-s="${n}"` in
  `sym()` (showcase.js:86) and flip `chevron.left` and `chevron.right` with scaleX(-1) inside RTL panels.
- **Untranslated:** showcase.js:371 `'<span class="sug">Suggested</span>'` needs L('Suggested').
- **de Capture Stack window:** the footer buttons ("Originale exportieren …", "Stapel beenden", "Sichern …") spill out of `.csw`
  and overlap the status. Fix: in de/he hide `.csw-r2 .hint` and let `.csw-r1`/`.csw-r2` wrap.
- **de story bar:** step 2 is truncated to "J…" because step 3 is long. Shorten the German result notes: Pretty JSON →
  "Formatiert", Cleaned list → "Bereinigt", Combined → "Kombiniert".
- **Many de/he headings wrap to an extra line or leave orphans** (list in the audit output). Apply `text-wrap: balance` to
  h1–h3 for de/he and shorten them: "Chaotisch kopiert. Sauber eingesetzt.", "Ihre Dateien werden nur verschoben.",
  "Kostenlos ausprobieren. Unbegrenzt mit Pro.", "Mehr Symbole und Farben für Sammlungen", "Datenschutzerklärung von Cliptika".
  The step tabs (`.cs-steps button`, `.org` steps) wrap in de/he.
- **Copy to rewrite (word-for-word or unnatural):**
  - de: "Direkt an der Einfügemarke"; "Chaos im Ordner beseitigen, mit Widerrufen"; "Sicher durchdacht"; "Cliptika wohnt in…";
    "…die echt Zeit sparen"; "Was Sie ständig tippen, nur einen Kurzbefehl entfernt".
  - he: "פועלים איפה שאתם"; „…” quotation marks (Israeli usage is "…"); "Cliptika גרה ב…"; "Free לשימוש יומיומי"
    (consider "חינם לשימוש יומיומי"). Then review the App Store drafts in `marketing/app-store-0.7.0/` the same way.
- **Audit false positives:** the audit flags content inside the closed language `<details>` as visible; exclude
  `details:not([open]) > :not(summary)` in `audit.mjs`.

## Tools (recreate under the scratchpad if gone)
`cdp.mjs` (headless Chrome over DevTools, `node --experimental-websocket`), `audit.mjs` (clipping, ellipsis, text escaping its
box, overlap, heading lines and orphans at 375/390/768/1024/1280/1440, light and dark), `sec.mjs` (one screenshot per section),
`summ.py` (issues that de/he have and English doesn't). Local preview: `python3 tools/serve-local.py 4873`.

## Exact next step
Apply the he typography and hyphen fixes plus the RTL panel CSS in `i18n.css`, add L('Suggested'), rebuild
(`python3 tools/i18n_build.py`), re-render he index/smart-paste at 1280/390 and review the screenshots. Then do the de demo
fixes and the copy rewrites, and run the full audit plus all 5 test suites. Then decide GO/NO-GO per language; if it isn't
at English quality, recommend an English-only launch and keep `de/` and `he/` on this branch.
