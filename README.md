# Cliptika website

Static HTML deployed by the GitHub Pages Actions workflow. This repository does not contain the Mac app.

## Activate page-view tracking before the App Store launch

Analytics is disabled until both GitHub Actions variables are configured. Create a free [Umami Cloud Hobby account](https://cloud.umami.is/signup?plan=hobby), choose the data region, add a website for `cliptika.app`, and open its settings → Tracking code. Copy the website ID and the script URL from that code. In GitHub, open Settings → Secrets and variables → Actions → Variables and set `UMAMI_WEBSITE_ID` and `UMAMI_SCRIPT_URL`. These values appear in the public website and are not secrets; never put API keys or credentials here. Page views can be enabled before the App Store listing exists: after the PR is approved, confirm the GitHub Pages source is Actions, set both variables, and deploy the approved site only with owner approval. Once deployed, visit cliptika.app and check Umami → Websites → Cliptika → Overview or Realtime for the page view. An empty variable leaves tracking off. The tracker loads only on cliptika.app and www.cliptika.app. Local files, previews and other domains do not send production traffic.

The Hobby plan's limits and retention can change; see [pricing](https://umami.is/pricing). Each page view, event and event property consumes usage. Verify the account's retention and region and review the privacy disclosure before enabling. Do not put personal information into campaign URLs. Umami may collect URLs, referrers and UTM values; it processes IP addresses to create anonymous rotating identifiers. Do Not Track is honored where supported. Analytics may be blocked by browsers and is an estimate.

## App Store launch checklist

**CTA tracking: NOT TESTED.** There are currently zero App Store links; the site says “Coming soon.” Integration remains pending until the official listing URL exists. Once the official listing exists, replace the appropriate launch CTAs with ordinary direct links to that exact listing. On each link use the following attributes, with placement one of `hero`, `navigation`, `pricing`, or `footer`:

```html
<a href="OFFICIAL_APP_STORE_URL" data-umami-event="app_store_click" data-umami-event-placement="hero">Download on the Mac App Store</a>
```

Do not add an additional JavaScript click handler for the same event. This records clicks, not downloads or installs. Navigation remains a direct link and is not delayed; events can be missed if the tracker is blocked, has not loaded, or navigation interrupts delivery. Run `python3 tests/check_analytics.py` after adding links; verify the destination against the official listing and manually test mouse, keyboard and mobile navigation and a single event per click.

## Dashboard and definitions

Sign in to Umami Cloud, open Websites and select Cliptika. Overview shows page views, visitors, referrers, countries and devices; Growth → UTM shows campaigns. Events → `app_store_click` shows click totals, and the Properties tab breaks down `placement`. There is no separate Pricing page: it is the `#free-pro` section on Home, so normal page views do not measure visits to that section. Hashes are excluded; do not interpret Home views as Pricing views.

For the requested conversion measure, define a website visitor session as an Umami anonymous session with at least one page view during the selected date range, and a click session as one of those sessions with at least one `app_store_click` in that same range. Conversion is 100 × click sessions / page-view sessions. Multiple clicks in one session count once; total event count divided by visits is not this conversion. Umami's Goals report describes a conversion of users/sessions, not visits; its denominator must be checked against the page-view-session definition before relying on it. Use an export or a verified report that deduplicates session IDs and filters both sets to page views and the same time range; Hobby API access is not included. Umami identifiers can merge people sharing IP/browser, split people across rotating salts or devices, and may be affected by blockers, so these numbers are estimates. See [metric definitions](https://docs.umami.is/docs/metric-definitions), [Goals](https://docs.umami.is/docs/goals), and [data export](https://docs.umami.is/docs/cloud/export-data).

## Validation

Run `python3 tests/check_analytics.py` and `node tests/analytics-loader.test.js`. Validate page views independently before the App Store launch. Once official CTAs exist, use a test Umami website and an authorized preview hostname (temporarily adjusted in a local test copy, never production config) to confirm one event with the expected placement for every CTA. Verify the official direct destinations, mobile layout, privacy wording and absence of duplicate tracking before owner-approved deployment.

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
URLs; `i18n.css` holds the switch, RTL and German long-word rules. To add a language: add it to `i18n/languages.json`, create
its catalog, build, and add its folder to the Pages workflow. App Store metadata drafts: `marketing/app-store-0.7.0/` (not deployed).

## Release update (each public App Store release)

The version the website shows comes from one place, `release.json` (`version`, and `label` as shown, e.g. 0.7). Every
"New in …" link, eyebrow and the What's New title in all languages are filled from it by `tools/i18n_build.py`;
translations contain no version number. For a new public release:

1. Update `release.json` and the English What's New page (`whats-new.html`), then run
   `python3 tools/i18n_build.py --missing de` / `he`, add the new German and Hebrew strings to `i18n/*.json`, and build.
2. `python3 tools/release_check.py` checks that every page shows only that version.
3. The Pages workflow runs `tools/release_check.py --deploy` before assembling the site. What it requires depends on
   `release.json` `"mode"`:
   - `"coming-soon"` (now): the site may be deployed before the app is public. The gate (offline) fails on any App Store
     link, any availability claim ("Available now", "Download on the Mac App Store", "Jetzt verfügbar", "זמין עכשיו", …) in
     every page and script of every language, and on any header CTA that is not the inert "Coming soon" one.
   - `"live"`: set it only after the version is publicly available, together with the App Store links. The gate then asks
     Apple's public lookup API for the live version (`--app-store`) and fails if it differs from `release.json`, or if any
     "Coming soon" CTA is left.
