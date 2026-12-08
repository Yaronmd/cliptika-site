# Cliptika 0.8 Direct — website launch readiness

Status: **ACTIVE: website ready; waiting on the app's GO (RC-D2) and owner decisions.** Branch `claude/site-0.8`
(local only, not pushed). Not deployed: `.md` files are never published.
Updated 2026-12-08. Sources: the app's `docs/0.8.0/DIRECT_WEBSITE_HANDOFF.md` (Cliptika-0.8.0-RC-B) and the app's own
UI strings (Cliptika-0.8.0-Direct `Localizable.xcstrings`).

## 1. How a release reaches the website

```
app: Tools/release-direct.sh prepare  →  <stage>/publish/github/   (DMG, SHA256SUMS.txt, RELEASE_NOTES.md)
                                      →  <stage>/publish/website/  (website-release.json, updates/appcast.xml,
                                                                    updates/Cliptika-X.Y.Z[.de|.es|.he|.ru].html)
owner: GitHub release on Yaronmd/cliptika-releases is public, SHA-256 verified (publish-plan steps 1–2)
site:  python3 tools/release_import.py --stage <stage>/publish/website --public --date YYYY-MM-DD
         checks  website-release.json ↔ signed appcast (version, DMG URL, length, signature) ↔ 5 localized notes
         copies  updates/* byte-for-byte (signed: never edited)            → updates/
         records the version (pending | public | withdrawn)               → releases.json  (Release History)
         points  version, label, minimum macOS, architectures, DMG, SHA-256 → release.json   (every CTA, 5 languages)
       python3 tools/i18n_build.py      Release History rows, localized dates and notes, SHA-256, sitemap
       python3 tools/release_check.py   gate: newest public = release.json version and DMG; appcast + notes present
       commit → owner merges/pushes main → Pages workflow: gate --deploy (also HEADs the DMG and checkout),
       assembles the site, copies updates/ unchanged only when mode is "direct"
app:   Tools/release-direct.sh verify-published --stage <stage>   (DMG bytes + feed byte-identical; must exit 0)
```

No version is typed into any page or language: all of it is in `release.json`/`releases.json`, written by the importer.
What's New (`whats-new.html`) is the only per-release copy to write (then `--missing <lang>` and translate).

**Release History rules.** `pending` = imported, never shown. `public` = listed newest first. `withdrawn` = suppressed
everywhere (unsafe, broken, incompatible): `python3 tools/release_import.py --set-status X.Y.Z withdrawn`. Coming-soon mode
never lists a version. A public version can't be re-imported with different bytes (ship a new version instead). Older
versions show a downgrade note; each row shows its own macOS minimum and architectures.

## 2. Production publication checklist (owner; in this order, stop at the first failure)

1. App GO for RC-D2 (QA focus defects fixed). Codex es/ru notes review done; if notes changed, re-prepare the stage.
2. `Tools/release-direct.sh publish-plan --stage <stage>` → steps 1–2: GitHub release public; `curl … | shasum -a 256` matches.
3. Website, on `claude/site-0.8`:
   1. `python3 tools/release_import.py --stage <stage>/publish/website --public --date <today>`
   2. `release.json`: `mode: "direct"`, `direct.download.available: true`, `direct.checkout.priceConfirmed: true`,
      `direct.checkout.available: true` (checkout + portal URLs are already the handoff's), `direct.verified.notarized`
      (spctl/stapler on the published DMG), `.privacyPolicy` (privacy.html vs the shipped build), `.licenseHelp`
      (Support/Download licence steps vs the shipped build) → `true`.
   3. Refund line on `support.html` (`data-pending="refund-policy"`): approve (delete the attribute) or delete the line.
   4. `python3 tools/i18n_build.py && python3 tools/release_check.py --deploy && python3 tests/check_analytics.py &&
      python3 tests/distribution_test.py && node tests/i18n.test.js && node tests/launch-qa.test.mjs`
   5. Look at http://localhost:4880/ (`python3 tools/serve-local.py 4880`): Download, Release History, Support.
   6. Commit; merge to `main`; push (the push is the deploy).
4. After Pages finishes: `Tools/release-direct.sh verify-published --stage <stage>` → exit 0;
   `curl -sI https://cliptika.app/updates/appcast.xml` → 200, `application/xml`; one test click per CTA in Umami
   (download, buy, release-history) from a test property if possible.
5. Activate sales in Polar only now (owner).

## 3. Rollback

- **First release (0.8.0)**: `git revert <launch commit>` and push. The site returns to Coming soon and the feed disappears
  (installed copies simply find no update, as the app's publish-plan states). Unpublish the GitHub release only if nobody
  can have installed it. Polar: pause sales.
- **Later releases**: `git revert <import commit>` and push: the previous appcast, `releases.json` and `release.json`
  come back together; then `release_import.py --set-status <bad> withdrawn` to keep it out of Release History.
- Never delete a DMG a deployed appcast references. Never reuse a build number. GitHub Pages caches ~10 minutes
  (see §5), so a rollback reaches every client within about 10 minutes.

## 4. Application-side requirements (handoff; the app repo was not modified)

1. `website-release.json.releaseDate` is the **prepare** date; the website uses `--date <publication date>` instead. Optional:
   have publish-plan print the exact importer command for step 3.
2. Confirm for the final build: the optional Finder extension still ships in Direct (privacy.html mentions it); Deactivate
   This Mac notifies Polar (privacy.html says so); Lens reads selected text through Accessibility only on invocation,
   never from secure fields, never stored (privacy.html, from `DirectSelectedText.swift`).
3. Keep `<sparkle:releaseNotesLink>` names as `Cliptika-X.Y.Z.<lang>.html` and the English notes as `Cliptika-X.Y.Z.html`
   (the importer and Release History rely on them, and on the DMG named `Cliptika-X.Y.Z.dmg` under `/releases/download/vX.Y.Z/`).
4. Notes are shown on the website through a sanitizer (lists, paragraphs, bold/italic/code only; the `<h2>` title is dropped).

## 5. Owner-only decisions and actions

| # | Decision / action | Default now |
|---|---|---|
| O1 | Launch GO (RC-D2), publication date | Coming soon |
| O2 | Confirm $14.99 on the site (`priceConfirmed`) | hidden until launch |
| O3 | Refund wording (30 days, by email to support; refund deactivates) — from app DL-4; legal check | `data-pending`, blocks direct deploy |
| O4 | Terms of Service / EULA page: none exists; Polar's checkout terms apply to the purchase. Legal decision | not created |
| O5 | Name the Mac App Store in the "other edition" FAQ (the gate forbids App Store mentions while `appStore.paused`) | "another edition" |
| O6 | GitHub Pages sends `Cache-Control: max-age=600` and allows no custom headers; the app handoff asks ≤ 5 min for the feed. Accept 10 min, or put a CDN in front (no cost needed, but a DNS change) | accept 10 min |
| O7 | Umami: repository variables `UMAMI_WEBSITE_ID`/`UMAMI_SCRIPT_URL`; dashboard goals for the new events | as before |
| O8 | Merge `claude/site-0.8` to `main` and push (deploy) | not pushed |

## 6. Verification on 2026-12-08 (this branch)

- `python3 tools/i18n_build.py --check` PASS (55 pages: 11 × 5 languages); `python3 tools/release_check.py` PASS (coming-soon);
  `python3 tests/check_analytics.py` PASS (55 pages, 0 tracked links before launch; launch preview: 115 download, 15 checkout).
- `python3 tests/distribution_test.py` 13/13 OK (history order, withdrawn hidden, localized notes/dates, sanitizer, importer
  checks, re-publish refusal, launch gate needs feed + history, Apple-silicon-only, invalid configs).
- `node tests/i18n.test.js` 23, `organize` 31, `screenshot-model` 13, `text-direction` 32, `analytics-loader` PASS.
- `node tests/lang-switch.test.mjs` 148 checks; `node tests/launch-qa.test.mjs` 2,832 checks: every page × 5 languages ×
  1440/768/390 × coming-soon and launch preview — lang/dir, no horizontal overflow, no console/network errors, no broken
  internal links, no download/checkout before launch, Release History state; dark mode and keyboard reach on Release History.
- Screenshots: `qa/launch-readiness-2026-12-08/*.jpg` (regenerate as PNG with `SHOTS=<dir> node tests/launch-qa.test.mjs`) (launch preview uses the synthetic fixture stage, not RC content).
- Not verified: real GitHub/Polar URLs online (`--online` needs the public release), Umami events in a live dashboard,
  Safari rendering, real Sparkle update from the deployed feed.

## 7. Continuation checkpoint

- Done: everything in §1–§6; commits on `claude/site-0.8` after 7aa93f9 (see `git log`).
- Exact next step: wait for RC-D2 GO, then §2 step 3 with the real stage (`~/Documents/Cliptika-0.8.0-ReviewBuilds/<RC-D2>/publish/website`).
  Preview it first: `python3 tools/preview_launch.py --stage <that folder>` → http://localhost:4880/_preview/launch/.
- Risks: es/ru notes may change after Codex review (re-import); O3/O4 legal; O6 cache time.
