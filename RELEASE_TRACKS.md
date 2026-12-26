# Cliptika app ↔ website release tracks

> **Historical (0.6/0.7).** Current: `LAUNCH_0_9.md`.

One page, kept current by hand. Not deployed (the Pages workflow copies an explicit file list; `.md` files stay out).
Last updated: 2026-11-22 (polish pass).

## Now

| | Production | Staging (next) |
|---|---|---|
| App | **Cliptika 0.6.0** (Build 22), submitted to the Mac App Store, in review, not yet public | **Cliptika 0.7.0**, in development on `develop/0.7.0` (Dev app only) |
| Website branch | `main` (`origin/main` @ `21b7da7`); deploys only from `main` via `.github/workflows/pages.yml` | `site/0.7.0` (this branch); push disabled; contains everything in `origin/main` |
| Website content | 0.6.0 marketing, "Coming soon" CTAs, no App Store link yet | 0.6.0 content plus all 0.7.0 pages and copy below |
| Pending switch | `site/0.6.0-appstore-cta` @ `36b14bf`: replaces "Coming soon" with the App Store link + click tracking. Prepared, **not applied** — waits for the live listing URL and owner approval | — |

## Features waiting on the 0.7.0 release (staging only)

- **Organize Folder** — new page `organize-folder.html` with the interactive demo (before → preview → organize → undo,
  File type / Month / Year); teasers on Home (desktop band, one phone row), Lens and What's New; links from every
  "More features" grid. Polish pass: the preview mirrors the app's clearer preview ("Files to organize", "N files
  moving", "renamed safely", a one-line reason for each renamed file, collapsed "Already in <folder>" list,
  expandable "Stays where it is").
- **What's New in 0.7** (`whats-new.html`) — Screenshot Import (one switch, ⌘V, history-only option), Organize Folder,
  Clipboard to File, Text Templates, Smart Paste suggestions for the destination app, Fix Text Direction, Collection
  icons/colors (Free), Hebrew.
- **Smart Paste text fixes** — a "Fix Text" category in the shared Smart Paste demo (desktop homepage and
  `smart-paste.html`) with two examples: "Wrong keyboard" = Fix Keyboard Layout (0.6.0; its demo existed in the first site
  version and was removed on 2026-11-11 "until it ships"; restored: `akuo nv bang` → `שלום מה נשמע`) and "Hebrew + English"
  = Fix Text Direction (0.7.0, D-46/D-47): "Alex, אפשר לדחות את הפגישה למחר ב-10:30?", app engine output, real browser
  bidi. Both Free. Deep links `smart-paste.html#fix-keyboard-layout` / `#fix-text-direction`. Homepage keeps every approved
  category (JSON & Developer, Case & Naming, Translate, Lines & Cleanup, Links & URLs, Images) plus Fix Text.
- **Desktop Organize Folder** — the homepage section shows a Before → After by default (the sample Downloads folder's
  13 loose files → 8 folders with counts, "Images" already there, 3 items that stay), computed by organize.js's planner
  (`home-organize.js`), so it can't drift from the demo. "Try the interactive demo" swaps it for the full demo inside the
  same card (markup from organize-folder.html, organize.js engine); the same button ("Close the demo") or Escape swaps
  back. Phones keep the Organize Folder page. organize.js now exposes its file/folder glyph helpers (no logic change).
- **Architecture unchanged** — desktop is the one-page homepage (nav scrolls in place); phones keep the short homepage and
  feature pages. Local preview: `python3 tools/serve-local.py` (see README). Tests: `node tests/text-direction.test.js`;
  render check `tests/text-direction.render.html`.
- **Support** — screenshot guidance (Cliptika's own ⌥⇧S Selection / ⌥⇧F Full Screen screenshots first, both Free — Screenshot Model D), language chosen in Cliptika
  Settings (English by default).
- **Privacy** — Screenshot Import / Organize Folder / Clipboard to File folder-access wording.
- **Free & Pro** — Templates 3 Free; Organize Folder 3 free runs (only runs that move files count), unlimited + rules
  in Pro; Screenshot Import 1 folder Free; Collections customization Free.
- `sitemap.xml` and the Pages file list include the new pages (`organize-folder.html`, `whats-new.html` and their CSS/JS).

## Coming Soon deployment (added 2026-11-30)

`release.json` `"mode": "coming-soon"` lets `site/0.7.0` go public **before** the app: the Pages gate
(`tools/release_check.py --deploy`) then forbids App Store links and availability claims in every language instead of
requiring the live App Store version. Every product claim was re-checked against the frozen app candidate `2fde506`
(see `docs/0.7.0/launch/WEBSITE_READINESS.md` in the app repo). Deploying still needs the owner's explicit approval; the
claims about Screenshot Import and Selection Screenshot are subject to the independent E2E results for that candidate.

## Publication gate for switching `site/0.7.0` to "live" (all three required)

1. Cliptika 0.7.0 is approved **and publicly available** in the Mac App Store (Apple approval alone is not enough while
   Manual Release is pending).
2. Every advertised feature and limit matches the released build (re-check `docs/0.7.0/` in the app repo:
   capability matrix, Free/Pro, What's New).
3. The product owner explicitly approves the website deployment.

## Release sync steps (when the gate is met)

1. If the 0.6.0 CTA switch has landed on `main` by then, merge `origin/main` into `site/0.7.0` first and resolve the
   CTA lines (keep the live App Store link everywhere, including the new pages' CTA sections).
2. Replace "Coming soon" / "Coming to the Mac App Store" on the 0.7.0 pages with the same App Store link and
   `data-umami-event-placement` values (see README).
3. Re-run `python3 tests/check_analytics.py`, `node tests/analytics-loader.test.js`, `node tests/organize.test.js`.
4. Preview locally (`python3 -m http.server 4872 --bind 127.0.0.1` in this folder), desktop + phone, Light + Dark.
5. With owner approval only: open the PR `site/0.7.0` → `main`, merge, and let the Pages workflow deploy.

## Outstanding marketing / App Store items for 0.7.0

- App Store: What's New (en/he drafts in the app repo `docs/0.7.0/RELEASE_MATERIALS.md`), Hebrew localization of the
  listing, new screenshots from the release build (Organize Folder preview, Screenshot Import setting, Templates).
- Website: real-app screenshots or a short video for Organize Folder (the demo uses sample data), OG image refresh if
  desired; App Store links once live.
- No IAP, price, privacy-label or entitlement change is planned for 0.7.0.
- Website localization (2026-11-24): English (default), `/de/` and `/he/` generated from the English pages (see README › Localization).
  0.7.0 app languages: English, German, Hebrew (D-48). Minimum macOS 15.2 (D-61 → D-68, 2026-11-26).
