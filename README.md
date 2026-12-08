# Cliptika website

Static HTML deployed by the GitHub Pages Actions workflow. This repository does not contain the Mac app.

## Activate page-view tracking before launch

Analytics is disabled until both GitHub Actions variables are configured. Create a free [Umami Cloud Hobby account](https://cloud.umami.is/signup?plan=hobby), choose the data region, add a website for `cliptika.app`, and open its settings → Tracking code. Copy the website ID and the script URL from that code. In GitHub, open Settings → Secrets and variables → Actions → Variables and set `UMAMI_WEBSITE_ID` and `UMAMI_SCRIPT_URL`. These values appear in the public website and are not secrets; never put API keys or credentials here. Page views can be enabled before the download is live: after the PR is approved, confirm the GitHub Pages source is Actions, set both variables, and deploy the approved site only with owner approval. Once deployed, visit cliptika.app and check Umami → Websites → Cliptika → Overview or Realtime for the page view. An empty variable leaves tracking off. The tracker loads only on cliptika.app and www.cliptika.app. Local files, previews and other domains do not send production traffic.

The Hobby plan's limits and retention can change; see [pricing](https://umami.is/pricing). Each page view, event and event property consumes usage. Verify the account's retention and region and review the privacy disclosure before enabling. Do not put personal information into campaign URLs. Umami may collect URLs, referrers and UTM values; it processes IP addresses to create anonymous rotating identifiers. Do Not Track is honored where supported. Analytics may be blocked by browsers and is an estimate.

## Direct launch (Cliptika 0.8): download and Lifetime Pro

Cliptika 0.8 Direct is distributed from cliptika.app: a signed, notarized DMG on a public binary-only GitHub Releases
repository, and Lifetime Pro through a Polar-hosted checkout. The App Store Edition is paused (`release.json` →
`appStore.paused`), so the gate forbids App Store links and mentions in every mode. There is no backend and no payment
code here: the site only links to the two URLs the owner configures.

**Every launch value lives in `release.json`** and is rendered by `tools/i18n_build.py` (through `tools/distribution.py`)
into all five languages: `version`, `direct.minimumMacOS`, `direct.architectures`, `direct.download.{available,url,releaseNotesUrl}`,
`direct.checkout.{available,url,price,currency,priceConfirmed,launchOffer}`, `legal.termsApproved` and the launch evidence in `direct.verified`. Pages carry
`<!-- dist:NAME -->` blocks (header CTA, hero, bottom CTA, pricing cards, Download page, Support status, JSON-LD) and value
spans (`<span data-version|data-macos|data-price|data-arch>`); never hardcode these values. Every state's text is in the
catalogs already, and the build fails if a translation for any state is missing.

**Release History** (`releases.html`) and the download values come from the app's release stage: `python3
tools/release_import.py --stage <stage>/publish/website [--public] [--date YYYY-MM-DD]` checks the stage, copies the signed
Sparkle feed and localized notes into `updates/` byte-for-byte, records the version in `releases.json` (`pending`, `public`
or `withdrawn`) and points `release.json` at the DMG and SHA-256. Only public versions are listed, newest first, each with
its localized date, macOS minimum, architectures, the app's release notes in the page language, SHA-256 and download
(`download_click` for the newest, `download_previous_click` for earlier ones). The Pages workflow deploys `updates/` only in
direct mode. Full flow, publication and rollback checklist: [LAUNCH_READINESS.md](LAUNCH_READINESS.md).

States: the download is **live** only when `mode` is `"direct"` and `direct.download.available` is true with a URL; until
then every CTA is the inert "Coming soon". Checkout is live only after the download, when `direct.checkout.available` is
true with a URL; the price is shown only once `priceConfirmed` is true. `support.html`, `privacy.html` and `download.html`
now carry verified copy from the app's DIRECT_WEBSITE_HANDOFF.md; one `data-pending` note remains (the refund line on
Support, an owner decision), and the direct gate fails until it is approved (attribute removed) or deleted.

**Switching to launch (owner only, after the DMG is published):**

1. `python3 tools/release_import.py --stage <stage>/publish/website --public --date <publication date>` (after the GitHub
   release is public and its SHA-256 verified).
2. In `release.json`: `mode: "direct"`, `direct.download.available: true`, `direct.checkout.priceConfirmed: true` and
   `available: true` (the checkout and portal URLs are already set), every `direct.verified.*` true after its check; resolve
   the refund `data-pending` note.
3. `python3 tools/i18n_build.py && python3 tools/release_check.py --online && python3 tests/distribution_test.py`.
   `--online` requests both URLs; `--deploy` (the Pages workflow) runs the same checks.

Tracked links use Umami attributes only (no extra JavaScript, so one click = one event; this records clicks, not
downloads, installs or purchases): `download_click` and `buy_click`, each with `data-umami-event-placement` =
`navigation`, `hero`, `cta`, `pricing`, `download-page`, `support` or `release-history`; earlier versions on Release History
use `download_previous_click`. `python3 tests/check_analytics.py` checks that every
tracked link points to exactly the URL in `release.json`.

Localization review: `python3 tools/l10n_export.py` exports every customer-facing string in all five languages to
`WEBSITE_LOCALIZATION_REVIEW.xlsx` / `.csv` (from the generated site; verifies each translation is rendered). Not deployed.
The independent review's corrections and verification flags are resolved in `L10N_REVIEW_RESOLUTION.md`.
Legal approval package: `OWNER_LEGAL_REVIEW.md`.

Preview the launched site locally without real URLs: `python3 tools/preview_launch.py` builds `_preview/launch/`
(gitignored, placeholder `.invalid` URLs) → http://localhost:4880/_preview/launch/ with `python3 tools/serve-local.py 4880`.

## Pricing, launch offer, Terms and publication check

- **Price**: `direct.checkout.price` is the regular Lifetime Pro price ($19.99). `direct.checkout.launchOffer`
  (`price` $14.99, `days` 30, `start`) is the introductory offer. `start` is the public launch instant in UTC
  (e.g. `2027-01-04T15:30:00Z`), set at launch; the offer lasts exactly 30 × 24 h from it.
- **Offer display**: the site shows the offer from `start` to `start + days`. `site.js` switches to the regular price at
  the end instant, and the Pages workflow's daily schedule rebuilds on the boundary days.
- **Polar**: the discount on the checkout link must use the same window. See OWNER_SETUP.md §0–§1.
- **Build date**: `CLIPTIKA_BUILD_DATE=<YYYY-MM-DD or instant> python3 tools/i18n_build.py` builds as of another time.
  The preview accepts `--offer-start <instant>`. `tools/assemble_site.py` assembles the deploy exactly as the workflow does.
- **Terms** (`terms.html`, with the 30-day refund policy) is a draft until the owner sets `legal.termsApproved` (§3).
  Until then it is noindex, unlinked, out of the sitemap and dropped from the deploy, and checkout cannot go live.
- **After a deploy**: run `python3 tools/verify_published.py`. It compares every published file byte for byte with the
  commit and waits out GitHub Pages' 10-minute cache. Exit 0 means current, 2 means still within the cache window,
  1 means the deploy differs.
- Owner setup (Polar, Umami goals and funnels, Safari testing, GitHub Pages): `OWNER_SETUP.md`. App-team items and
  their evidence: `APP_TEAM_REQUESTS.md`. Launch rehearsal: `python3 tests/launch_sequence_test.py`.

## Dashboard and definitions

Sign in to Umami Cloud, open Websites and select Cliptika. Overview shows page views, visitors, referrers, countries and devices; Growth → UTM shows campaigns. Events → `download_click` and `buy_click` show click totals, and the Properties tab breaks down `placement`. There is no separate Pricing page: it is the `#free-pro` section on Home, so normal page views do not measure visits to that section. Hashes are excluded; do not interpret Home views as Pricing views.

For the requested conversion measure, define a website visitor session as an Umami anonymous session with at least one page view during the selected date range, and a click session as one of those sessions with at least one `download_click` (or, for purchase intent, `buy_click`) in that same range. Conversion is 100 × click sessions / page-view sessions. Multiple clicks in one session count once; total event count divided by visits is not this conversion. Umami's Goals report describes a conversion of users/sessions, not visits; its denominator must be checked against the page-view-session definition before relying on it. Use an export or a verified report that deduplicates session IDs and filters both sets to page views and the same time range; Hobby API access is not included. Umami identifiers can merge people sharing IP/browser, split people across rotating salts or devices, and may be affected by blockers, so these numbers are estimates. See [metric definitions](https://docs.umami.is/docs/metric-definitions), [Goals](https://docs.umami.is/docs/goals), and [data export](https://docs.umami.is/docs/cloud/export-data).

## Validation

Run `python3 tests/check_analytics.py`, `node tests/analytics-loader.test.js`, `python3 tests/distribution_test.py`, `python3 tests/release_flow_test.py`, `python3 tests/verify_published_test.py`, `python3 tests/seo_test.py`, `node tests/umami-delivery.test.mjs` (real tracker, sends captured locally) and `node tests/launch-qa.test.mjs`; `python3 tests/safari_qa.py` once Safari allows remote automation. Validate page views independently before launch. Once official CTAs exist, use a test Umami website and an authorized preview hostname (temporarily adjusted in a local test copy, never production config) to confirm one event with the expected placement for every CTA. Verify the official direct destinations, mobile layout, privacy wording and absence of duplicate tracking before owner-approved deployment.

## Local preview

Run `python3 tools/serve-local.py` and open http://localhost:4872/. It sends `Cache-Control: no-cache`, adds
`Clear-Site-Data: "cache"` to pages and listens on both 127.0.0.1 and ::1. Plain `python3 -m http.server` sends no cache
rule, so a browser keeps reusing a stored homepage (and its old demo script) on Enter, links, Back and Forward without
asking the server; with this server, the first page request that reaches it (one reload) clears those stored copies.

## Localization (English default, Deutsch, עברית)

English pages in the site root are the source. `python3 tools/i18n_build.py` generates `de/*.html` and `he/*.html` (lang/dir,
translated text and attributes, `../` asset paths, canonical, hreflang + x-default, Open Graph locale), the language switch in
every header, `i18n/<lang>.js` (strings the demo scripts use through `window.CLIPTIKA_L`) and `sitemap.xml`. Translations live in
`i18n/de.json` and `i18n/he.json`, keyed by the English text; after editing an English page run
`python3 tools/i18n_build.py --missing de` (and `he`) for new keys, translate, then build. Never edit `de/` or `he/` by hand.
`python3 tools/i18n_build.py --check` (run by `node tests/i18n.test.js`) fails on a missing translation, changed markup or a stale
generated file. A language choice is remembered in localStorage (`cliptika.lang`) and applied only on the unprefixed English
URLs (not on Back/Forward). Switching keeps the reader's place: the top stays the top, mid-page the section in view is carried
over (never a stale `#hash`); `node tests/lang-switch.test.mjs` checks this with real clicks in headless Chrome. `i18n.css` holds the switch, RTL and German long-word rules. To add a language: add it to `i18n/languages.json`, create
its catalog, build, and add its folder to the Pages workflow. App Store metadata drafts: `marketing/app-store-0.7.0/` (not deployed).

## Release update (each public release)

The version the website shows comes from one place, `release.json` (`version`, and `label` as shown, e.g. 0.8). Every
"New in …" link, eyebrow, the What's New title and the download version in all languages are filled from it by
`tools/i18n_build.py`; translations contain no version number. For a new public release:

1. Import the release stage (`tools/release_import.py --stage … --public --date …`: version, label, DMG, SHA-256, notes,
   Release History, feed) and update the English What's New page (`whats-new.html`),
   then run `python3 tools/i18n_build.py --missing <lang>` for de, he, es and ru, add the new strings to `i18n/*.json`,
   and build.
2. `python3 tools/release_check.py` checks that every page shows only that version and matches the configured state.
3. The Pages workflow runs `tools/release_check.py --deploy` before assembling the site:
   - `"coming-soon"` (now): deployable before the app is public. The gate (offline) fails on any download, checkout or App
     Store link, any availability claim ("Available now", "Download now", "Jetzt verfügbar", "זמין עכשיו", …) in every
     page and script of every language, and on any header CTA that is not the inert "Coming soon" one.
   - `"direct"`: requires the DMG URL, every `direct.verified` flag, no `data-pending` note, a download link in every
     page's header, no "Coming soon" CTA, and (online) that the DMG and checkout URLs answer.
