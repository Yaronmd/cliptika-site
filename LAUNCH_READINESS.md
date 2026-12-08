# Cliptika 0.8 Direct — website launch readiness

Status: **ACTIVE: website ready for launch, waiting on the app's GO (RC-D2), owner decisions and the app team's
confirmations.**
- Branch `claude/site-0.8` (local only, not pushed). Production stays Coming soon.
- `.md` files are never deployed.
- Updated 2026-12-08.
- Companion documents:
  - `APP_TEAM_REQUESTS.md` (questions to the app team);
  - `ANALYTICS_GOALS.md` (Umami goals and funnels).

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

The configuration lives in `release.json` › `direct.checkout`. Production currently has `priceConfirmed: false` and
`launchOffer.start: ""`, so no price is shown.

```json
"price": "19.99",                                        regular Lifetime Pro price (one-time, lifetime, no subscription)
"launchOffer": {"price": "14.99", "days": 30, "start": ""}   start = the actual public launch date (UTC), set on launch day
```

**What the site shows**, on the home pricing card and the Download page, in five languages:

| State | Display |
|---|---|
| `start` empty (before launch, price confirmed) | **$19.99** one-time purchase · "Launch offer: $14.99 instead of $19.99 for the first 30 days after release." |
| Offer running | **$14.99** ~~$19.99~~ one-time purchase · "Launch offer: save 25% through ‹last day› (UTC). The regular price of $19.99 applies after that." |
| After the offer | **$19.99** one-time purchase |

- The saving is computed and rounded down (19.99 → 14.99 is 25.01%, shown as 25%).
- The last day is localized like the Release History dates.
- JSON-LD shows the current price, plus `priceValidUntil` while the offer runs.

**Window.** The offer runs from `start` 00:00 UTC to `start + 30 days` 00:00 UTC. Example: start 2027-01-04 means the last
offer day is 2027-02-02 and the regular price applies from 2027-02-03 00:00 UTC.
- If launch happens late in the UTC day, buyers get slightly less than 30 × 24 hours.
- Set `days: 31` if the owner wants at least 30 full days from the launch moment.

**Automatic transition (no extra infrastructure).**
1. Polar applies the discount until its `ends_at`, then ignores it, so checkout charges $19.99 from that instant. Polar
   docs: "A discount that no longer applies is ignored."
2. The site's `site.js` hides the offer and shows the regular price at the same instant (`data-offer-ends`). This works
   even before any rebuild.
3. The Pages workflow has a daily schedule (00:07 UTC). It rebuilds and deploys only on the offer's start day, end day and
   the day after. This bakes the regular price into the HTML, all translations and the JSON-LD.
   - Scheduled runs work only from `main`.
   - GitHub can delay them.
   - Step 2 covers that gap.

Existing customers keep Lifetime Pro: price changes on Polar affect only new purchases, and Terms › Buying Lifetime Pro says so.

**Polar configuration** (owner, in the Polar dashboard; nothing here was changed):
1. Lifetime Pro product price: **$19.99**. The handoff's current display price is $14.99, so change it before launch.
   Polar: "You can change the amount of a fixed price at any time"; existing orders are unaffected.
2. Discount "Launch offer":
   - fixed amount **$5.00 USD**, rather than 25%, so the result is exactly $14.99;
   - limited to the Lifetime Pro product;
   - `starts_at` = `start`T00:00:00Z;
   - `ends_at` = (`start` + 30 days)T00:00:00Z;
   - no redemption limit.
3. Checkout link (the one in `release.json` › `checkout.url`):
   - preset that discount;
   - turn **off** "Allow discount codes", so the preset can't be swapped or removed.
4. Once the discount has been redeemed its terms are locked. To change the window, create a new discount and preset that.

## 3. Terms of Service and the 30-day refund policy (drafts, not approved)

`terms.html` exists in five languages with sections:
- who we are;
- licence (Free, Lifetime Pro up to 2 Macs, "lifetime");
- buying through Polar as reseller and merchant of record;
- price and launch offer, with the existing-customer guarantee;
- **30-day refund policy**;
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
| `refund-policy` | Approve: 30 days, no reason needed, full refund through Polar, licence revoked on all Macs |
| `end-of-development` | Approve "installed copy keeps working, Pro stays active", after the app team answers C1 |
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

1. **App GO** for RC-D2. If the es/ru notes changed after Codex's review, re-prepare the stage.
2. **GitHub release** public, and its SHA-256 matches (`publish-plan` steps 1–2).
3. **Polar ready, not advertised:**
   - product price $19.99;
   - launch discount with `starts_at` = launch day 00:00 UTC;
   - preset on the checkout link, discount codes off;
   - product active.
   Open the checkout link in a private window: it must show Cliptika Lifetime Pro at **$14.99** (from $19.99). Close the
   page without paying. Also open the customer portal link.
4. **Terms approved** (§3) and app confirmations A1–A3 and B1 settled (`APP_TEAM_REQUESTS.md`).
5. **Website commit**, on `claude/site-0.8`:
   1. `python3 tools/release_import.py --stage <stage>/publish/website --public --date <launch day>`
   2. Edit `release.json`:
      - `mode: "direct"`;
      - `download.available: true`;
      - `checkout.priceConfirmed: true`;
      - `checkout.available: true`;
      - `checkout.launchOffer.start: "<launch day>"`;
      - `legal.termsApproved: true`;
      - `verified.notarized`, `verified.privacyPolicy` and `verified.licenseHelp` set to `true`.
   3. `python3 tools/i18n_build.py && python3 tools/release_check.py --deploy --online`.
      `--online` checks that the DMG and checkout links answer.
   4. Run the suites in §9 and look at http://localhost:4880/ (`python3 tools/serve-local.py 4880`).
   5. Commit. Merge to `main` and push on the launch day itself, which must be the same UTC date as `start`.
6. **After the Pages run is green:**
   - `python3 tools/verify_published.py` must reach PASS. It polls up to 15 minutes because of the 10-minute cache.
   - Then run `Tools/release-direct.sh verify-published --stage <stage>`.
7. Only now announce the launch.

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

Remaining gaps, all optional:
- (1) 8 localized meta descriptions are longer than 170 characters and may be cut in results:
  - de: quick-visuals, whats-new;
  - es: smart-paste, lens, quick-visuals, whats-new;
  - ru: quick-visuals, whats-new.
- (2) One English og:image for every page and language.
- (3) No custom `404.html`, so GitHub's default page is shown.
- (4) Search Console / Bing Webmaster verification and sitemap submission need the owner's accounts.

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

## 9. Verification on 2026-12-08 (this branch)

| Check | Result |
|---|---|
| `python3 tools/i18n_build.py --check` | PASS (60 pages: 12 × 5 languages) |
| `python3 tools/release_check.py` | PASS (coming-soon) |
| `python3 tests/check_analytics.py` | PASS (0 tracked links before launch) |
| `python3 tests/distribution_test.py` | 15 OK (pricing and offer states, offer end on day 31, Terms draft and approval, import, gate) |
| `python3 tests/release_flow_test.py` | 2 OK (temporary git repo: 0.8.0 → 0.8.1 pending/public, downgrade refused, stale build refused, revert rollback, withdrawals) |
| `python3 tests/verify_published_test.py` | 4 OK (local stand-in for Pages: current, stale edge then current, stale at timeout, wrong deploy and published draft) |
| `python3 tests/seo_test.py` | 3 OK, plus the note in §7 |
| `node tests/i18n.test.js` / `organize` / `screenshot-model` / `text-direction` / `analytics-loader` | 23 / 31 / 13 / 32 / PASS |
| `node tests/lang-switch.test.mjs` | 148 checks |
| `node tests/launch-qa.test.mjs` | 3,557 checks: all pages × 5 languages × 3 widths × coming-soon and launch (now also layout width); launch-offer display and expiry swap |
| `node tests/umami-delivery.test.mjs` | 7 checks: real Umami Cloud tracker, sends captured locally (see `ANALYTICS_GOALS.md`) |

- **Fixed while testing:** on phones the footer links could not wrap. The page laid out 430–588 px wide on a 390 px
  screen, depending on language and state. The overflow check missed it because the browser widens the layout viewport.
  Now the links wrap, and launch QA also checks the layout width.
- **Safari:** `tests/safari_qa.py` is ready but did **not** run. safaridriver refuses until Safari › Settings ›
  Developer › "Allow remote automation" is on. That is the owner's setting and was not changed.
- **Not verified:**
  - real GitHub, Polar and Umami online;
  - the Polar discount in checkout;
  - a real Sparkle update from the deployed feed;
  - the scheduled workflow on GitHub (it runs only from `main`).
- **One stray request:** during debugging, one unintercepted pageview with an all-zero test website ID reached
  `gateway.umami.is`. It was rejected with HTTP 400, so no account received data.

## 10. Final consolidated checklist

**Owner decisions**
- [ ] O1 Launch GO (RC-D2) and the launch date. This date is also `launchOffer.start` and the Polar discount `starts_at`.
- [ ] O2 Confirm the prices: regular $19.99, launch $14.99 for 30 days (`days: 30`, or 31 for 30 full days from launch).
      Set Polar's product price to $19.99.
- [ ] O3 Create the Polar discount: $5.00 off Lifetime Pro, the `starts_at`/`ends_at` window from §2, preset on the
      checkout link, discount codes off.
- [ ] O4 Approve or edit the Terms and refund policy (§3). Provide the legal entity and address, the governing law and
      courts, the liability wording and the "lifetime" definition. Check EU/UK withdrawal wording with Polar or a lawyer.
      Then remove the draft markers and set `legal.termsApproved: true`.
- [ ] O5 Optional: create the Umami variables (`UMAMI_WEBSITE_ID`, `UMAMI_SCRIPT_URL`) and the goals in `ANALYTICS_GOALS.md`.
- [ ] O6 Enable Safari's "Allow remote automation" once and run `python3 tests/safari_qa.py`, or test Safari by hand.
- [ ] O7 Optional SEO: shorten the 8 long descriptions, add localized OG images and a 404 page, set up Search Console.
- [ ] O8 Merge `claude/site-0.8` to `main` and push on the launch day (§4 order).

**Application-team confirmations** (`APP_TEAM_REQUESTS.md`)
- [ ] A1 The Finder extension ships in Direct.
- [ ] A2 Deactivate This Mac releases the activation at Polar.
- [ ] A3 Lens reads selected text only when invoked; never from secure fields; never stored.
- [ ] B1 The app's hardcoded `displayPrice "$14.99"`: remove it, or show $19.99.
- [ ] B2 No app change is needed for a discounted purchase.
- [ ] C1 What Pro does when the license check can't reach Polar (for the Terms clause).
- [ ] C2 When a refunded (revoked) key stops Pro on activated Macs.
- [ ] C3 The Polar activation limit is 2.

**Real-publication verification** (launch day, in order)
- [ ] GitHub release public; `curl -sL <DMG> | shasum -a 256` equals the stage's SHA-256.
- [ ] Polar checkout link opens in a private window showing $14.99 (from $19.99); close it without paying. The portal
      link opens.
- [ ] Local: `release_check.py --deploy --online` PASS, and all suites in §9 pass.
- [ ] After the push: Pages run green, `python3 tools/verify_published.py` PASS, then
      `Tools/release-direct.sh verify-published --stage <stage>` exit 0.
- [ ] `https://cliptika.app/terms.html` loads (approved), and `https://cliptika.app/updates/appcast.xml` offers 0.8.0.
- [ ] Umami Realtime shows a pageview and one `download_click` with a placement.
- [ ] Day 31, after 00:00 UTC (`start` + 30 days):
  - the site shows $19.99 and the checkout link charges $19.99 (open it; don't pay);
  - the 00:07 UTC scheduled Pages run deployed;
  - `python3 tools/verify_published.py` PASS.

## 11. Continuation checkpoint

- **Done:** everything above, on `claude/site-0.8` after 12b80d4 (see `git log`).
- **Exact next step:** wait for RC-D2 GO and the owner decisions O1–O4. Then follow §4 with the real stage.
  - Preview first: `python3 tools/preview_launch.py --stage <stage>/publish/website [--offer-start YYYY-MM-DD]`.
  - Then open http://localhost:4880/_preview/launch/.
- **Risks:**
  - es/ru notes may change after Codex's review (re-import);
  - the legal items O4;
  - the app's hardcoded price (B1);
  - delays in the scheduled workflow (covered by `site.js`).
