# Owner setup — Polar, Umami, Safari and GitHub Pages

> **2026-12-24: 0.9 is the first public release; 0.8 will not ship.** Current status, switches and owner decisions: `LAUNCH_0_9.md`.

Everything the owner sets up outside this repository for the 0.8 Direct launch, in one place. Not deployed (`.md` files
never are). Nothing here was changed by Claude: no dashboard, setting, price or discount was touched, and nothing was
bought. Dashboard menu names drift between versions; values in `code` are exact.

Order on launch day is in `LAUNCH_READINESS.md` §4. This file is the "how".

## 0. The launch instant

Pick the moment sales open, in UTC, e.g. `2027-01-04T15:30:00Z`. The same instant goes into three places:

| Where | Value |
|---|---|
| `release.json` › `direct.checkout.launchOffer.start` | `2027-01-04T15:30:00Z` |
| Polar discount `starts_at` | `2027-01-04T15:30:00Z` |
| Polar discount `ends_at` | start + exactly 30 × 24 h = `2027-02-03T15:30:00Z` |

- `python3 -c "import sys; sys.path.insert(0,'tools'); import distribution as d; print([d.iso_z(t) for t in d.offer_window(d.load())])"`
  prints the window from `release.json` once `start` is set.
- The site shows "save 25% until February 3, 2027, 15:30 UTC" (localized), and `site.js` switches every open page to
  $19.99 at that instant. The daily Pages run (00:07 UTC) then bakes the regular price into the HTML.
- Merge and push the launch commit at (or just after) the start instant, not the evening before: before `start` the site
  announces the offer "for the first 30 days after release" at the regular price.

## 1. Polar

Prices: launch **$14.99** for 30 days, then the regular price **P**, which the owner sets between $30 and $35 (OD-10).
Customers who bought keep Lifetime Pro after the price rises. Discount = P − $14.99, for example $34.99 → **$20.00**.

> **P is not chosen yet.** Polar and `release.json` still hold the older $19.99 with a $5.00 discount. Do not launch with
> them. Where §0 above says $19.99, read P. Setting P means changing three values together: the Polar product price, the
> Polar discount and `release.json` › `direct.checkout.price` (then `regularPriceConfirmed`).

1. **Product** "Cliptika Lifetime Pro": one-time price **P**. Changing a
   fixed price affects only new orders.
2. **License key benefit** on that product:
   - activation limit **2** (`limit_activations = 2`; the app shows "already active on 2 Macs" when Polar refuses a third);
   - no expiry.
   This is app-team item C3: the app side is confirmed, this setting is not.
3. **Discount** "Launch offer":
   - type fixed amount, **P − $14.99** (a percentage would reach $14.99 only by rounding);
   - applies to Lifetime Pro only;
   - `starts_at` / `ends_at` from §0;
   - no redemption limit.
   Once redeemed, its terms are locked. To change the window later, create a new discount and preset that one instead.
4. **Checkout link** (the URL that goes into `release.json` › `direct.checkout.url`):
   - product Lifetime Pro, discount preset to "Launch offer";
   - "Allow discount codes" **off**, so the preset can't be removed or replaced.
5. **Customer portal** link → `release.json` › `direct.checkout.portalUrl` (customers deactivate Macs and find their key there).
6. **Refunds** (when Terms are approved): Sales › Orders › the order › Refund, with "Revoke benefits" on (preselected for
   one-time purchases). Pro turns off on each Mac at its next online license check (about once a day; app item C2).
   Polar keeps its payment fee on refunds.
7. **Check without buying** (private window):
   - before `starts_at`: the checkout link shows **P**;
   - after `starts_at`: **$14.99**, with P struck through or a discount line;
   - close the page without paying. The portal link opens.
   - after `ends_at`: open it again; it shows **P**.

Not to do: don't activate the discount or change the product price before the launch day; don't make test purchases.

## 2. Umami (optional; the site works without it)

The site loads Umami only when both repository variables are set; otherwise no tracker is loaded at all.

1. Umami Cloud › Add website: name Cliptika, domain `cliptika.app`. Copy the **website ID** (a UUID) and the tracker
   script URL (`https://cloud.umami.is/script.js`).
2. GitHub › repository › Settings › Secrets and variables › Actions › **Variables** (not secrets):
   - `UMAMI_WEBSITE_ID` = the UUID;
   - `UMAMI_SCRIPT_URL` = the script URL (must start with `https://`).
   The deploy refuses malformed values. Nothing is stored in the code.
3. After the next deploy: open `https://cliptika.app/` (Do Not Track off) and watch Realtime; a pageview appears within
   about a minute. Clicking Download on the Download page records one real `download_click`.

**What the site sends** (verified locally with `node tests/umami-delivery.test.mjs`; sends captured, none reached Umami):

| Event | When | Property `placement` |
|---|---|---|
| pageview | every page; skipped with Do Not Track; URL hashes dropped | — |
| `download_click` | a click on the current DMG link (direct mode only) | `navigation`, `hero`, `cta`, `download-page`, `release-history` |
| `buy_click` | a click on the Polar checkout link (only when checkout is live) — a click, not a sale | `pricing`, `cta` |
| `download_previous_click` | an earlier version's DMG in Release History | `release-history` |

Paths carry the language prefix (`/download.html`, `/de/download.html`, …). No personal data in properties; the privacy
policy's Website analytics section describes this setup.

**Goals** (Reports › Goals): G1 event `download_click`; G2 event `buy_click`; G3 event `download_previous_click` (a spike
can signal a bad release); G4 page view `/download.html` (repeat per language or filter "contains download.html");
G5 page view `/`. Leave targets empty until there is a week of data.

**Funnels** (Reports › Funnel, window 60 min): F1 `/` → `/download.html` → `download_click`; F2 `/` → `buy_click`;
F3 `/download.html` → `buy_click`.

**Reading it.** Break `download_click` and `buy_click` down by `placement`. Polar is the source of truth for orders,
refunds and revenue. Pricing is the `#free-pro` section of Home, not a page, so Home views are not pricing views. To
compare the offer with the regular price, set the date range to the 30-day offer window, then to the 30 days after.
Conversion = sessions with a click ÷ sessions with a page view in the same range; Umami's numbers are estimates
(blockers, shared IPs, rotating salts). See Umami's
[metric definitions](https://docs.umami.is/docs/metric-definitions) and [Goals](https://docs.umami.is/docs/goals).

## 3. Safari testing

Headless Chrome covers every page × language × width (`node tests/launch-qa.test.mjs`); Safari needs the owner's switch.

1. Safari › Settings › Advanced › "Show features for web developers" on.
2. Safari › Settings › Developer › **"Allow remote automation"** on. (Or once, in Terminal: `safaridriver --enable`,
   which asks for your password.)
3. Run:

```bash
python3 tests/safari_qa.py
```

It opens one separate automated Safari window (it cannot see your other windows or browsing data), checks the
coming-soon site and the launch preview at 1280 and 600 px in five languages (lang/dir, overflow, no download or
checkout before launch, offer display and the swap at the end instant, the language menu), and closes it. Exit 0 =
pass; exit 2 = remote automation still off. Turn the switch off again afterwards if you like.

By hand, if you prefer: `python3 tools/preview_launch.py`, then Safari and an iPhone at
http://localhost:4880/_preview/launch/ (same Wi-Fi: use the Mac's address) — Home, Download, Support in English and
Hebrew; the price card; the language menu; a missing address such as `/he/x` shows the Hebrew 404.

## 4. GitHub Pages

1. Repository › Settings › Pages › Source: **GitHub Actions** (the workflow `.github/workflows/pages.yml` does the rest).
2. Custom domain `cliptika.app` with "Enforce HTTPS" (already in use for the Coming soon site; don't change it).
3. The workflow deploys on every push to `main`, and its daily schedule (00:07 UTC) deploys only within 48 h after the
   offer starts or ends. Scheduled runs use the default branch (`main`). GitHub may delay them; `site.js` covers the gap.
   GitHub pauses schedules in repositories without activity for 60 days. The last push was 2026-12-10, so if
   launch falls after early February 2027, check on launch day that the workflow is still enabled (Actions › the workflow).
4. After every deploy: `python3 tools/verify_published.py` (waits out the 10-minute cache; exit 0 = current).

## 5. Search engines (optional)

Google Search Console and Bing Webmaster Tools: add `https://cliptika.app/` (DNS or HTML-file verification; add the file
to the deploy list in `tools/assemble_site.py` if you choose a file), then submit `https://cliptika.app/sitemap.xml`.
The sitemap lists all five languages with hreflang alternates; the draft Terms join it once approved.
