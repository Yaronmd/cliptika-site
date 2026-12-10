# Website readiness against RC-D3 (2026-12-10)

Candidate: Cliptika Direct RC-D3, 0.8.0 (28), commit `5c55658`. Stage: `~/Documents/Cliptika-0.8.0-ReviewBuilds/Direct-RC-D3-5c55658`.
Website: branch `claude/site-0.8`. Content is final at `a02cf5d` and unchanged in this pass. Nothing was pushed,
deployed or published. Production stays Coming soon. No checkout was activated and no price was changed.

## Results

| # | Area | Result | Evidence |
|---|---|---|---|
| 1 | RC-D3 stage imports into the website | **PASS** | `tools/preview_launch.py --stage <RC-D3>/publish/website`. The appcast and five signed notes are copied byte for byte (`cmp`: 6 of 6 identical). SHA-256 `31b203fa…fe9260` and the GitHub DMG URL land in `release.json`. |
| 2 | Real import and launch switch (scratch copy of `HEAD`) | **PASS** | `release_import.py --stage … --public --date 2026-12-10` succeeds. With `mode: direct`, download available and the launch verifications marked, `release_check.py` gives PASS (download live, checkout price only). The download page renders "Version 0.8.0 · Disk image (.dmg) · macOS 15.2 or later · Apple silicon and Intel" plus the SHA-256, and Release History lists 0.8.0. |
| 3 | Checkout stays blocked while Terms are a draft | **PASS** | Same scratch copy with `checkout.available: true`: `release_check.py` gives FAIL, "legal.termsApproved must be true before checkout is available". |
| 4 | Website claims vs the RC-D3 binary and source | **PASS** | RC-D3 Info.plist: 0.8.0 (28), `LSMinimumSystemVersion` 15.2, feed `https://cliptika.app/updates/appcast.xml`, `SUScheduledCheckInterval` 86400, `SUEnableAutomaticChecks` and `SUAutomaticallyUpdate` unset (Sparkle asks once; installing needs consent), `SUEnableSystemProfiling` false. `lipo`: x86_64 arm64. `git diff a3a33fa 5c55658` touches none of the code behind the site's claims (paste restore, Organize, free limits and quota, OCR, sensitive content). The Polar activation payload is unchanged (`label` = the Mac's name, `meta {app, version}`), so the corrected privacy text still holds. |
| 5 | In-app price (B1) | **PASS (resolved by RC-D3)** | `displayPrice = ""`: the app states no amount. The website and checkout are the only places a price appears. |
| 6 | Release notes used by the site and the export | **PASS** | RC-D3 notes are byte-identical to RC-D2's. `tools/l10n_export.py` now reads the RC-D3 stage; the CSV is unchanged (949 strings, 0 missing, 0 mismatches). |
| 7 | Layouts in all 5 languages, mobile/tablet/desktop, RTL, overflow, language switching, demos, pricing (offer → regular swap), Release History (Chromium) | **PASS (carried forward)** | Recorded at `a02cf5d`, and the site content is unchanged: `launch-qa` 3,725 checks (coming-soon and launch states), `lang-switch` 148, `umami-delivery` 7, plus 13 unit suites. Not repeated, as requested. |
| 8 | Spot check of the RC-D3 launch preview at 375 px | **PASS** | Hebrew Release History (RTL, 0.8.0 with the notes, release date, macOS 15.2, Apple silicon and Intel) and the Russian download page (CTA, version line, SHA-256, Developer ID line) render without overflow. |
| 9 | Native Safari (WebKit) QA: `tests/safari_qa.py` | **PASS** | **642 of 642 checks** in Safari via `safaridriver`, after the owner fully quit Safari. Covers the coming-soon site and the launch preview, 5 languages × 12 pages, at 1280 px and 600 px: `lang`/`dir` (Hebrew RTL), no horizontal overflow, no download or checkout links before launch, the launch offer shown with the regular price hidden and then swapped once the offer ends, and the language switch landing at the top of the new page. The first successful session (513 of 642) exposed three harness bugs, now fixed in `tests/safari_qa.py`: (a) the language preference stored by its own switch test leaked into the next round, so English pages correctly redirected to German mid-check; (b) the price-swap check loaded `site.js` by a relative path that doesn't exist in language folders; (c) the switch check awaited a result inside the page it was navigating away from. None was a site defect. |
| 10 | Deployed-site checks (`verify_published.py`, `release-direct.sh verify-published`) | **BLOCKED (by design)** | Nothing is deployed. These run after the owner's publish (`LAUNCH_READINESS.md` §4). |

No genuine website defects were found. Changes in this pass are documentation, tooling and the Safari harness only:
- `tools/l10n_export.py`: default notes path moved from RC-D2 to RC-D3 (identical output).
- `LAUNCH_READINESS.md`, `APP_TEAM_REQUESTS.md`, `OWNER_LEGAL_REVIEW.md`: RC-D3 references; B1 marked resolved.
- `tests/safari_qa.py`: the three harness fixes in item 9.
- This report.

## Discrepancies in the app-side handoff (RC-B `docs/0.8.0/DIRECT_WEBSITE_HANDOFF.md`, not edited here)

The website is correct on each of these points. The handoff should be updated by its owner so that future copy follows the code:
- §0 and §2 still say **build 27**. RC-D3 is build 28.
- §3 Privacy says licensing sends "only the licence key and a salted hash". Activation also sends the Mac's name and the
  Cliptika version (`CliptikaPolarLicensing.swift:272–274`, `:428`).
- §3 Updates says "checks about once a day" without the condition. Sparkle checks automatically only after the user
  allows it (it asks once).
- §3 Price still says "$14.99 one-time". §0 already notes that RC-D3 states no amount. The site shows $14.99 during the
  offer and $19.99 after, from `release.json`.

## Owner-only actions remaining

1. **Legal approval:** `OWNER_LEGAL_REVIEW.md` (D1–D9). Checkout cannot be enabled before it (item 3).
2. **App release authorization:** RC-D3 GO after Codex §23 in the QA VM.
3. **Launch day**, in the order of `LAUNCH_READINESS.md` §4:
   - make the GitHub release public and verify the SHA-256;
   - confirm the Polar price and discount window;
   - `release_import.py --stage <RC-D3>/publish/website --public --date <launch day>`;
   - set `release.json` (`mode: direct`, availability, `priceConfirmed`, `verified.*`, `launchOffer.start`);
   - `release_check.py --deploy --online`, then the suites;
   - merge to `main` and push;
   - `verify_published.py` and `release-direct.sh verify-published`.
