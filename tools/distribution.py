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
    <span data-macos></span>    minimum macOS (15.2)       <span data-price></span>    price ($14.99)
    <span data-arch></span>     "Apple silicon and Intel" or "Apple silicon", translated

States
  download  "soon" until mode is "direct" AND direct.download.available AND a URL is set; then "live".
  checkout  "live" when download is live AND direct.checkout.available AND a URL is set; otherwise "price" when
            direct.checkout.priceConfirmed (the price is shown, no buy button), otherwise "none".
Nothing here fetches, charges or publishes anything; it only writes links the owner configured.
"""
import html
import json
import re
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
MODES = ('coming-soon', 'direct')
EVENTS = {'download': 'download_click', 'checkout': 'buy_click'}
PLACEMENTS = {'navigation', 'hero', 'cta', 'pricing', 'download-page', 'support'}
ARCH_TEXT = {('arm64', 'x86_64'): 'Apple silicon and Intel', ('arm64',): 'Apple silicon'}
VALUE_SPAN = re.compile(r'(<span data-(release|version|macos|price|arch)>)[^<]*(</span>)')
BLOCK = re.compile(r'<!-- dist:([a-z0-9-]+)(?: ([a-z-]+))? -->.*?<!-- /dist:\1 -->', re.S)


def load(path=None):
    return json.loads(Path(path or ROOT / 'release.json').read_text())


def _direct(rel):
    return rel.get('direct') or {}


def state(rel):
    d = _direct(rel)
    dl, co = d.get('download') or {}, d.get('checkout') or {}
    download = 'live' if rel.get('mode') == 'direct' and dl.get('available') and dl.get('url') else 'soon'
    if download == 'live' and co.get('available') and co.get('url'):
        checkout = 'live'
    elif co.get('priceConfirmed'):
        checkout = 'price'
    else:
        checkout = 'none'
    return {'download': download, 'checkout': checkout}


def price_text(rel):
    co = _direct(rel).get('checkout') or {}
    amount, cur = str(co.get('price', '')).strip(), str(co.get('currency', 'USD')).strip().upper()
    if not amount:
        return ''
    return f'${amount}' if cur == 'USD' else f'{amount} {cur}'


def arch_key(rel):
    return ARCH_TEXT.get(tuple(sorted(_direct(rel).get('architectures') or ['arm64', 'x86_64'])), 'Apple silicon and Intel')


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
                             ('direct.checkout.url', co.get('url'), co.get('available'))):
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
    if co.get('url') and re.search(r'(?i)(?:polar_(?:oat|pat|at)_|secret|token=|api[_-]?key)', co['url']):
        p.append('release.json: direct.checkout.url looks like it contains a credential; use the public checkout link only')
    if not re.fullmatch(r'\d+(?:\.\d{2})?', str(co.get('price', ''))):
        p.append(f"release.json: direct.checkout.price {co.get('price')!r} must look like 14.99")
    if not re.fullmatch(r'[A-Z]{3}', str(co.get('currency', ''))):
        p.append(f"release.json: direct.checkout.currency {co.get('currency')!r} must be a 3-letter code")
    if co.get('available') and not co.get('priceConfirmed'):
        p.append('release.json: direct.checkout.priceConfirmed must be true before checkout is available')
    if co.get('available') and not dl.get('available'):
        p.append('release.json: checkout cannot be available before the download is (Pro unlocks the free app)')
    return p


def _a(href, event, placement, cls, text, extra=''):
    return (f'<a class="{cls}" href="{html.escape(href, quote=True)}" data-umami-event="{EVENTS[event]}" '
            f'data-umami-event-placement="{placement}"{extra}>{text}</a>')


DL_ICON = ('<svg class="dl-ic" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M8 2.5v8M4.5 7.5 8 11l3.5-3.5'
           'M3 13.5h10"/></svg>')


def notes_href(rel):
    return (_direct(rel).get('download') or {}).get('releaseNotesUrl') or 'whats-new.html'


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
        price = '<p class="plan-price"><strong><span data-price></span></strong> <span>one-time purchase</span></p>'
        if buy == 'live':
            return (f'<div class="plan-buy">{price}{buy_btn()}<p class="plan-fine">Secure checkout by Polar, our payment partner. '
                    'Pro upgrades the free app.</p></div>')
        if buy == 'price':
            return f'<div class="plan-buy">{price}<p class="plan-fine">Available at launch.</p></div>'
        return ''
    if name == 'download-main':
        if live:
            out = (f'<div class="dl-main">{dl_btn("dl-btn is-big")}'
                   '<p class="dl-meta">Version <span data-version></span> · Disk image (.dmg) · macOS <span data-macos></span> or later · '
                   '<span data-arch></span></p>'
                   f'<p class="dl-meta"><a class="text-link" href="{html.escape(notes_href(rel), quote=True)}">Release notes →</a></p>')
            if d.get('verified', {}).get('notarized'):
                out += '<p class="dl-trust">Signed with an Apple Developer ID and notarized by Apple.</p>'
            return out + '</div>'
        return ('<div class="dl-main"><p class="dl-soon">Coming soon for Mac</p>'
                '<p class="dl-meta">The download will appear here when Cliptika <span data-release></span> is released.</p></div>')
    if name == 'download-pro':
        if buy == 'live':
            return (f'<div class="dl-pro-buy"><p class="plan-price"><strong><span data-price></span></strong> <span>one-time purchase</span></p>'
                    f'{buy_btn()}<p class="plan-fine">Secure checkout by Polar, our payment partner.</p></div>')
        if buy == 'price':
            return ('<div class="dl-pro-buy"><p class="plan-price"><strong><span data-price></span></strong> <span>one-time purchase</span></p>'
                    '<p class="plan-fine">Lifetime Pro goes on sale with the release.</p></div>')
        return '<div class="dl-pro-buy"><p class="plan-fine">Lifetime Pro goes on sale with the release.</p></div>'
    if name == 'status':
        if live:
            return ('<p class="muted dl-status">Version <span data-version></span> · '
                    '<a href="download.html">Download and installation</a></p>')
        return '<p class="muted dl-status">Coming soon for Mac</p>'
    if name == 'jsonld':
        return jsonld(rel, st)
    raise SystemExit(f'unknown dist block {name!r}')


NAMES = ('header', 'hero', 'cta-title', 'cta-action', 'free-offer', 'pro-offer', 'download-main', 'download-pro', 'status', 'jsonld')


def all_states():
    return [{'download': d, 'checkout': c} for d in ('soon', 'live') for c in ('none', 'price', 'live')
            if not (c == 'live' and d == 'soon')]


def variants(rel):
    """Every English fragment any state can produce, so translations are complete before a switch, not after."""
    sample = json.loads(json.dumps(rel))
    sample.setdefault('direct', {}).setdefault('verified', {})['notarized'] = True
    seen = []
    for st in all_states():
        for name in NAMES:
            if name == 'jsonld':
                continue
            frag = render(name, 'cta', sample, st)
            if frag and frag not in seen:
                seen.append(frag)
    return seen


def jsonld(rel, st):
    d = _direct(rel)
    offers = [{'@type': 'Offer', 'price': '0', 'priceCurrency': (d.get('checkout') or {}).get('currency', 'USD'),
               'description': 'Cliptika Free'}]
    if st['checkout'] == 'live':
        co = d['checkout']
        offers.append({'@type': 'Offer', 'price': str(co['price']), 'priceCurrency': co['currency'],
                       'url': co['url'], 'description': 'Cliptika Lifetime Pro'})
    data = {'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': 'Cliptika',
            'applicationCategory': 'UtilitiesApplication', 'operatingSystem': f"macOS {d.get('minimumMacOS', '')} or later",
            'softwareVersion': rel['version'], 'url': 'https://cliptika.app/', 'offers': offers,
            'publisher': {'@type': 'Organization', 'name': 'YBMG Studio'}}
    if st['download'] == 'live':
        data['downloadUrl'] = d['download']['url']
        data['releaseNotes'] = notes_href(rel) if notes_href(rel).startswith('https://') else 'https://cliptika.app/whats-new.html'
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def apply_blocks(src, rel):
    """Fill every dist block in a page with the markup for the configured state."""
    return BLOCK.sub(lambda m: f'<!-- dist:{m.group(1)}{" " + m.group(2) if m.group(2) else ""} -->'
                     + render(m.group(1), m.group(2), rel) + f'<!-- /dist:{m.group(1)} -->', src)


def fill_values(src, rel, strings=None):
    """Fill the value spans (after translation). strings: the page language's catalog, for data-arch."""
    t = (lambda s: (strings or {}).get(s, s))
    vals = {'release': rel['label'], 'version': rel['version'], 'macos': _direct(rel).get('minimumMacOS', ''),
            'price': price_text(rel), 'arch': t(arch_key(rel))}
    return VALUE_SPAN.sub(lambda m: m.group(1) + html.escape(vals[m.group(2)]) + m.group(3), src)


def required_keys():
    """Catalog keys the value spans need in every language."""
    return set(ARCH_TEXT.values())
