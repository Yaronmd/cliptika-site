"""Analytics audit: the loader is on every page (all languages), and every tracked CTA is a plain link to exactly the
URL release.json configures, with one Umami event and a known placement.

  python3 tests/check_analytics.py [SITE_ROOT]

Events (data-umami-event; no extra JavaScript handlers, so one click = one event):
  download_click  links to direct.download.url (the DMG)
  buy_click       links to direct.checkout.url (Polar-hosted checkout)
  download_previous_click  Release History: links to an earlier public version's DMG (releases.json)
A click is not an install or a purchase: Umami sees only that the link was clicked.
"""
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import distribution as dist  # noqa: E402

CFG = json.loads((ROOT / 'i18n' / 'languages.json').read_text())
REL = dist.load(ROOT / 'release.json')
ST = dist.state(REL)
PAGES = [lang['path'] + p for lang in CFG['languages'] for p in CFG['pages']]
EXPECT = {'download_click': REL['direct']['download'].get('url'), 'buy_click': REL['direct']['checkout'].get('url')}
PREVIOUS = {r['url'] for r in dist.public_releases(dist.load_history(ROOT))[1:]}


class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts, self.tracked, self.store = [], [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'script' and attrs.get('src'):
            self.scripts.append(attrs['src'])
        if tag == 'a' and urlparse(attrs.get('href', '')).hostname in {'apps.apple.com', 'itunes.apple.com'}:
            self.store.append(attrs)
        if 'data-umami-event' in attrs:
            self.tracked.append((tag, attrs))


counts = {'download_click': 0, 'buy_click': 0, 'download_previous_click': 0}
for page in PAGES:
    parser = Audit()
    parser.feed((ROOT / page).read_text())
    up = '../' if '/' in page else ''
    assert parser.scripts.count(up + 'analytics-config.js') == 1, page
    assert parser.scripts.count(up + 'analytics.js') == 1, page
    assert parser.scripts.index(up + 'analytics-config.js') < parser.scripts.index(up + 'analytics.js'), page
    assert not parser.store, (page, 'App Store link while the App Store Edition is paused', parser.store)
    for tag, a in parser.tracked:
        ev = a['data-umami-event']
        assert tag == 'a', (page, 'tracked element must be a plain link', a)
        assert ev in EXPECT or ev == 'download_previous_click', (page, 'unknown event', ev)
        assert a.get('data-umami-event-placement') in dist.PLACEMENTS, (page, 'placement', a)
        assert urlparse(a.get('href', '')).scheme == 'https', (page, 'https', a)
        if ev == 'download_previous_click':
            assert a['href'] in PREVIOUS, (page, 'an earlier version link must be a public releases.json entry', a['href'])
        else:
            assert a['href'] == EXPECT[ev], (page, f'{ev} must link to release.json\'s URL', a['href'])
        assert 'onclick' not in a and 'target' not in a, (page, 'no handler or new window on a tracked link', a)
        counts[ev] += 1
    if ST['download'] == 'live':
        assert any(a['data-umami-event'] == 'download_click' for _, a in parser.tracked), (page, 'no download link')
if ST['download'] == 'soon':
    assert not any(counts.values()), counts
if ST['checkout'] != 'live':
    assert counts['buy_click'] == 0, counts
print(f"PASS: loader on {len(PAGES)} pages; {counts['download_click']} download and {counts['buy_click']} checkout links checked "
      f"(download: {ST['download']}, checkout: {ST['checkout']}).")
