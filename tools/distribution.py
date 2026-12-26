#!/usr/bin/env python3
"""Cliptika Direct distribution: the one place that turns release.json into download and checkout markup.

release.json holds every launch value (version, minimum macOS, architectures, DMG URL, release notes URL, Polar
checkout URL, price, availability). Pages never hardcode them: they carry marked blocks that tools/i18n_build.py fills
from here, in every language, before translating.

  Block markers (English source pages; replaced on every build, like the i18n blocks):
    <!-- dist:NAME -->…<!-- /dist:NAME -->                 e.g. dist:header
    <!-- dist:NAME PLACEMENT -->…<!-- /dist:NAME -->       PLACEMENT becomes data-umami-event-placement
  Value spans (filled after translation, so catalog keys stay value-independent):
    <span data-release></span>  release label (0.8)       <span data-version></span>  full version (0.8.0)
    <span data-macos></span>    minimum macOS (15.2)       <span data-price></span>    regular price ($19.99)
    <span data-offer-price></span>  launch offer price ($14.99)   <span data-offer-days></span>   offer length (30)
    <span data-offer-saving></span> saving vs the regular price, rounded down ("25%", localized)
    <span data-offer-until></span>  the offer's last day (UTC), localized like the Release History dates
    <span data-arch></span>     "Apple silicon and Intel" or "Apple silicon", translated
    <span data-sha></span>      SHA-256 of the current DMG (direct.download.sha256)

Release History (releases.json, one entry per version the app pipeline staged; see tools/release_import.py)
  status "pending"    imported from the app's release stage, not public yet: never shown
         "public"     shown on releases.html, newest first; the newest public entry must be release.json's version
         "withdrawn"  suppressed everywhere (unsafe, broken or incompatible); its notes and DMG stay where they are
  Per row, filled per language after translation: <time datetime="…" data-date> (localized date) and
  <div data-notes="Cliptika-X.Y.Z"> (the app's signed release notes, updates/Cliptika-X.Y.Z[.lang].html, sanitized).

States
  download  "soon" until mode is "direct" AND direct.download.available AND a URL is set; then "live".
  checkout  "live" when download is live AND direct.checkout.available AND a URL is set; otherwise "price" when
            direct.checkout.priceConfirmed (the price is shown, no buy button), otherwise "none".
  offer     direct.checkout.launchOffer, judged on the build date (UTC; env CLIPTIKA_BUILD_DATE=YYYY-MM-DD overrides):
            "none" no offer price configured · "pending" no start date yet (or it is in the future): the offer is
            announced as "for the first N days after release" · "active" start <= today < start + days · "ended".
            The start is the actual public launch instant (UTC), set at launch together with checkout.available; the
            offer lasts exactly `days` × 24 h, and the Polar discount uses the same starts_at/ends_at. An active offer carries data-offer-ends; site.js
            switches to the regular price at that instant even if no rebuild has happened yet, and the Pages
            workflow's daily rebuild bakes the regular price in (see LAUNCH_READINESS.md › Launch offer).
Launch price without a regular price (owner direction, 2026-12-17)
  direct.checkout.regularPriceConfirmed (absent = false). While false and a launch offer is configured, the price shows as
  "$14.99 · Launch price · one-time purchase" with no struck-through regular price, no saving and no "regular price
  applies after" line, and JSON-LD carries the launch price. The gate refuses checkout.available and an ended offer until
  the owner confirms the regular price (#2a): the price after the offer, and Polar's product price, depend on it.

Release features (owner direction, 2026-12-17)
  release.json › features { "compare": true, "playground": true, "finderCsv": true } (absent = false). Each renders its
  content only when true: Compare (FG-2), Playground (FG-3), Quick Visuals from a CSV file in Finder. Blocks for a disabled
  feature render the 0.8 content, so a 0.8 build contains no 0.9 text at all. The gate refuses any feature before 0.9.0.
  <!-- dist:features-meta --> writes <meta name="cliptika-features" content="…"> for showcase.js (Compare demo).

Nothing here fetches, charges or publishes anything; it only writes links the owner configured.
"""
import datetime
import html
import json
import math
import os
import re
from pathlib import Path
from urllib.parse import urlparse

import playground_block

ROOT = Path(__file__).resolve().parents[1]
MODES = ('coming-soon', 'direct')
EVENTS = {'download': 'download_click', 'checkout': 'buy_click', 'previous': 'download_previous_click'}
PLACEMENTS = {'navigation', 'hero', 'cta', 'pricing', 'download-page', 'support', 'release-history'}
ARCH_TEXT = {('arm64', 'x86_64'): 'Apple silicon and Intel', ('arm64',): 'Apple silicon'}
VALUE_SPAN = re.compile(r'(<span data-(release|version|macos|price|arch|sha|offer-price|offer-days|offer-saving|offer-until)>)[^<]*(</span>)')
BLOCK = re.compile(r'<!-- dist:([a-z0-9-]+)(?: ([a-z-]+))? -->.*?<!-- /dist:\1 -->', re.S)


STATUSES = ('pending', 'public', 'withdrawn')
MONTHS = ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November',
          'December')
DATE_KEYS = tuple(f'{m} {{day}}, {{year}}' for m in MONTHS)   # catalog keys: each language's full date pattern per month
PERCENT_KEY = '{n}%'   # catalog key: each language's percent format ("25 %" in German)
NOTE_TAGS = {'ul', 'ol', 'li', 'p', 'b', 'strong', 'i', 'em', 'code', 'br'}


def load(path=None):
    return json.loads(Path(path or ROOT / 'release.json').read_text())


def load_history(root=None):
    p = Path(root or ROOT) / 'releases.json'
    return json.loads(p.read_text()) if p.exists() else {'releases': []}


def vkey(v):
    return tuple(int(x) for x in str(v).split('.'))


def public_releases(hist):
    return sorted((r for r in hist.get('releases', []) if r.get('status') == 'public'), key=lambda r: vkey(r['version']),
                  reverse=True)


def notes_stem(entry):
    return urlparse(entry.get('url', '')).path.rsplit('/', 1)[-1][:-4]


def anchor(version):
    return 'v' + str(version).replace('.', '-')


def _direct(rel):
    return rel.get('direct') or {}


def terms_approved(rel):
    return bool((rel.get('legal') or {}).get('termsApproved'))


UTC = datetime.timezone.utc


def parse_instant(v):
    """'YYYY-MM-DD' (00:00 UTC) or 'YYYY-MM-DDTHH:MM[:SS]Z' -> aware UTC datetime; ValueError otherwise."""
    v = str(v).strip()
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', v):
        return datetime.datetime.combine(datetime.date.fromisoformat(v), datetime.time(), UTC)
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?Z', v):
        raise ValueError(v)
    return datetime.datetime.fromisoformat(v[:-1]).replace(tzinfo=UTC)


def build_date():
    """The instant the build represents: now (UTC), or env CLIPTIKA_BUILD_DATE (a date = 00:00 UTC, or a UTC instant)."""
    v = os.environ.get('CLIPTIKA_BUILD_DATE', '').strip()
    return parse_instant(v) if v else datetime.datetime.now(UTC).replace(microsecond=0)


def iso_z(t):
    return t.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')


def _offer(rel):
    return (_direct(rel).get('checkout') or {}).get('launchOffer') or {}


def offer_window(rel):
    """(start, end) instants of the launch offer in UTC, end = start + exactly `days` × 24 h; None while no start is set.
    start is the actual public launch instant ('2027-01-04T15:00:00Z'); a bare date means 00:00 UTC that day."""
    lo = _offer(rel)
    try:
        start = parse_instant(lo.get('start', ''))
    except ValueError:
        return None
    return start, start + datetime.timedelta(days=int(lo.get('days') or 0))


def offer_boundary_recent(rel, now=None, hours=48):
    """True when the offer started or ended within the last `hours`: the Pages schedule redeploys only then."""
    w, now = offer_window(rel), now or build_date()
    return bool(w) and rel.get('mode') == 'direct' and any(datetime.timedelta(0) <= now - b <= datetime.timedelta(hours=hours) for b in w)


def offer_state(rel, today=None):
    if not str(_offer(rel).get('price', '')).strip():
        return 'none'
    w, today = offer_window(rel), today or build_date()
    if isinstance(today, datetime.date) and not isinstance(today, datetime.datetime):
        today = datetime.datetime.combine(today, datetime.time(), UTC)
    if not w or today < w[0]:
        return 'pending'
    return 'active' if today < w[1] else 'ended'


def state(rel, today=None):
    d = _direct(rel)
    dl, co = d.get('download') or {}, d.get('checkout') or {}
    download = 'live' if rel.get('mode') == 'direct' and dl.get('available') and dl.get('url') else 'soon'
    if download == 'live' and co.get('available') and co.get('url'):
        checkout = 'live'
    elif co.get('priceConfirmed'):
        checkout = 'price'
    else:
        checkout = 'none'
    return {'download': download, 'checkout': checkout, 'offer': offer_state(rel, today)}


def price_text(rel, amount=None):
    co = _direct(rel).get('checkout') or {}
    amount, cur = str(co.get('price', '') if amount is None else amount).strip(), str(co.get('currency', 'USD')).strip().upper()
    if not amount:
        return ''
    return f'${amount}' if cur == 'USD' else f'{amount} {cur}'


def offer_saving(rel):
    """Whole percent saved by the launch offer, rounded down so it is never overstated (19.99 -> 14.99: 25)."""
    try:
        reg, off = float(_direct(rel)['checkout']['price']), float(_offer(rel)['price'])
    except (KeyError, TypeError, ValueError):
        return 0
    return math.floor((reg - off) / reg * 100 + 1e-9) if reg > 0 else 0


def arch_key(rel):
    return ARCH_TEXT.get(tuple(sorted(_direct(rel).get('architectures') or ['arm64', 'x86_64'])), 'Apple silicon and Intel')


FEATURES = ('compare', 'playground', 'finderCsv')


def features(rel):
    """The release features switched on in release.json (see the module notes); absent means off."""
    f = rel.get('features') or {}
    return {k for k in FEATURES if f.get(k) is True}


def regular_confirmed(rel):
    return (_direct(rel).get('checkout') or {}).get('regularPriceConfirmed') is True


def clean_launch_price(rel, st):
    """Show only the launch price: an offer is configured and the regular price is not confirmed yet."""
    return st.get('offer', 'none') in ('pending', 'active') and not regular_confirmed(rel)


def validate(rel):
    """Problems with the configuration itself (both modes). Page-level checks live in tools/release_check.py."""
    p = []
    mode = rel.get('mode')
    if mode not in MODES:
        p.append(f'release.json: mode must be one of {MODES}, not {mode!r}')
    if not re.fullmatch(r'\d+\.\d+(?:\.\d+)?', str(rel.get('version', ''))):
        p.append(f"release.json: version {rel.get('version')!r} is not a version number")
    elif not (rel['version'] == rel.get('label') or rel['version'].startswith(str(rel.get('label')) + '.')):
        p.append(f"release.json: version {rel['version']} does not start with label {rel.get('label')}")
    d = _direct(rel)
    if not re.fullmatch(r'\d+(?:\.\d+){0,2}', str(d.get('minimumMacOS', ''))):
        p.append(f"release.json: direct.minimumMacOS {d.get('minimumMacOS')!r} is not a macOS version")
    archs = tuple(sorted(d.get('architectures') or []))
    if archs not in ARCH_TEXT:
        p.append(f'release.json: direct.architectures must be ["arm64", "x86_64"] or ["arm64"], not {list(archs)}')
    dl, co = d.get('download') or {}, d.get('checkout') or {}
    for label, url, need in (('direct.download.url', dl.get('url'), dl.get('available')),
                             ('direct.download.releaseNotesUrl', dl.get('releaseNotesUrl'), False),
                             ('direct.checkout.url', co.get('url'), co.get('available')),
                             ('direct.checkout.portalUrl', co.get('portalUrl'), co.get('available'))):
        if need and not url:
            p.append(f'release.json: {label} is required when it is marked available')
        if url:
            u = urlparse(url)
            if u.scheme != 'https' or not u.hostname:
                p.append(f'release.json: {label} must be an https URL, not {url!r}')
            elif re.search(r'(?:apps|itunes)\.apple\.com', u.hostname):
                p.append(f'release.json: {label} points to the App Store, which is paused')
    if dl.get('url') and not urlparse(dl['url']).path.lower().endswith('.dmg'):
        p.append('release.json: direct.download.url must point to the .dmg file itself')
    if co.get('url') and not (urlparse(co['url']).hostname or '').endswith('polar.sh'):
        p.append('release.json: direct.checkout.url must be a Polar-hosted checkout link (polar.sh)')
    for k in ('url', 'portalUrl'):
        if co.get(k) and re.search(r'(?i)(?:polar_(?:oat|pat|at)_|secret|token=|api[_-]?key)', co[k]):
            p.append(f'release.json: direct.checkout.{k} looks like it contains a credential; use the public link only')
    if co.get('portalUrl') and not (urlparse(co['portalUrl']).hostname or '').endswith('polar.sh'):
        p.append('release.json: direct.checkout.portalUrl must be the Polar customer portal (polar.sh)')
    if not re.fullmatch(r'\d+(?:\.\d{2})?', str(co.get('price', ''))):
        p.append(f"release.json: direct.checkout.price {co.get('price')!r} must look like 14.99")
    if not re.fullmatch(r'[A-Z]{3}', str(co.get('currency', ''))):
        p.append(f"release.json: direct.checkout.currency {co.get('currency')!r} must be a 3-letter code")
    lo = co.get('launchOffer') or {}
    if str(lo.get('price', '')).strip():
        if not re.fullmatch(r'\d+(?:\.\d{2})?', str(lo['price'])):
            p.append(f"release.json: direct.checkout.launchOffer.price {lo['price']!r} must look like 14.99")
        elif re.fullmatch(r'\d+(?:\.\d{2})?', str(co.get('price', ''))) and not 0 < float(lo['price']) < float(co['price']):
            p.append('release.json: direct.checkout.launchOffer.price must be below the regular price')
        if not (isinstance(lo.get('days'), int) and 1 <= lo['days'] <= 90):
            p.append(f"release.json: direct.checkout.launchOffer.days {lo.get('days')!r} must be a whole number of days (1-90)")
        if lo.get('start') and not offer_window(rel):
            p.append(f"release.json: direct.checkout.launchOffer.start {lo['start']!r} must be the public launch instant in UTC, e.g. 2027-01-04T15:00:00Z (or YYYY-MM-DD for 00:00 UTC)")
        if co.get('available') and not lo.get('start'):
            p.append('release.json: direct.checkout.launchOffer.start (the public launch date) must be set when checkout '
                     'becomes available, or remove launchOffer.price to launch without the offer')
    if co.get('available') and not terms_approved(rel):
        p.append('release.json: legal.termsApproved must be true before checkout is available (published Terms and refund policy)')
    if co.get('available') and not co.get('priceConfirmed'):
        p.append('release.json: direct.checkout.priceConfirmed must be true before checkout is available')
    if co.get('available') and not dl.get('available'):
        p.append('release.json: checkout cannot be available before the download is (Pro unlocks the free app)')
    if mode == 'direct' and str(lo.get('price', '')).strip() and not regular_confirmed(rel):
        if co.get('available'):
            p.append('release.json: direct.checkout.regularPriceConfirmed must be true before checkout is available: the '
                     'price after the launch offer and the Polar product price depend on it (owner decision #2a)')
        if offer_state(rel) == 'ended':
            p.append('release.json: the launch offer has ended but the regular price is not confirmed '
                     '(direct.checkout.regularPriceConfirmed)')
    f = rel.get('features') or {}
    unknown = sorted(set(k for k in f if not k.startswith('_')) - set(FEATURES))
    if unknown:
        p.append(f'release.json: unknown features {unknown}; known: {list(FEATURES)}')
    if 'playground' in features(rel) and not {'compare', 'finderCsv'} <= features(rel):   # two of its lessons use them
        p.append('release.json: playground needs compare and finderCsv, because its lessons teach both')
    if features(rel) and re.fullmatch(r'\d+\.\d+(?:\.\d+)?', str(rel.get('version', ''))) and vkey(rel['version']) < vkey('0.9.0'):
        p.append(f"release.json: features {sorted(features(rel))} are 0.9 content and cannot ship in {rel['version']}")
    return p


def validate_history(rel, hist, root=None):
    """Problems with releases.json and its agreement with release.json (both modes)."""
    p, seen = [], set()
    for i, r in enumerate(hist.get('releases', [])):
        v = str(r.get('version', ''))
        where = f'releases.json: {v or "entry " + str(i)}'
        if not re.fullmatch(r'\d+\.\d+\.\d+', v):
            p.append(f'{where}: version must look like 0.8.0'); continue
        if v in seen:
            p.append(f'{where}: listed twice')
        seen.add(v)
        if r.get('status') not in STATUSES:
            p.append(f'{where}: status must be one of {STATUSES}')
        u = urlparse(str(r.get('url', '')))
        if u.scheme != 'https' or u.hostname != 'github.com' or f'/releases/download/v{v}/' not in u.path \
                or not u.path.lower().endswith('.dmg'):
            p.append(f'{where}: url must be the https GitHub release asset …/releases/download/v{v}/….dmg')
        if not re.fullmatch(r'[0-9a-f]{64}', str(r.get('sha256', ''))):
            p.append(f'{where}: sha256 must be 64 lowercase hex characters')
        if not isinstance(r.get('bytes'), int) or r['bytes'] <= 0:
            p.append(f'{where}: bytes must be the DMG size')
        if not re.fullmatch(r'\d+(?:\.\d+){0,2}', str(r.get('minimumMacOS', ''))):
            p.append(f'{where}: minimumMacOS is not a macOS version')
        if tuple(sorted(r.get('architectures') or [])) not in ARCH_TEXT:
            p.append(f'{where}: architectures must be ["arm64", "x86_64"] or ["arm64"]')
        if r.get('status') == 'public':
            if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(r.get('date', ''))):
                p.append(f'{where}: a public release needs its release date (YYYY-MM-DD)')
            base = Path(root or ROOT) / 'updates'
            if not (base / (notes_stem(r) + '.html')).exists():
                p.append(f'{where}: public, but its release notes updates/{notes_stem(r)}.html are missing')
    pub = public_releases(hist)
    if rel.get('mode') == 'direct' and state(rel)['download'] == 'live':
        dl = (rel.get('direct') or {}).get('download') or {}
        if not pub:
            p.append('releases.json: no public release while the download is live')
        else:
            top = pub[0]
            if top['version'] != rel.get('version'):
                p.append(f"releases.json: newest public release {top['version']} is not release.json's version {rel.get('version')}")
            if top.get('url') != dl.get('url'):
                p.append('releases.json: the newest public release and release.json link to different DMGs')
            if dl.get('sha256') and top.get('sha256') != dl['sha256']:
                p.append('releases.json: the newest public release and release.json disagree on the SHA-256')
    elif pub and rel.get('mode') != 'direct':
        pass   # allowed: coming-soon never renders the rows (state soon), so a prepared history cannot leak
    return p


def clean_notes(raw):
    """The app's release notes fragment → safe markup: comments and the title heading removed, only list/paragraph/
    emphasis tags kept, without attributes; everything else is escaped text."""
    from html.parser import HTMLParser
    raw = re.sub(r'<!--.*?-->|<(script|style|template|iframe|object)\b.*?</\1\s*>', '', raw, flags=re.S | re.I)
    raw = re.sub(r'<h[1-6][^>]*>.*?</h[1-6]>', '', raw, flags=re.S | re.I)
    out = []

    class P(HTMLParser):
        def handle_starttag(self, tag, attrs):
            if tag in NOTE_TAGS:
                out.append(f'<{tag}>')

        def handle_endtag(self, tag):
            if tag in NOTE_TAGS and tag != 'br':
                out.append(f'</{tag}>')

        def handle_data(self, data):
            out.append(html.escape(data, quote=False))
    P(convert_charrefs=True).feed(raw)
    return ''.join(out).strip()


def _a(href, event, placement, cls, text, extra=''):
    return (f'<a class="{cls}" href="{html.escape(href, quote=True)}" data-umami-event="{EVENTS[event]}" '
            f'data-umami-event-placement="{placement}"{extra}>{text}</a>')


DL_ICON = ('<svg class="dl-ic" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M8 2.5v8M4.5 7.5 8 11l3.5-3.5'
           'M3 13.5h10"/></svg>')


def notes_href(rel):
    return (_direct(rel).get('download') or {}).get('releaseNotesUrl') or 'releases.html'


REGULAR_PRICE = '<p class="plan-price"><strong><span data-price></span></strong> <span>one-time purchase</span></p>'
# the 0.8 phone Smart Paste card (Clean URL), unchanged from the live site
MSP_CLEAN_URL = '<div class="section-head"><p class="eyebrow">Smart Paste · <kbd>⌥V</kbd></p><h2 id="msp-heading">Paste the link, not the tracking.</h2></div><figure class="m-ba" data-ba><div class="mba-card"><div class="mba-row"><p class="ba-l">Copied</p><p class="ba-url">shop.example.com/<wbr>search?<wbr>q=mac%20mini<del><wbr>&amp;utm_source=email<wbr>&amp;utm_campaign=fall</del><span class="sr-only"> (the struck part is tracking)</span></p></div><div class="mba-row mba-after"><p class="ba-l">Pasted with <kbd>⌥V</kbd> <span class="ba-act">Clean URL</span></p><p class="ba-url">shop.example.com/<wbr>search?<wbr>q=mac%20mini</p></div></div><figcaption>Press <kbd>⌥V</kbd> and choose Clean URL.</figcaption></figure>'
CLEAN_PRICE = ('<p class="plan-price"><strong><span data-offer-price></span></strong> '
               '<span>Launch price · one-time purchase</span></p>')
CHECKOUT_FINE = 'Secure checkout by Polar, our reseller and merchant of record.'
# Next to every buy button (checkout is live only once the Terms are approved, so the link always works).
REFUND_FINE = 'Full refund within 14 days. <a class="text-link" href="terms.html#refunds">Refund policy</a>'


# Blocks shown only while a release feature is on: name → (feature, English markup).
FEATURE_BLOCKS = {
    'sp-compare-free': ('compare',
        '<li><strong>Compare.</strong> Copy a text, then a newer version, and choose Compare with Previous Copy to see what '
        'changed, word by word. Text and code, inline or side by side.</li>'),
    'sp-compare-pro': ('compare',
        '<li><strong>Compare JSON and tables.</strong> Changes by key, row and column, and reports you can export. '
        'Comparing is free 3 times; exporting is Pro.</li>'),
    'wn-compare': ('compare',
        '<article class="wn-item" id="compare"><h2>Compare</h2>'
        '<p>Copy a text, then a newer version, press <kbd>⌥V</kbd> and choose Compare with Previous Copy. Or open Compare from '
        'All Tools and add two texts from the clipboard, History or files. Changes are highlighted word by word, inline or '
        'side by side.</p>'
        '<p class="wn-plan"><span>Free</span> text and code · <span class="pro">Pro</span> JSON and tables (3 free tries), '
        'exported reports</p></article>'),
    'wn-csv': ('finderCsv',
        '<p>Have a CSV or TSV file? Copy it in Finder and press <kbd>⌥V</kbd>, or select it and press <kbd>⌥A</kbd>. '
        'The file is never changed.</p>'),
    'nav-playground': ('playground', '<a href="#playground">Playground</a>'),
    'home-playground': ('playground', playground_block.html()),
    'wn-playground': ('playground',
        '<article class="wn-item" id="playground"><h2>Learn it in Playground</h2>'
        '<p>Seven short lessons cover Smart Paste, Lens, Clipboard History, Compare, Quick Visuals, Capture Stack and Organize '
        'Folder. You practice with sample content, so your clipboard, files and free uses stay as they are.</p>'
        '<p class="wn-plan">Free · <a class="text-link" href="index.html#playground">See the lessons →</a></p></article>'),
    'playground-tip': ('playground',
        '<p>Want to practice first? Playground teaches each feature in a short lesson with sample content, so your own '
        'clipboard and files stay as they are. <a class="text-link" href="index.html#playground">See the lessons →</a></p>'),
    'support-compare': ('compare',
        '<h2 id="compare">Compare</h2>'
        '<p>Copy a text, then a newer version, press <kbd>⌥V</kbd> and choose Compare with Previous Copy. The action appears when '
        'your last two copies look like versions of the same text. For anything else, open Compare from All Tools and add each side '
        'with Use Clipboard, Choose from History… or Choose File…. Each side can have up to 50,000 lines and 25 MB.</p>'
        '<p>Comparing text and code is free, as often as you like. JSON and tables are part of Pro, and Free includes 3 tries; '
        'each one unlocks that pair from then on. Exporting a report needs Pro. To hide the action in Smart Paste, turn off '
        'Offer Compare with Previous Copy in Settings › Smart Paste.</p>'),
    # Legal text: the owner approves it with the rest of the policy before Compare is switched on.
    'privacy-compare': ('compare',
        '<h2>Compare</h2><p>Compare works on your Mac and keeps no copy of the texts, files or results. To recognize a JSON or '
        'table pair you already opened with a free try, Cliptika stores a fingerprint of the pair; the content can’t be read from '
        'it, and the key it was made with stays in the Keychain on your Mac. A report is saved only when you export it, where you '
        'choose.</p>'),
}


def price_html(rel, st):
    """The price lines for the offer state. An active offer ships the regular-price lines too (hidden): site.js swaps
    them in at data-offer-ends, so the page is right the moment the Polar discount expires, before any rebuild."""
    offer = st.get('offer', 'none')
    if clean_launch_price(rel, st):   # owner direction: the launch price only, until the regular price is confirmed
        return CLEAN_PRICE
    if offer == 'active':
        ends = iso_z(offer_window(rel)[1])
        return (f'<div class="plan-offer" data-offer-ends="{ends}">'
                '<p class="plan-price"><strong><span data-offer-price></span></strong> <s><span data-price></span></s> '
                '<span>one-time purchase</span></p>'
                '<p class="plan-offer-note">Launch offer: save <span data-offer-saving></span> until '
                '<span data-offer-until></span>. The regular price of <span data-price></span> applies after that.</p>'
                f'</div><div class="plan-regular" data-offer-regular hidden>{REGULAR_PRICE}</div>')
    if offer == 'pending':
        return (REGULAR_PRICE + '<p class="plan-offer-note">Launch offer: <span data-offer-price></span> instead of '
                '<span data-price></span> for the first <span data-offer-days></span> days after release.</p>')
    return REGULAR_PRICE


def render(name, placement, rel, st=None):
    """The English markup for one block in the given state (defaults to release.json's)."""
    st = st or state(rel)
    d = _direct(rel)
    dl_url = (d.get('download') or {}).get('url', '')
    co_url = (d.get('checkout') or {}).get('url', '')
    placement = placement or name
    live, buy = st['download'] == 'live', st['checkout']
    dl_btn = lambda cls='dl-btn': _a(dl_url, 'download', placement, cls, DL_ICON + '<span>Download for Mac</span>')
    buy_btn = lambda cls='buy-btn': _a(co_url, 'checkout', placement, cls, 'Get Lifetime Pro')
    if name == 'header':
        if live:
            return _a(dl_url, 'download', 'navigation', 'download', 'Download', ' aria-label="Download Cliptika for Mac"')
        return '<span class="download is-soon" aria-label="Coming soon for Mac">Coming soon</span>'
    if name == 'hero':
        if live:
            secondary = '<a class="hero-pro-link" href="#free-pro">Get Lifetime Pro</a>' if buy == 'live' else ''
            return (f'<div class="hero-dl">{dl_btn()}{secondary}</div>'
                    '<p class="compat">Free forever · Version <span data-version></span> · macOS <span data-macos></span> or later · '
                    '<a href="download.html">Installation help</a></p>')
        return ('<p class="soon-badge">Coming soon for Mac</p>'
                '<p class="compat">Free forever · For macOS <span data-macos></span> or later · No account required</p>')
    if name == 'cta-title':
        if live:
            return '<h2 id="cta-heading">Make more of what you copy.</h2>'
        return '<h2 id="cta-heading">Coming soon for Mac.</h2>'
    if name == 'cta-action':
        if live:
            return (f'<div class="cta-action">{dl_btn()}<p class="reassurance">Version <span data-version></span> · '
                    '<a class="text-link" href="download.html">Installation help</a></p></div>')
        return ''
    if name == 'free-offer':
        if live:
            return f'<div class="plan-buy">{dl_btn("dl-btn is-quiet")}<p class="plan-fine">Free download. No account required.</p></div>'
        return ''
    if name == 'pro-offer':
        price = price_html(rel, st)
        if buy == 'live':
            return (f'<div class="plan-buy">{price}{buy_btn()}<p class="plan-fine">{CHECKOUT_FINE} '
                    f'Pro upgrades the free app.</p><p class="plan-fine">{REFUND_FINE}</p></div>')
        if buy == 'price':
            return f'<div class="plan-buy">{price}<p class="plan-fine">Available at launch.</p></div>'
        return ''
    if name == 'download-main':
        if live:
            out = (f'<div class="dl-main">{dl_btn("dl-btn is-big")}'
                   '<p class="dl-meta">Version <span data-version></span> · Disk image (.dmg) · macOS <span data-macos></span> or later · '
                   '<span data-arch></span></p>'
                   f'<p class="dl-meta"><a class="text-link" href="{html.escape(notes_href(rel), quote=True)}">Release notes →</a>'
                   '<span aria-hidden="true"> · </span><a class="text-link" href="releases.html">All versions →</a></p>')
            if (d.get('download') or {}).get('sha256'):
                out += '<p class="dl-sha">SHA-256: <code translate="no"><span data-sha></span></code></p>'
            if d.get('verified', {}).get('notarized'):
                out += '<p class="dl-trust">Signed with a Developer ID certificate and notarized by Apple.</p>'
            return out + '</div>'
        return ('<div class="dl-main"><p class="dl-soon">Coming soon for Mac</p>'
                '<p class="dl-meta">The download will appear here when Cliptika <span data-release></span> is released.</p></div>')
    if name == 'download-pro':
        if buy == 'live':
            return (f'<div class="dl-pro-buy">{price_html(rel, st)}{buy_btn()}<p class="plan-fine">{CHECKOUT_FINE}</p>'
                    f'<p class="plan-fine">{REFUND_FINE}</p></div>')
        if buy == 'price':
            return (f'<div class="dl-pro-buy">{price_html(rel, st)}'
                    '<p class="plan-fine">Lifetime Pro goes on sale with the release.</p></div>')
        return '<div class="dl-pro-buy"><p class="plan-fine">Lifetime Pro goes on sale with the release.</p></div>'
    if name == 'terms-robots':   # the draft Terms page stays out of search results until approved
        return '' if terms_approved(rel) else '<meta name="robots" content="noindex">'
    if name in ('footer', 'footer-short'):   # Terms joins the footer once the owner approves it
        wn = '<a href="whats-new.html">What’s in <span data-release></span></a>' if name == 'footer' else ''
        terms = '<a href="terms.html">Terms</a>' if terms_approved(rel) else ''
        return ('<nav class="footer-links" aria-label="Footer navigation"><a href="download.html">Download</a>'
                f'<a href="releases.html">Release History</a><a href="privacy.html">Privacy</a>{terms}{wn}'
                '<a href="support.html">Support</a></nav>')
    if name == 'refund-line':
        line = ('<strong>Refunds.</strong> Full refund within 14 days of purchase, no reason needed: email support from your '
                'purchase email or with your order reference. A refund revokes the license.')
        # the refund promise appears only once the owner approves the Terms (and with it the refund policy)
        return f'<li>{line} <a class="text-link" href="terms.html#refunds">Refund policy</a></li>' if terms_approved(rel) else ''
    if name == 'status':
        if live:
            return ('<p class="muted dl-status">Version <span data-version></span> · '
                    '<a href="download.html">Download and installation</a></p>')
        return '<p class="muted dl-status">Coming soon for Mac</p>'
    if name == 'jsonld':
        return jsonld(rel, st)
    if name == 'portal':
        if buy == 'live':
            portal = (d.get('checkout') or {}).get('portalUrl', '')
            return f'<p><a class="text-link" href="{html.escape(portal, quote=True)}">Open the customer portal →</a></p>'
        return '<p class="plan-fine">The customer portal link appears here when Lifetime Pro goes on sale.</p>'
    if name == 'release-history':
        return history(rel, load_history(), st)
    # ---- release features (0.9). A disabled feature renders the 0.8 content.
    feats = features(rel)
    if name == 'features-meta':
        return f'<meta name="cliptika-features" content="{" ".join(sorted(feats))}">' if feats else ''
    if name == 'hero-new':
        if 'compare' in feats:
            return ''   # owner, 2026-12-24: no Compare button in the Hero
        return ('<a class="hero-new" href="quick-visuals.html">'
                'Quick Visuals</a>')
    if name == 'msp-card':   # phones: the one Smart Paste card on the homepage
        if 'compare' in feats:
            return ('<div class="section-head"><p class="eyebrow">Smart Paste · <kbd>⌥V</kbd></p>'
                    '<h2 id="msp-heading">See exactly what changed.</h2></div>'
                    '<figure class="m-ba m-cmp"><div class="mba-card">'
                    '<div class="mba-row"><p class="ba-l">Previous copy</p><p class="mcmp-t" dir="auto">'
                    'Team sync: Thursday at 2:00 PM.<br>Room: Cedar, 3rd floor, with a video link.</p></div>'
                    '<div class="mba-row mba-after"><p class="ba-l"><kbd>⌥V</kbd> <span class="ba-act">Compare with Previous Copy</span></p>'
                    '<p class="mcmp-t" dir="auto">Team sync: Thursday at <del>2:00</del> <ins>3:30</ins> PM.<br>Room: <del>Cedar</del> <ins>Maple</ins>, 3rd floor, with a video link.</p></div></div>'
                    '<figcaption>Copy a new version and press <kbd>⌥V</kbd>. Text and code are Free; JSON and tables are Pro.</figcaption>'
                    '</figure>')
        return MSP_CLEAN_URL
    if name == 'plan-free-extra':
        return (('<li>Compare text and code</li>' if 'compare' in feats else '')
                + ('<li>Playground, with seven short lessons</li>' if 'playground' in feats else ''))
    if name == 'plan-pro-extra':
        return '<li>Compare JSON and tables (3 free tries), and export reports</li>' if 'compare' in feats else ''
    if name == 'cta-facts':
        signed = ' · Signed and notarized by Apple' if d.get('verified', {}).get('notarized') else ''
        out = f'<p>For macOS <span data-macos></span> or later · <span data-arch></span>{signed} · No account.</p>'
        if 'playground' in feats:
            out += '<p class="cta-pg">New to Cliptika? Playground shows you around with sample content, right in the app. <a class="text-link" href="#playground">See the lessons →</a></p>'
        return out
    if name == 'sp-examples-heading':
        return f'<h2 id="xp-ex">{"Try six examples." if "compare" in feats else "Try five examples."}</h2>'
    if name == 'qv-where':
        base = '<strong>Right where you copy.</strong> Smart Paste <kbd>⌥V</kbd>, Lens <kbd>⌥A</kbd>, the Command Palette and the Menu Bar.'
        if 'finderCsv' in feats:
            return (f'<li>{base}</li><li><strong>From a file.</strong> Select a CSV or TSV file in Finder and press '
                    '<kbd>⌥A</kbd>, or copy it and press <kbd>⌥V</kbd>. The file is never changed.</li>')
        return f'<li>{base}</li>'
    if name in FEATURE_BLOCKS:   # content that exists only while its feature is on
        feature, markup = FEATURE_BLOCKS[name]
        return markup if feature in feats else ''
    raise SystemExit(f'unknown dist block {name!r}')


def history(rel, hist, st):
    rows = public_releases(hist) if st['download'] == 'live' else []
    if not rows:
        return ('<div class="rh-empty"><p class="dl-soon">Coming soon for Mac</p><p class="dl-meta">Versions of Cliptika available '
                'for download will be listed here, starting with Cliptika <span data-release></span>.</p></div>')
    out = []
    for i, r in enumerate(rows):
        latest = i == 0
        ev, label = ('download', 'Download') if latest else ('previous', 'Download this version')
        badge = '<span class="rh-badge">Latest</span>' if latest else ''
        out.append(
            f'<article class="rh-item" id="{anchor(r["version"])}" aria-labelledby="{anchor(r["version"])}-h">'
            f'<div class="rh-head"><h2 id="{anchor(r["version"])}-h" translate="no">{html.escape(r["version"])}</h2>{badge}</div>'
            f'<ul class="rh-meta"><li>Released <time datetime="{r["date"]}" data-date translate="no"></time></li>'
            f'<li>macOS <bdi translate="no">{html.escape(r["minimumMacOS"])}</bdi> or later</li>'
            f'<li>{ARCH_TEXT[tuple(sorted(r["architectures"]))]}</li></ul>'
            f'<div class="rh-notes" data-notes="{html.escape(notes_stem(r), quote=True)}" translate="no"></div>'
            f'<p class="rh-dl">{_a(r["url"], ev, "release-history", "text-link", label + " →")}'
            f'<span class="rh-sha">SHA-256 <code translate="no">{r["sha256"]}</code></span></p></article>')
    if len(rows) > 1:
        out.append('<p class="dl-note rh-warn">Installing an older version replaces the one you have. Your history and settings stay '
                   'on your Mac, but an older version may not read data saved by a newer one, so back up your Mac first. '
                   'Cliptika offers the latest version again when it checks for updates.</p>')
    return ''.join(out)


NAMES = ('header', 'hero', 'cta-title', 'cta-action', 'free-offer', 'pro-offer', 'download-main', 'download-pro', 'status', 'jsonld',
         'release-history', 'portal', 'terms-robots', 'footer', 'footer-short', 'refund-line', 'features-meta', 'hero-new',
         'msp-card', 'plan-free-extra', 'plan-pro-extra', 'cta-facts', 'sp-examples-heading', 'qv-where',
         *FEATURE_BLOCKS)


def all_states():
    return [{'download': d, 'checkout': c, 'offer': o} for d in ('soon', 'live') for c in ('none', 'price', 'live')
            for o in ('none', 'pending', 'active') if not (c == 'live' and d == 'soon')]


def variants(rel):
    """Every English fragment any state can produce, so translations are complete before a switch, not after."""
    sample = json.loads(json.dumps(rel))
    sample.setdefault('direct', {}).setdefault('verified', {})['notarized'] = True
    seen = []
    sample.setdefault('direct', {}).setdefault('download', {})['sha256'] = '0' * 64
    sample.setdefault('legal', {})['termsApproved'] = True
    sample['direct'].setdefault('checkout', {}).setdefault('launchOffer', {}).update(start='2000-01-01T12:00:00Z', days=30)
    for feats, regular, notarized in ((set(), True, True), (set(FEATURES), False, False)):   # features and clean price, on and off
        sample['features'] = {k: True for k in feats}
        sample['direct']['checkout']['regularPriceConfirmed'] = regular
        sample['direct']['verified']['notarized'] = notarized
        for st in all_states():
            for name in NAMES:
                if name in ('jsonld', 'features-meta'):
                    continue
                frag = render(name, 'cta', sample, st)
                if frag and frag not in seen:
                    seen.append(frag)
    two = {'releases': [dict(SAMPLE_ROW, version=v, url=SAMPLE_ROW['url'].replace('0.0.1', v)) for v in ('0.0.2', '0.0.1')]}
    seen.append(history(sample, two, {'download': 'live', 'checkout': 'none'}))
    return seen


SAMPLE_ROW = {'version': '0.0.1', 'status': 'public', 'date': '2000-01-01', 'minimumMacOS': '15.2',
              'architectures': ['arm64', 'x86_64'], 'sha256': '0' * 64, 'bytes': 1,
              'url': 'https://github.com/o/r/releases/download/v0.0.1/Cliptika-0.0.1.dmg'}


def jsonld(rel, st):
    d = _direct(rel)
    offers = [{'@type': 'Offer', 'price': '0', 'priceCurrency': (d.get('checkout') or {}).get('currency', 'USD'),
               'description': 'Cliptika Free'}]
    if st['checkout'] == 'live':
        co = d['checkout']
        offer = {'@type': 'Offer', 'price': str(co['price']), 'priceCurrency': co['currency'],
                 'url': co['url'], 'description': 'Cliptika Lifetime Pro'}
        if clean_launch_price(rel, st):
            offer['price'] = str(co['launchOffer']['price'])
        if st.get('offer') == 'active':   # the daily rebuild drops this the day the offer ends
            offer.update(price=str(co['launchOffer']['price']),
                         priceValidUntil=(offer_window(rel)[1] - datetime.timedelta(seconds=1)).date().isoformat())
        offers.append(offer)
    data = {'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': 'Cliptika',
            'applicationCategory': 'UtilitiesApplication', 'operatingSystem': f"macOS {d.get('minimumMacOS', '')} or later",
            'softwareVersion': rel['version'], 'url': 'https://cliptika.app/', 'offers': offers,
            'publisher': {'@type': 'Organization', 'name': 'YBMG Studio'}}
    if st['download'] == 'live':
        data['downloadUrl'] = d['download']['url']
        data['releaseNotes'] = notes_href(rel) if notes_href(rel).startswith('https://') else 'https://cliptika.app/releases.html'
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def apply_blocks(src, rel):
    """Fill every dist block in a page with the markup for the configured state."""
    return BLOCK.sub(lambda m: f'<!-- dist:{m.group(1)}{" " + m.group(2) if m.group(2) else ""} -->'
                     + render(m.group(1), m.group(2), rel) + f'<!-- /dist:{m.group(1)} -->', src)


DATE_EL = re.compile(r'(<time datetime="(\d{4})-(\d{2})-(\d{2})" data-date translate="no">)[^<]*(</time>)')
NOTES_EL = re.compile(r'(<div class="rh-notes" data-notes="([^"]+)" translate="no">).*?(</div>)', re.S)


def fill_values(src, rel, strings=None, lang='en', root=None):
    """Fill the value spans, dates and release notes (after translation). strings: the page language's catalog."""
    t = (lambda s: (strings or {}).get(s, s))
    vals = {'release': rel['label'], 'version': rel['version'], 'macos': _direct(rel).get('minimumMacOS', ''),
            'price': price_text(rel), 'arch': t(arch_key(rel)),
            'offer-price': price_text(rel, _offer(rel).get('price', '')), 'offer-days': str(_offer(rel).get('days', '')),
            'offer-saving': t(PERCENT_KEY).replace('{n}', str(offer_saving(rel))), 'offer-until': '',
            'sha': (_direct(rel).get('download') or {}).get('sha256', '')}
    w = offer_window(rel)
    if w:   # the exact end instant: "<localized date>, HH:MM UTC"
        end = w[1]
        vals['offer-until'] = (t(DATE_KEYS[end.month - 1]).replace('{day}', str(end.day)).replace('{year}', str(end.year))
                               + end.strftime(', %H:%M UTC'))
    src = VALUE_SPAN.sub(lambda m: m.group(1) + html.escape(vals[m.group(2)]) + m.group(3), src)
    src = DATE_EL.sub(lambda m: m.group(1) + t(DATE_KEYS[int(m.group(3)) - 1]).replace('{day}', str(int(m.group(4))))
                      .replace('{year}', m.group(2)) + m.group(5), src)

    def notes(m):
        base = Path(root or ROOT) / 'updates'
        local, en = base / f'{m.group(2)}.{lang}.html', base / f'{m.group(2)}.html'
        f = local if lang != 'en' and local.exists() else en
        if not f.exists():
            return m.group(0)
        attrs = '' if f == local or lang == 'en' else ' lang="en" dir="ltr"'
        return m.group(1)[:-1] + attrs + '>' + clean_notes(f.read_text()) + m.group(3)
    return NOTES_EL.sub(notes, src)


def required_keys():
    """Catalog keys the value spans need in every language."""
    return set(ARCH_TEXT.values()) | set(DATE_KEYS) | {PERCENT_KEY}
