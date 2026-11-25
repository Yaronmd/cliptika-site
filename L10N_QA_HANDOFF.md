# Localization quality review: handoff (Status: COMPLETE)

Completed 2026-11-25 on `site/0.7.0` (local only; not pushed, merged or deployed).

- Hebrew: hero headline sized for Hebrew (no longer cut off), no negative tracking, balanced headings; Cliptika's own panels
  (menu-bar window, Smart Paste/Lens, Capture Stack, Organize Folder, story bars) are right-to-left like the Hebrew app,
  while documents, code, Finder and the macOS menu bar (English Mac) stay left-to-right; Hebrew mail/chat follow their own
  direction; ⌘/⌥ shortcuts kept in order (U+200E), "ב-Mac" kept on one line (U+2060), "·" separators held in RTL order,
  Hebrew quotation marks; What's New template field and result read right-to-left.
- German: Capture Stack window buttons fit (keyboard hint hidden; secondary button and Shortcuts link hidden below 1100 px),
  story bar no longer truncates (result named without its note), shorter tab labels, macOS menu bar shown in English,
  Organize folder names wrap like Finder, balanced headings.
- Copy: 96 German and 68 Hebrew strings reworded, 122 more Hebrew strings corrected for direction marks and quotation marks (headings, cards, demo captions, legal headings); App Store drafts
  revised (all 18 fields within limits). No native-speaker review has taken place.
- macOS 15 minimum: consistent on all 24 pages and in the App Store drafts.
- Evidence: `qa/l10n-review-2026-11-25/` (before/after). Tooling: `tests/visual/`.
