# Localization quality review: handoff (Status: COMPLETE)

Final pass completed 2026-11-25 on `site/0.7.0` (local only; not pushed, merged or deployed).

- German hero clipping, root cause: the headline's three lines are `nowrap` and sized by viewport width, not by the copy
  column; German lines are longer, so from 1024 px they ran into the demo (Hebrew too at 1920 px). Fix: on the two-column
  layout the de/he headline size is capped by the column width (`cqi` container units). English unchanged; Hebrew
  unchanged at 1024–1280 px.
- Tablet header (761–1000 px, all languages incl. English): the language switch had pushed the links and button onto two
  lines. The switch is globe-only there and the links stay on one line.
- German demos: wider Smart Paste panel on ≥1200 px, badge text dropped below that, story-bar steps that would truncate
  collapse to their number, short window titles at 375 px, short demo headings.
- Copy: second editorial pass of every page in both languages and the App Store drafts; UI terms aligned with the app's
  own catalogs (e.g. "Bildschirmfotos automatisch erfassen", "ניטור הלוח", "קליטה אוטומטית של צילומי מסך");
  requirement phrased "Ab macOS 15" / "macOS 15 ומעלה". No native-speaker review has taken place.
- Validation: `tests/visual/audit.mjs` (8 pages × 7 widths × light/dark × 3 languages = 336 renders; now also text spilling
  out of its block and text over demo windows), `hero.mjs` (headline vs demo), `rows.mjs` (panel labels in every tab
  and submenu). Result: no German/Hebrew-specific defects, 0 console errors. Evidence: `qa/final-pass-2026-11-25/`.
- English-only pre-existing items left untouched (approved design): at tablet widths "End Stack" spills out of the
  Capture Stack window, some demo step labels ellipsize.
