# Cliptika 0.8 Direct — website launch readiness

> **2026-12-24: 0.9 is the first public release; 0.8 will not ship.** Current status, switches and owner decisions: `LAUNCH_0_9.md`.
> The procedure below still applies; read "0.8" as 0.9 and use the accepted 0.9 build. Item B1 (price inside the app) is closed: the
> 0.9 Direct source contains no price.

> **2026-12-17: homepage v4 implemented locally on `site/v4-homepage`** (owner Website Design GO, OD-W13). Not
> deployed. Everything below still describes the deployed site. Details, gates and evidence: `HOMEPAGE_V4.md`.

Status: **TECHNICAL GO, implementation FROZEN** (owner, 2026-12-10). Checkpoint: commit `5268f36`, local tag
`website-0.8-technical-go`. Site content is unchanged since `a02cf5d`. Launch waits only on (1) the owner's commercial
and legal decisions (`OWNER_LEGAL_REVIEW.md` D1–D9), (2) independent qualification of the app (RC-D3, Codex §23 in the
QA VM) and (3) the owner's final launch authorization. No development, redesign, localization change or repeated
testing until then. QA evidence: §9, `WEBSITE_READINESS_RC-D3.md` (Safari 642/642) and `L10N_REVIEW_RESOLUTION.md`.
Launch safeguards stay in force: `mode: coming-soon`, checkout off, `legal.termsApproved: false`, and the deploy gate.

**DEPLOYED in Coming Soon mode (owner authorization, 2026-12-10).** `origin/main` fast-forwarded `fd3f9ee` → `c8a4dab`
(site content = `5268f36`); Pages run 48605988213 green. `verify_published.py`: PASS, 65/65 files current at
https://cliptika.app/. Live checks: all 5 languages 200, Hebrew `dir="rtl"`, "Coming soon" download, no checkout/DMG/
Polar links, Terms (all languages), `updates/appcast.xml`, `release.json` and every `.md`/tools/tests path answer 404;
Umami config injected; www and http redirect to https://cliptika.app/. Website only: the app, DMG, feed and sales are
not released.
**Update deployed 2026-12-10 (owner-approved fix): `a0bbaf4`**, home feature cards are now whole-card links (Capture →
Capture Stack, Organize → Organize Folder, Transform → Smart Paste, Create → Quick Visuals, per language); feature chips
unchanged. Before deploy: native Safari QA 702/702 (incl. 60 card checks at 1280/600/400 px, 5 languages, Hebrew RTL,
real click + Enter), Chromium hit-test 3,920/3,920, launch-qa 3,725, all unit suites, gate PASS (coming-soon). Pages run
48624698642 green; `verify_published.py` PASS 65/65. Live: 2,840/2,840 card and chip hit-tests (5 languages, 1440–375
px), all 30 chip destinations reachable, real tap on /he/ Organize card → /he/organize-folder.html; Terms, feed and
`release.json` still 404. Rollback point for this update: tag `website-live-before-cards` (`c8a4dab`), same procedure
as below with that tag. Website frozen again.
- **Rollback of this deploy:** the previous live site is local tag `website-live-before-0.8` (`fd3f9ee`). Restore it
  without rewriting history: `git push https://github.com/Yaronmd/cliptika-site.git "$(git commit-tree
  'website-live-before-0.8^{tree}' -p c8a4dab -m 'Roll back to the 0.7 website'):refs/heads/main"`, then
  `python3 tools/verify_published.py` from a checkout of that commit (visible within ~10 minutes).
- Branch `claude/site-0.8` is what `main` now serves (plus local status-only commits). The `origin` push URL stays
  disabled; pushes need the explicit URL and the owner's authorization.
- `.md` files are never deployed.
- Updated 2026-12-10.
- Companion documents:
  - `OWNER_SETUP.md` (Polar, Umami, Safari, GitHub Pages: the owner's setup in one place);
  - `WEBSITE_READINESS_RC-D3.md` (final technical QA against RC-D3: PASS / FAIL / BLOCKED with evidence);
  - `APP_TEAM_REQUESTS.md` (app-team items reconciled with the frozen RC-D2 code, with evidence);
  - `OWNER_LEGAL_REVIEW.md` (Terms, refund, Lifetime, Polar privacy disclosure, pending legal wording, identity fields,
    open questions: everything legal approval needs).

## 1. How a release reaches the website

```
app:   Tools/release-direct.sh prepare  →  <stage>/publish/github/  (DMG, SHA256SUMS.txt, RELEASE_NOTES.md)
                                        →  <stage>/publish/website/ (website-release.json, updates/appcast.xml + 5 notes)
owner: GitHub release on Yaronmd/cliptika-releases public, SHA-256 verified (publish-plan steps 1–2)
site:  python3 tools/release_import.py --stage <stage>/publish/website --public --date YYYY-MM-DD
         checks stage ↔ signed appcast ↔ 5 notes; copies updates/ byte-for-byte; records releases.json; points release.json
         refuses: re-publishing a version with other bytes, a downgrade (older than an imported version), a build
         number not above every imported build (Sparkle would never offer it)
       python3 tools/i18n_build.py && python3 tools/release_check.py      (build + gate)
       commit → owner merges to main and pushes → Pages workflow: build for today's UTC date, gate --deploy, assemble
       python3 tools/verify_published.py   (every published file byte-identical for visitors; waits out the 10-min cache)
app:   Tools/release-direct.sh verify-published --stage <stage>
```

- Versions, prices, the offer end date and the DMG/checkout URLs live only in `release.json` and `releases.json`. The
  build renders them into all five languages.
- What's New is the only per-release copy written by hand (see §8).

## 2. Pricing: $19.99 regular, $14.99 launch offer for 30 days

> **2026-12-13: amount superseded.** Owner decision OD-10: $14.99 for the first 30 days, then a regular price of
> $30–35 with no intermediate price. $19.99 and the $5.00 discount below are the current configuration, not the
> decision. Before `priceConfirmed`, set the chosen regular price in Polar and `direct.checkout.price` and the discount
> to (regular − $14.99). The mechanics below are unchanged. Status: Control Center §3.2.

The configuration lives in `release.json` › `direct.checkout`. Production currently has `priceConfirmed: false` and
`launchOffer.start: ""`, so no price is shown.

```json
"price": "19.99",                                        regular Lifetime Pro price (one-time, lifetime, no subscription)
"launchOffer": {"price": "14.99", "days": 30, "start": ""}   start = the public launch instant in UTC, set at launch
```

**What the site shows**, on the home pricing card and the Download page, in five languages:

| State | Display |
|---|---|
| `start` empty (before launch, price confirmed) | **$19.99** one-time purchase · "Launch offer: $14.99 instead of $19.99 for the first 30 days after release." |
| Offer running | **$14.99** ~~$19.99~~ one-time purchase · "Launch offer: save 25% until ‹end date, HH:MM UTC›. The regular price of $19.99 applies after that." |
| After the offer | **$19.99** one-time purchase |

- The saving is computed and rounded down (19.99 → 14.99 is 25.01%, shown as 25%).
- The end date is localized like the Release History dates, with the time in UTC.
- JSON-LD shows the current price, plus `priceValidUntil` while the offer runs.

**Window: exactly 30 days.** `start` is the launch instant, e.g. `2027-01-04T15:30:00Z` (a bare date means 00:00 UTC).
The offer ends at `start` + 30 × 24 h = `2027-02-03T15:30:00Z`, to the second, on the site and in Polar alike
(`distribution.offer_window`; tested in `distribution_test.test_launch_offer_lasts_exactly_30_days`).

**Automatic transition (no extra infrastructure).**
1. Polar applies the discount until its `ends_at`, then ignores it, so checkout charges $19.99 from that instant. Polar
   docs: "A discount that no longer applies is ignored."
2. The site's `site.js` hides the offer and shows the regular price at the same instant (`data-offer-ends`). This works
   even before any rebuild.
3. The Pages workflow has a daily schedule (00:07 UTC). It rebuilds and deploys only within 48 h after the offer's start
   or end instant (`offer_boundary_recent`), so one late or skipped run is covered. This bakes the regular price into
   the HTML, all translations and the JSON-LD.
   - Scheduled runs work only from `main`.
   - GitHub can delay them.
   - Step 2 covers that gap.

Existing customers keep Lifetime Pro: price changes on Polar affect only new purchases, and Terms › Buying Lifetime Pro says so.

**Polar configuration**: `OWNER_SETUP.md` §1 (product $19.99, $5.00 fixed discount with the same `starts_at`/`ends_at`,
preset on the checkout link with discount codes off, activation limit 2, refunds with "Revoke benefits"). Nothing in
Polar was changed.

**App display price (B1): resolved in RC-D3.** RC-D3 (`5c55658`) shows no amount; the Pro page says the current price
is shown at checkout (`CliptikaPolarLicensing.swift` `displayPrice = ""`). The website and the Polar checkout are now the
only places a price appears.

## 3. Terms of Service and the 14-day refund policy (drafts, not approved)

> **2026-12-13:** final proposed text, D1–D9 status and the January identity fields are in `LEGAL_FINAL_PROPOSAL.md`.
> Refund is 14 days (owner D3). Only the `terms-approval` and `legal-entity` markers remain; the other markers in the
> table below were resolved.

`terms.html` exists in five languages with sections:
- who we are;
- licence (Free, Lifetime Pro up to 2 Macs, "lifetime");
- buying through Polar as reseller and merchant of record;
- price and launch offer, with the existing-customer guarantee;
- **14-day refund policy**;
- fair use;
- updates;
- privacy;
- warranty and liability;
- governing law;
- changes;
- contact.

**Draft protection.** `release.json` › `legal.termsApproved: false` means:
- the page carries a visible draft banner and `noindex`;
- it is not in the sitemap or footer;
- the Pages workflow deletes it from the deployed site;
- Support shows no refund promise;
- checkout cannot be made available.

Polar's §9.5 requires published refund terms before selling. When the owner approves:
1. delete the banner, the "Draft for owner review" line and every `data-pending` marker in `terms.html`;
2. set `termsApproved: true`.

The gate refuses an approved page that still carries draft markers. The footer link, sitemap entry and Support refund
line then appear in all languages.

**Items flagged for the owner** (each is an HTML comment `OWNER:` plus a `data-pending` marker in `terms.html`):

| Marker | Needs |
|---|---|
| `legal-entity` | Legal name, form and address of the seller behind "YBMG Studio", plus any registration or VAT number to show |
| `lifetime-definition` | Confirm "lifetime" = no renewal fee, for as long as Cliptika is offered (not every future product or edition) |
| `refund-policy` | Resolved 2026-12-13 (D3): 14 days, no reason needed, full refund through Polar, licence revoked on all Macs |
| `end-of-development` | Approve "installed copy keeps working; Pro never turns off for being offline and stays active while the key is valid with Polar" (matches the app's behaviour, C1) |
| `liability` | Warranty disclaimer and liability wording (legal review) |
| `governing-law` | Governing law and courts |
| `terms-approval` | The draft banner itself |

**Polar compatibility of the refund draft** (Polar docs and Merchant Terms, read 2026-12-08; not legal advice):
- The merchant refunds through Sales › Orders › Refund order. Full or partial refunds are possible.
- Payment fees are not returned to the merchant, so each refund costs the fee.
- "Revoke benefits" is preselected for one-time purchases and removes the license key. This matches "stops working on all
  Macs" (app question C2).
- Polar may itself refund within 10 days, or to prevent a chargeback, even where the merchant's policy is stricter. A
  30-day policy is more generous, so there is no conflict.
- Polar's Merchant Terms §9.2 say the site must reflect Polar's status as reseller. The checkout fine print, Support and
  Terms now say "Polar, our reseller and merchant of record".
- §9.5 requires disclosure of material terms, pricing and refund eligibility. These are on Terms and the pricing cards.
- **Not verified:** Polar's Buyer Terms, and how Polar applies the EU/UK 14-day withdrawal right to digital content.
  Polar is the seller to the consumer. The 30-day policy exceeds 14 days, but the owner should confirm the wording with
  Polar or a lawyer.

## 4. Publication order: no buy button before checkout works

1. **App GO** for RC-D3 (`Direct-RC-D3-5c55658`, build 28). If the es/ru notes change, re-prepare the stage.
2. **GitHub release** public, and its SHA-256 matches (`publish-plan` steps 1–2).
3. **Polar ready, not advertised:**
   - product price $19.99;
   - launch discount with `starts_at` = the launch instant, `ends_at` = + 30 days (`OWNER_SETUP.md` §0–§1);
   - preset on the checkout link, discount codes off;
   - product active.
   Open the checkout link in a private window: it must show Cliptika Lifetime Pro at **$14.99** (from $19.99). Close the
   page without paying. Also open the customer portal link.
4. **Terms approved** (§3). App items: all confirmed in the frozen code except B1 (display price, §2) and the Polar
   activation-limit setting (C3) — see `APP_TEAM_REQUESTS.md`.
5. **Website commit**, on `claude/site-0.8`:
   1. `python3 tools/release_import.py --stage <stage>/publish/website --public --date <launch day>`
   2. Edit `release.json`:
      - `mode: "direct"`;
      - `download.available: true`;
      - `checkout.priceConfirmed: true`;
      - `checkout.available: true`;
      - `checkout.launchOffer.start: "<launch instant, e.g. 2027-01-04T15:30:00Z>"`;
      - `legal.termsApproved: true`;
      - `verified.notarized`, `verified.privacyPolicy` and `verified.licenseHelp` set to `true`.
   3. `python3 tools/i18n_build.py && python3 tools/release_check.py --deploy --online`.
      `--online` checks that the DMG and checkout links answer.
   4. Run the suites in §9 and look at http://localhost:4880/ (`python3 tools/serve-local.py 4880`).
   5. Commit. Merge to `main` and push at the launch instant (not before: until `start` the site shows no running offer).
6. **After the Pages run is green:**
   - `python3 tools/verify_published.py` must reach PASS. It polls up to 15 minutes because of the 10-minute cache.
   - Then run `Tools/release-direct.sh verify-published --stage <stage>`.
7. Only now announce the launch.

The whole sequence (coming soon → import → checkout blocked without price/Terms → launch → stale edge → current → offer
end → rollback) is rehearsed by `python3 tests/launch_sequence_test.py` in a throwaway repository with a local Pages
stand-in, using `tools/assemble_site.py` — the same assembly the workflow runs.

Alternative, if Polar can't be ready on the launch day: deploy step 5 with `checkout.available: false`. The site then
shows the download and the price, but no buy button. Repeat steps 3–6 later, with `start` set to the day sales open.
Under the owner's wording, "launch" is then the sales opening.

## 5. Rollback

- **First release:** `git revert <launch commit>` and push. The site returns to Coming soon and the feed disappears.
  Pause the Polar product. Unpublish the GitHub release only if nobody can have installed it.
- **Later releases:** `git revert <import commit>` and push. The previous appcast, Release History and download return
  together. Re-importing an older stage is refused on purpose.
- To hide a bad *older* version: `release_import.py --set-status X.Y.Z withdrawn`. Withdrawing the *current* version
  alone fails the gate, so revert instead.
- Never delete a DMG that a deployed appcast references, and never reuse a build number.
- A rollback reaches every visitor and Sparkle client within about 10 minutes. `verify_published.py` confirms it.

## 6. Hosting cache (accepted: 10 minutes)

GitHub Pages sends `Cache-Control: max-age=600`, and its CDN ignores query strings. A unique `?verify=` query was answered
from the same cached object (Age 11 s, `x-cache: HIT`, measured 2026-12-08). So nothing outside GitHub can force a fresh
copy.

`tools/verify_published.py` therefore:
- fetches every published file exactly as a visitor or Sparkle does;
- compares the bytes with the commit;
- repeats every 30 s;
- exits 0 when all files match;
- exits 2 if a file still differs within the 11-minute cache window ("run again");
- exits 1 if a file still differs after the window, the draft Terms are reachable, or a DMG/checkout link fails.
- The scheduled offer-end rebuild and a rollback are subject to the same window; both are covered by the rehearsal.

No CDN or extra infrastructure was added.

## 7. SEO audit (`python3 tests/seo_test.py`)

Pass on every page × language:
- title and description;
- `lang`/`dir`;
- self canonical;
- hreflang for 5 languages + x-default, reciprocal;
- Open Graph and Twitter tags matching each page's title, description, URL and locale;
- og:image is 1200×630 and exists;
- valid JSON-LD (SoftwareApplication; the paid offer only when checkout is live);
- sitemap matches the published pages exactly;
- robots.txt points to the sitemap and disallows `/updates/` and `/_preview/`.

Fixed in this pass:
- Terms had Privacy's social title and description;
- What's New `<title>` was stale ("— Quick Visuals") and didn't match its social title.

Done in the final pass (tests enforce each):
- localized social images `assets/og/cliptika-og-{en,de,he,es,ru}.png` (1200×630, `tools/og-images.mjs`), og:image and
  twitter:image per language, translated alt text;
- every description ≤170 characters (de/es/ru shortened);
- a localized `404.html`: language from the path, then the reader's saved choice, then the browser; noindex; catalog
  labels; root-absolute links; served with status 404 by GitHub Pages and by `tools/serve-local.py`.

Editorial review (all five languages, after the owner's Hebrew feedback):
- Hebrew social tagline is now „כלי עבודה חכמים למק”; title, description and headings rewritten; the clipboard is
  always "לוח ההעתקה" (exact quoted app labels such as "הגדרות ‹ לוח" keep the app's wording).
- Russian and Spanish marketing pages and interactive demos were rewritten where they read as machine translation
  (e.g. code samples translated, "lowercase" as "maletín", formal/informal mixing). Terminology follows the frozen app's
  ru/es strings; Spanish uses tú throughout.
- German: consistency fixes only.
- What's New now names the app's real commands, Instant Chart and Instant Flow (it said Quick Chart / Quick Flow).
- `tools/i18n_build.py` rejects a translation whose `{placeholders}` differ from the English.
- Unused stale catalog keys are left in place (harmless; the build ignores them).
- The language menu's accessible label ("Language: …") was English in every language; it is now translated, and
  `i18n_build.py --check` fails if it is missing.
- Review package for one independent editorial pass: `python3 tools/l10n_export.py` writes
  `WEBSITE_LOCALIZATION_REVIEW.xlsx` (coverage summary + 10 area sheets) and `.csv`, from the generated site, and
  checks every translation against the rendered output (exit 1 on a mismatch). Current export: 949 unique strings,
  0 missing, 0 mismatches. Not deployed. The dormant demo-video player in `script.js` (no page uses it) has English-only
  labels; they are listed, marked "not shown".

Independent localization review, resolved in one pass (`L10N_REVIEW_RESOLUTION.md`):
- 160 proposed corrections, each matched by String ID, Key, language and current text: 119 applied (8 with a small
  adjustment for markup, bidi marks or grammar), 16 rejected because they would rename quoted app commands (forwarded,
  `APP_TEAM_REQUESTS.md` E3), 1 superseded, 20 LEGAL REVIEW kept pending, 4 signed release notes forwarded (E2).
- 19 verification flags checked against the RC-D2 source. Inaccurate claims were rewritten in all five languages:
  clipboard restore (not over a newer copy), Lens scope, Organize Folder (Undo covers the last run, never overwrites,
  crash recovery), free limits and quota ("3 each", 20 Pins / 3 Collections), the Hebrew OCR limit, concealed vs
  pattern-detected sensitive content, downgrade backup, Sparkle checks only if allowed, Developer ID wording, and Release
  History "versions available for download".
- **Owner review needed:** the privacy policy said "Nothing else is sent" to Polar. Activation also sends the Mac's name
  and the Cliptika version, so the policy now lists them.
- 43 site labels that quote app commands now use the app's own translations.
- Russian social image regenerated (new tagline); the other four are unchanged.

Remaining (owner accounts): Search Console / Bing verification and sitemap submission (`OWNER_SETUP.md` §5).

## 8. What's New from release metadata (review)

Release History is already generated from release metadata: the signed, localized notes per version, with dates,
requirements and DMG. What's New is a curated marketing page with screenshots and positioning. Generating it from the
notes would lose that, and the notes are signed HTML that must not be rewritten.

Recommendation:
- Keep What's New hand-written for feature releases (x.y).
- For patch releases (x.y.z), change nothing: Release History and the in-app notes cover them, and the What's New label
  follows `release.json`.
- If releases become frequent, add an optional `highlights` list (5 languages) to the app's `website-release.json`. The
  importer could render it as a short "Also new" block.
- Not needed for 0.8.
- Enforced: `tests/launch_sequence_test.py` checks that a launch adds the version to Release History in every language
  and changes nothing in What's New outside its generated blocks.

## 9. Verification on 2026-12-08 (this branch)

| Check | Result |
|---|---|
| `python3 tools/i18n_build.py --check` | PASS (60 pages: 12 × 5 languages) |
| `python3 tools/release_check.py` | PASS (coming-soon) |
| `python3 tests/check_analytics.py` | PASS (0 tracked links before launch) |
| `python3 tests/distribution_test.py` | 15 OK (prices and offer states, exact 30 × 24 h window and boundary schedule, Terms draft/approval, import, gate) |
| `python3 tests/release_flow_test.py` | 2 OK (0.8.0 → 0.8.1, downgrade and stale build refused, revert rollback, withdrawals) |
| `python3 tests/launch_sequence_test.py` | 1 OK: the full launch rehearsal (§4) incl. stale edge, offer end and rollback |
| `python3 tests/verify_published_test.py` | 4 OK |
| `python3 tests/seo_test.py` | 4 OK (incl. localized og:image, descriptions ≤170, localized 404) |
| `node tests/i18n.test.js` / `organize` / `screenshot-model` / `text-direction` / `analytics-loader` | 23 / 31 / 13 / 32 / PASS |
| `node tests/lang-switch.test.mjs` | 148 checks |
| `node tests/launch-qa.test.mjs` | 3,725 checks (pages × 5 languages × 3 widths, coming-soon and launch; offer display and expiry swap; localized 404 at 1440 and 390 px) |
| `node tests/umami-delivery.test.mjs` | 7 checks (real Umami Cloud tracker; sends captured locally, none reached Umami) |

- **Fixed in this pass:** the workflow's header-block check would have failed on the new `404.html`; the assembly
  moved to `tools/assemble_site.py` (byte-identical output to the old shell step, compared) and exempts it.
- `tests/safari_qa.py`: 642/642 PASS on 2026-12-10 (`WEBSITE_READINESS_RC-D3.md` item 9).
- **Not verifiable from here:** real GitHub, Polar and Umami online; the Polar discount in checkout; a real Sparkle
  update from the deployed feed; the scheduled workflow on GitHub (runs only from `main`).

## 10. Final owner checklist

Before launch day
- [ ] Approve or edit the Terms and refund policy (§3): legal entity and address, governing law, liability wording,
      "lifetime" definition, EU/UK withdrawal wording (Polar or a lawyer). Then remove the draft markers and set
      `legal.termsApproved: true`.
- [ ] Decide B1: ship 0.8.1 with the app's Pro-page price at $19.99 (or none) before the offer ends.
- [ ] Polar (`OWNER_SETUP.md` §1): product $19.99, activation limit 2, discount $5.00 with the launch window, preset on
      the checkout link, codes off. Don't activate anything early; don't buy.
- [ ] Optional: Umami variables and goals (§2), Search Console (§5). (Safari QA done: 642/642, 2026-12-10.)

Launch (in this order, §4)
- [ ] RC-D3 GO; GitHub release public; DMG SHA-256 `31b203fa…fe9260` matches the stage.
- [ ] Checkout link in a private window shows $14.99 after `starts_at`; close without paying.
- [ ] Import the stage, set `release.json` (launch instant in `launchOffer.start`), `release_check.py --deploy --online`
      PASS, suites PASS; merge to `main` and push at the launch instant.
- [ ] Pages run green → `python3 tools/verify_published.py` exit 0 → `Tools/release-direct.sh verify-published` → announce.

After
- [ ] At `start` + 30 days: site and checkout show $19.99; the next 00:07 UTC run deployed; `verify_published.py` exit 0.
- [ ] If anything is wrong: `git revert <launch commit>`, push, pause the Polar product, `verify_published.py` (§5).

## 11. Continuation checkpoint

- **State:** TECHNICAL GO, frozen at `5268f36` (tag `website-0.8-technical-go`). Nothing is pushed or deployed, and
  checkout is not active.
- **Allowed changes before launch:** only what the owner authorizes. These are the approved legal wording
  (`OWNER_LEGAL_REVIEW.md`), then `termsApproved: true`, and the launch-day steps in §4 (RC-D3 import, `release.json`
  switch, gate, suites, merge and push by the owner).
- **On a newer app candidate:** re-run only `release_import.py` with `preview_launch.py --stage`, and the read-only
  checks in `APP_TEAM_REQUESTS.md`.
