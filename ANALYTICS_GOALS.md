# Umami goals and funnels — Cliptika website

Configuration to enter in the Umami Cloud dashboard for the `cliptika.app` website. Not deployed. Nothing here
changes production: the site sends these events only after the owner sets the repository variables `UMAMI_WEBSITE_ID`
and `UMAMI_SCRIPT_URL` (Settings › Secrets and variables › Actions › Variables) and deploys.

Umami's labels vary slightly between versions. The values below (event names, URL paths, property names) are exact. Check
the menu wording in your dashboard.

## What the site sends

| Event | Sent when | Property `placement` |
|---|---|---|
| (pageview) | every page load on `cliptika.app` / `www.cliptika.app`, except visitors with Do Not Track; URL hashes are dropped | — |
| `download_click` | a click on the current DMG link (only when release.json mode is `direct`) | `navigation`, `hero`, `cta`, `download-page`, `release-history` |
| `buy_click` | a click on the Polar checkout link (only when checkout is live) | `pricing`, `cta` (plus `hero` if added later) |
| `download_previous_click` | a click on an earlier version's DMG in Release History | `release-history` |

- Placements are fixed by `tools/distribution.py` (`PLACEMENTS`). `tests/check_analytics.py` fails the build if a link
  carries another name.
- Pageview paths carry the language prefix: `/download.html`, `/de/download.html`, `/he/download.html`, `/es/…`, `/ru/…`.
  The homepage is recorded as `/` or `/index.html`.
- No personal data is put in event properties. The privacy policy (Website analytics) describes this setup.

Verified locally on 2026-12-08 with `node tests/umami-delivery.test.mjs`:
- the real Umami Cloud tracker on the launch preview, served as `https://cliptika.app`;
- sends were captured, so none reached Umami.

Results: pageview; `buy_click` {placement: pricing}; `download_click` {placement: download-page} from `/he/download.html`
and {placement: release-history}. Do Not Track sends nothing, and an unconfigured build loads no tracker.

`download_previous_click` uses the same markup path, but needs a second public version to appear. It is covered by
`tests/check_analytics.py` and `tests/distribution_test.py`.

## Goals (Reports › Goals)

| # | Goal name | Type | Value | Suggested target (first 30 days, owner to set) |
|---|---|---|---|---|
| G1 | Download | Event | `download_click` | — |
| G2 | Buy click | Event | `buy_click` | — |
| G3 | Previous version download | Event | `download_previous_click` | — (watch for spikes: it can signal a bad release) |
| G4 | Download page visit | Page view | `/download.html` | — |
| G5 | Pricing interest | Page view | `/` (and add `/index.html`) | — |

- Targets are a business decision. Leave them empty until there is a week of real data.
- Per-language pages: add the G4 goal again for `/de/download.html`, `/he/download.html`, `/es/download.html` and
  `/ru/download.html`. Or filter the report by URL "contains" `download.html`.

## Event properties (Events › Properties, or the Event data report)

- Break down `download_click` and `buy_click` by property `placement`. This shows which CTA works (hero vs pricing vs
  download page vs navigation).
- A `buy_click` is a click on the checkout link, not a sale. Polar's dashboard is the source of truth for orders, refunds
  and revenue. Do not compare the two counts as conversion without that caveat.

## Funnels (Reports › Funnel)

Window: 60 minutes.

| Funnel | Step 1 | Step 2 | Step 3 |
|---|---|---|---|
| F1 Homepage → download | URL `/` | URL `/download.html` | Event `download_click` |
| F2 Homepage → purchase intent | URL `/` | Event `buy_click` | — |
| F3 Download page → purchase intent | URL `/download.html` | Event `buy_click` | — |

Repeat F1 with the `/de/`, `/he/`, `/es/` and `/ru/` paths if per-language funnels matter.

## Launch offer reporting

The offer runs for 30 days from the launch date (release.json `direct.checkout.launchOffer.start`). To compare
`buy_click` during and after the offer:
- set the report date range to the offer window, then to the 30 days after it;
- no extra event is needed.

## Verifying on the real site (owner, after the analytics variables are set)

1. Deploy, wait for `tools/verify_published.py` to pass, open `https://cliptika.app/` in a normal window (Do Not Track
   off), then open Umami › Realtime. The pageview should appear within about a minute.
2. Click Download on the Download page. Realtime should show `download_click` with `placement: download-page`. This is a
   real event in the real account. Filter it out later by time, or accept one test visit.
3. Do not click Get Lifetime Pro just to test it, unless you are prepared to close the Polar checkout page without paying.
   Clicking only opens the checkout page and never charges anything.
