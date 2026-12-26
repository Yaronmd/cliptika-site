"""Direct distribution configuration: release.json → every page, in every language, and the deploy gate.

  python3 tests/distribution_test.py

Each case builds a throwaway copy of the site with a modified release.json (the repository is never touched), then
checks the generated pages, tools/release_check.py and tests/check_analytics.py. No network: the gate runs without
--deploy/--online, and every URL below is an example that is never requested.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import distribution as dist  # noqa: E402

LANGS = json.loads((ROOT / 'i18n' / 'languages.json').read_text())['languages']
PAGES = json.loads((ROOT / 'i18n' / 'languages.json').read_text())['pages']
DMG = 'https://github.com/example-owner/example-releases/releases/download/v0.9.0/Cliptika-0.9.0.dmg'
CHECKOUT = 'https://buy.polar.sh/polar_cl_EXAMPLE'
NOTES = 'https://github.com/example-owner/example-releases/releases/tag/v0.9.0'
IGNORE = shutil.ignore_patterns('.git', 'marketing', 'qa', 'node_modules', '_preview', '*.png', '*.jpg', '*.mp4', 'assets')
STAGE = ROOT / 'tests' / 'fixtures' / 'release-stage'   # synthetic app release stage; its DMG URL is DMG above
LAUNCH = '2027-01-04T15:30:00Z'   # example public launch instant: the offer ends exactly 30 × 24 h later, 2027-02-03T15:30:00Z
TODAY = '2027-01-10'    # every Site builds as if on this UTC date (CLIPTIKA_BUILD_DATE), unless a test says otherwise


def launched(rel, checkout=True, offer_start=LAUNCH):
    rel = json.loads(json.dumps(rel))
    rel['mode'] = 'direct'
    d = rel['direct']
    d['download'].update(available=True, url=DMG, releaseNotesUrl=NOTES)
    # a full launch: the owner has also confirmed the regular price after the offer (#2a), so the offer shows it struck
    d['checkout'].update(priceConfirmed=True, regularPriceConfirmed=True, available=checkout, url=CHECKOUT if checkout else '')
    d['checkout']['launchOffer']['start'] = offer_start if checkout else ''
    rel.setdefault('legal', {})['termsApproved'] = checkout   # checkout needs the published Terms and refund policy
    for k in d['verified']:
        if not k.startswith('_'):
            d['verified'][k] = True
    return rel


class Site:
    """A temporary copy of the website built with a given release.json."""

    def __init__(self, rel, strip_pending=False, stage=None, history=None, today=TODAY):
        self.today = today
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / 'site'
        shutil.copytree(ROOT, self.root, ignore=IGNORE)
        if stage is not None or rel.get('mode') == 'direct':   # as the owner would: import the app's stage first
            self.imported = self.run('tools/release_import.py', '--stage', str(stage or STAGE), '--public')
            assert self.imported.returncode == 0, self.imported.stdout + self.imported.stderr
            rel = json.loads(json.dumps(rel))
            if not rel['direct']['download'].get('sha256'):
                rel['direct']['download']['sha256'] = json.loads((self.root / 'release.json').read_text())['direct']['download']['sha256']
        (self.root / 'release.json').write_text(json.dumps(rel, indent=2))
        if history:   # extra releases.json rows (and their notes), e.g. earlier or withdrawn versions
            h = json.loads((self.root / 'releases.json').read_text())
            for row in history:
                h['releases'].append(row)
                stem = row['url'].rsplit('/', 1)[-1][:-4]
                for code in ('', '.de', '.he', '.es', '.ru'):
                    (self.root / 'updates' / f'{stem}{code}.html').write_text(f'<h2>x</h2><ul><li>Notes {row["version"]}{code}</li></ul>')
            (self.root / 'releases.json').write_text(json.dumps(h, indent=2))
        if strip_pending:   # what the owner does once the license steps and privacy text are verified
            for p in PAGES:
                f = self.root / p
                src = re.sub(r'<p class="legal-draft"[^>]*>.*?</p>\n?', '', f.read_text())   # the owner's Terms approval
                src = re.sub(r'<p class="muted">Draft for owner review[^<]*</p>', '', src)
                f.write_text(re.sub(r' data-pending="[^"]*"', '', src))
        self.build = self.run('tools/i18n_build.py')

    def run(self, script, *args):
        env = dict(__import__('os').environ, CLIPTIKA_BUILD_DATE=self.today)
        return subprocess.run([sys.executable, str(self.root / script), *args], cwd=self.root, capture_output=True, text=True,
                              env=env)

    def page(self, lang, page):
        return (self.root / lang['path'] / page).read_text()

    def close(self):
        self.tmp.cleanup()


PLAYGROUND_HE = 'מגרש המשחקים'   # the feature's Hebrew name, as in the approved design


class DistributionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rel = dist.load()

    def test_repository_config_is_valid_and_coming_soon(self):
        self.assertEqual(dist.validate(self.rel), [])
        self.assertEqual(self.rel['mode'], 'coming-soon', 'launch is the owner\'s switch, not a default')
        self.assertEqual(dist.state(self.rel), {'download': 'soon', 'checkout': 'none', 'offer': 'pending'})
        self.assertFalse(self.rel['direct']['download']['available'] or self.rel['direct']['checkout']['available'])
        self.assertEqual(self.rel['direct']['download']['url'], '', 'the DMG URL comes from the app\'s release stage at import')
        co = self.rel['direct']['checkout']
        self.assertRegex(co['url'], r'^https://buy\.polar\.sh/polar_cl_[A-Za-z0-9]+$', 'the handoff\'s public checkout link, inert until launch')
        self.assertEqual(co['portalUrl'], 'https://polar.sh/ybmg-studio/portal')
        self.assertFalse(co['priceConfirmed'], 'the owner confirms the price')
        self.assertEqual(co['price'], '19.99', 'regular Lifetime Pro price')
        self.assertEqual(co['launchOffer'], {'price': '14.99', 'days': 30, 'start': ''},
                         'launch offer configured but not started: its start is the actual public launch date')
        self.assertEqual(dist.offer_saving(self.rel), 25)
        self.assertEqual(dist.public_releases(dist.load_history()), [], 'no public version before launch')
        self.assertFalse((ROOT / 'updates' / 'appcast.xml').exists(), 'no Sparkle feed in the repository before the release')

    def test_repository_pages_match_config(self):
        for script in ('tools/release_check.py', 'tests/check_analytics.py'):
            r = subprocess.run([sys.executable, str(ROOT / script)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, script + '\n' + r.stdout + r.stderr)
        for lang in LANGS:
            for page in PAGES:
                html = (ROOT / lang['path'] / page).read_text()
                self.assertIn('class="download is-soon"', html, f'{lang["code"]}/{page}')
                self.assertNotRegex(html, r'\.dmg"|href="https://[^"]*polar\.sh|data-umami-event=|apps\.apple\.com', f'{lang["code"]}/{page}')
                self.assertNotRegex(html, r'\$1[49]\.99', 'prices are shown only after the owner confirms them')

    def test_coming_soon_ignores_urls_until_launch(self):
        rel = json.loads(json.dumps(self.rel))
        rel['direct']['download'].update(available=True, url=DMG)
        rel['direct']['checkout'].update(available=True, url=CHECKOUT, priceConfirmed=True)
        rel['direct']['checkout']['launchOffer']['start'] = LAUNCH
        rel['legal']['termsApproved'] = True
        s = Site(rel, strip_pending=True)
        try:
            self.assertEqual(s.build.returncode, 0, s.build.stdout)
            for lang in LANGS:
                html = s.page(lang, 'index.html')
                self.assertNotIn(DMG, html)
                self.assertNotIn(CHECKOUT, html)
                self.assertIn('is-soon', html)
            self.assertEqual(s.run('tools/release_check.py').returncode, 0)
        finally:
            s.close()

    def test_launch_renders_download_and_checkout_in_every_language(self):
        s = Site(launched(self.rel), strip_pending=True)
        try:
            self.assertEqual(s.build.returncode, 0, s.build.stdout)
            gate = s.run('tools/release_check.py')
            self.assertEqual(gate.returncode, 0, gate.stdout)
            audit = s.run('tests/check_analytics.py', str(s.root))
            self.assertEqual(audit.returncode, 0, audit.stdout + audit.stderr)
            cta = {'en': 'Download for Mac', 'de': 'Für den Mac laden', 'he': 'הורדה ל-⁠Mac', 'es': 'Descargar para Mac',
                   'ru': 'Скачать для Mac'}
            buy = {'en': 'Get Lifetime Pro', 'de': 'Lifetime Pro kaufen', 'he': 'רכישת Pro לכל החיים',
                   'es': 'Comprar Pro de por vida', 'ru': 'Купить бессрочную лицензию Pro'}
            for lang in LANGS:
                for page in PAGES:
                    html = s.page(lang, page)
                    self.assertNotIn('is-soon', html, f'{lang["code"]}/{page}')
                    self.assertRegex(html, r'<a class="download" href="' + re.escape(DMG) + r'" data-umami-event="download_click" '
                                     r'data-umami-event-placement="navigation"', f'{lang["code"]}/{page} header')
                home = s.page(lang, 'index.html')
                self.assertIn(cta[lang['code']], home)
                self.assertIn(f'href="{CHECKOUT}" data-umami-event="buy_click" data-umami-event-placement="pricing">{buy[lang["code"]]}</a>', home)
                self.assertIn('<span data-offer-price>$14.99</span></strong> <s><span data-price>$19.99</span></s>', home)
                self.assertIn('data-offer-ends="2027-02-03T15:30:00Z"', home)
                self.assertIn('<div class="plan-regular" data-offer-regular hidden>', home)
                self.assertIn('<span data-offer-until>' + {'en': 'February 3, 2027, 15:30 UTC', 'de': '3. Februar 2027, 15:30 UTC'}
                              .get(lang['code'], ''), home)
                self.assertIn('<span data-offer-saving>' + ('25%' if lang['code'] in ('en', 'he') else '25 %') + '</span>', home)
                self.assertIn('data-offer-ends="2027-02-03T15:30:00Z"', s.page(lang, 'download.html'))
                self.assertIn('<span data-version>0.9.0</span>', home)
                self.assertIn('<span data-macos>15.2</span>', home)
                ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', home, re.S).group(1))
                self.assertEqual(ld['downloadUrl'], DMG)
                self.assertEqual([o['price'] for o in ld['offers']], ['0', '14.99'])
                self.assertEqual(ld['offers'][1]['priceValidUntil'], '2027-02-03')
                dl = s.page(lang, 'download.html')
                self.assertIn('data-umami-event-placement="download-page"', dl)
                self.assertIn(f'href="{NOTES}"', dl)
                self.assertNotIn('data-pending', dl)
            self.assertIn('dir="rtl"', s.page(LANGS[2], 'download.html'))
        finally:
            s.close()

    def test_download_live_before_checkout(self):
        s = Site(launched(self.rel, checkout=False), strip_pending=True)
        try:
            self.assertEqual(s.build.returncode, 0, s.build.stdout)
            self.assertEqual(s.run('tools/release_check.py').returncode, 0)
            for lang in LANGS:
                home = s.page(lang, 'index.html')
                self.assertIn('download_click', home)
                self.assertNotIn('buy_click', home)
                self.assertNotIn('polar.sh', home)
                self.assertIn('<strong><span data-price>$19.99</span></strong>', home, 'the confirmed price is shown before checkout opens')
                self.assertIn('<span data-offer-price>$14.99</span>', home, 'the launch offer is announced, not started')
                self.assertIn('<span data-offer-days>30</span>', home)
                self.assertNotIn('data-offer-ends', home)
        finally:
            s.close()

    def test_launch_offer_lasts_exactly_30_days(self):
        rel = launched(self.rel)
        for now, state in (('2027-01-04T15:29:59Z', 'pending'), ('2027-01-04T15:30:00Z', 'active'),
                           ('2027-02-03T15:29:59Z', 'active'), ('2027-02-03T15:30:00Z', 'ended')):
            self.assertEqual(dist.offer_state(rel, dist.parse_instant(now)), state, now)
        start, end = dist.offer_window(rel)
        self.assertEqual(end - start, dist.datetime.timedelta(hours=720))
        # the Pages schedule redeploys only in the 48 h after a boundary
        for now, run in (('2027-01-04T15:00:00Z', False), ('2027-01-05T00:07:00Z', True), ('2027-01-20T00:07:00Z', False),
                         ('2027-02-04T00:07:00Z', True), ('2027-02-05T16:00:00Z', False)):
            self.assertEqual(dist.offer_boundary_recent(rel, dist.parse_instant(now)), run, now)
        self.assertFalse(dist.offer_boundary_recent(self.rel), 'production: no offer start, the schedule never deploys')
        s = Site(launched(self.rel), strip_pending=True, today='2027-02-04T00:07:00Z')
        try:
            self.assertEqual(s.build.returncode, 0, s.build.stdout)
            for lang in LANGS:
                for page in ('index.html', 'download.html'):
                    html = s.page(lang, page)
                    self.assertNotIn('data-offer', html, f'{lang["code"]}/{page}: the offer is gone after the rebuild')
                    self.assertIn('<strong><span data-price>$19.99</span></strong>', html)
                ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', s.page(lang, 'index.html'), re.S).group(1))
                self.assertEqual([o['price'] for o in ld['offers']], ['0', '19.99'])
                self.assertNotIn('priceValidUntil', ld['offers'][1])
        finally:
            s.close()

    def test_terms_stay_a_draft_until_approved(self):
        self.assertFalse(self.rel['legal']['termsApproved'], 'the owner approves the Terms and refund policy')
        for lang in LANGS:
            t = (ROOT / lang['path'] / 'terms.html').read_text()
            self.assertIn('<meta name="robots" content="noindex">', t)
            self.assertIn('class="legal-draft"', t)
            for page in PAGES:
                if page != 'terms.html':
                    self.assertNotIn('href="terms.html', (ROOT / lang['path'] / page).read_text(), f'{lang["code"]}/{page}')
            self.assertNotIn('Refunds.', (ROOT / lang['path'] / 'support.html').read_text().replace('Refunds.</strong>', ''))
        self.assertNotIn('terms.html', (ROOT / 'sitemap.xml').read_text())
        self.assertIn('python3 tools/assemble_site.py _site', (ROOT / '.github' / 'workflows' / 'pages.yml').read_text())
        self.assertIn('if not dist.terms_approved(rel):', (ROOT / 'tools' / 'assemble_site.py').read_text(), 'the assembly drops the draft')
        rel = launched(self.rel, checkout=False)
        rel['legal']['termsApproved'] = True
        s = Site(rel)   # approved, but the draft notes are still in terms.html
        try:
            self.assertIn('legal.termsApproved is true but the page still has draft notes', s.run('tools/release_check.py').stdout)
        finally:
            s.close()
        s = Site(rel, strip_pending=True)
        try:
            self.assertEqual(s.build.returncode, 0, s.build.stdout)
            self.assertEqual(s.run('tools/release_check.py').returncode, 0)
            for lang in LANGS:
                self.assertIn('<a href="terms.html">', s.page(lang, 'index.html'))
                self.assertIn('href="terms.html#refunds"', s.page(lang, 'support.html'))
                self.assertNotIn('noindex', s.page(lang, 'terms.html'))
            self.assertIn('https://cliptika.app/he/terms.html', (s.root / 'sitemap.xml').read_text())
        finally:
            s.close()

    def test_launch_requires_verification_and_no_pending_copy(self):
        rel = launched(self.rel)
        rel['direct']['verified']['licenseHelp'] = False
        s = Site(rel)   # data-pending notes left in place
        try:
            out = s.run('tools/release_check.py').stdout
            self.assertIn('direct.verified.licenseHelp must be true', out)
            self.assertIn('data-pending', out)
        finally:
            s.close()

    def test_apple_silicon_only(self):
        rel = launched(self.rel)
        rel['direct']['architectures'] = ['arm64']
        s = Site(rel, strip_pending=True)
        try:
            self.assertEqual(s.build.returncode, 0, s.build.stdout)
            self.assertIn('<span data-arch>Apple silicon</span>', s.page(LANGS[0], 'download.html'))
            self.assertIn('<span data-arch>Apple Silicon</span>', s.page(LANGS[1], 'download.html'))
            self.assertNotIn('Intel', s.page(LANGS[0], 'download.html'))
        finally:
            s.close()

    def test_clean_launch_price_until_the_regular_price_is_decided(self):
        """v4 (OD-W13): $14.99 alone, no struck regular price, while #2a is open; checkout and the offer's end wait for it."""
        rel = json.loads(json.dumps(self.rel))
        rel['direct']['checkout']['priceConfirmed'] = True   # what the owner shows; the regular price stays undecided
        self.assertFalse(dist.regular_confirmed(rel))
        self.assertTrue(dist.clean_launch_price(rel, dist.state(rel)))
        self.assertEqual(dist.validate(rel), [])
        s = Site(rel)
        try:
            self.assertEqual(s.build.returncode, 0, s.build.stdout + s.build.stderr)
            for lang in LANGS:
                html = s.page(lang, 'index.html')
                self.assertIn('<span data-offer-price>$14.99</span>', html, lang['code'])
                self.assertNotIn('19.99', html, f"{lang['code']}: no regular price anywhere, JSON-LD included")
                self.assertNotIn('<s>', html, f"{lang['code']}: no struck regular price")
        finally:
            s.close()
        live = launched(self.rel)
        live['direct']['checkout']['regularPriceConfirmed'] = False
        self.assertIn('regularPriceConfirmed must be true before checkout', ' '.join(dist.validate(live)))

    def test_release_features_are_gated(self):
        """Compare / Finder CSV (FG-2) and Playground (FG-3) are build-time switches, refused before 0.9 and absent when off."""
        self.assertEqual(dist.features(self.rel), {'compare', 'finderCsv'}, 'on while coming soon (owner, 2026-12-26); Playground stays off')
        s = Site(self.rel)
        try:
            self.assertEqual(s.build.returncode, 0, s.build.stdout + s.build.stderr)
            for lang in LANGS:
                self.assertIn('<meta name="cliptika-features" content="compare finderCsv">', s.page(lang, 'index.html'))
                for page in PAGES:   # Playground is not mentioned anywhere
                    html = s.page(lang, page)
                    for word in ('Playground', PLAYGROUND_HE, 'data-pg'):
                        self.assertNotIn(word, html, f'{lang["code"]}/{page}')
        finally:
            s.close()
        bad = json.loads(json.dumps(self.rel)); bad.update(version='0.8.0', label='0.8', features={'compare': True})
        self.assertIn('0.9', ' '.join(dist.validate(bad)), 'a 0.8 release cannot show 0.9 features')
        alone = json.loads(json.dumps(self.rel)); alone['features'] = {'playground': True}
        self.assertIn('playground needs compare', ' '.join(dist.validate(alone)), 'its lessons teach Compare and CSV')
        bad['features'] = {'git': True}; bad['version'] = '0.9.0'
        self.assertIn('git', ' '.join(dist.validate(bad)))
        off = json.loads(json.dumps(self.rel)); off['features'] = {}
        s = Site(off)
        try:
            self.assertEqual(s.build.returncode, 0, s.build.stdout + s.build.stderr)
            for lang in LANGS:
                for page in PAGES:   # an unaccepted feature is not mentioned anywhere
                    html = s.page(lang, page)
                    for block in dist.FEATURE_BLOCKS:
                        self.assertNotRegex(html, rf'<!-- dist:{block} --><(?!!-- /dist)', f'{lang["code"]}/{page}: {block}')
                    self.assertNotIn('cliptika-features', html)
                    self.assertNotIn('data-open-compare', html)
                    self.assertNotIn('Playground', html)
                    self.assertNotIn(PLAYGROUND_HE, html)
                    self.assertNotIn('data-pg', html)
                    if page in ('quick-visuals.html', 'whats-new.html'):   # elsewhere CSV is Clipboard to File's own format
                        self.assertNotIn('CSV', html, f'{lang["code"]}/{page}')
        finally:
            s.close()
        on = json.loads(json.dumps(self.rel)); on.update(version='0.9.0', label='0.9')
        on['features'] = {'compare': True, 'playground': True, 'finderCsv': True}
        self.assertEqual(dist.validate(on), [])
        s = Site(on)
        try:
            self.assertEqual(s.build.returncode, 0, s.build.stdout + s.build.stderr)
            for lang in LANGS:
                home = s.page(lang, 'index.html')
                self.assertIn('<meta name="cliptika-features" content="compare finderCsv playground">', home)
                self.assertNotIn('data-open-compare', home)   # no Compare button in the Hero (owner, 2026-12-24)
                self.assertIn('class="cta-pg"', home)
                self.assertIn('id="xp-ex"', s.page(lang, 'smart-paste.html'))
                self.assertIn('CSV', s.page(lang, 'quick-visuals.html'))
                for page, ids in {'whats-new.html': ('id="compare"', 'id="playground"', 'CSV'), 'support.html': ('id="compare"', 'Playground'),
                                  'download.html': ('Playground',), 'privacy.html': ('JSON',)}.items():
                    for want in ids:
                        want = PLAYGROUND_HE if want == 'Playground' and lang['code'] == 'he' else want
                        self.assertIn(want, s.page(lang, page), f'{lang["code"]}/{page}')
            self.assertIn('Compare text and code', s.page(LANGS[0], 'index.html'))
            self.assertIn('Try six examples.', s.page(LANGS[0], 'smart-paste.html'))
        finally:
            s.close()

    def test_invalid_configurations_are_rejected(self):
        base = launched(self.rel)
        cases = {
            'must be an https URL': lambda d: d['download'].update(url=DMG.replace('https', 'http')),
            'must point to the .dmg file': lambda d: d['download'].update(url='https://example.com/cliptika.zip'),
            'Polar-hosted checkout': lambda d: d['checkout'].update(url='https://example.com/buy'),
            'contains a credential': lambda d: d['checkout'].update(url='https://buy.polar.sh/x?token=polar_oat_123'),
            'priceConfirmed must be true': lambda d: d['checkout'].update(priceConfirmed=False),
            'points to the App Store': lambda d: d['download'].update(url='https://apps.apple.com/app/cliptika.dmg'),
            'must look like 14.99': lambda d: d['checkout'].update(price='14,99'),
            'is required when it is marked available': lambda d: d['download'].update(url=''),
            'cannot be available before the download': lambda d: d['download'].update(available=False),
            'direct.architectures': lambda d: d.update(architectures=['x86_64']),
            'must be below the regular price': lambda d: d['checkout']['launchOffer'].update(price='19.99'),
            'launchOffer.days': lambda d: d['checkout']['launchOffer'].update(days=0),
            'launchOffer.start (the public launch date) must be set': lambda d: d['checkout']['launchOffer'].update(start=''),
            'must be the public launch instant in UTC': lambda d: d['checkout']['launchOffer'].update(start='4 Jan 2027'),
        }
        for expected, mutate in cases.items():
            rel = json.loads(json.dumps(base))
            mutate(rel['direct'])
            problems = ' '.join(dist.validate(rel))
            self.assertIn(expected, problems, expected)
        bad = json.loads(json.dumps(base))
        bad['direct']['download']['url'] = 'http://example.com/x.dmg'
        s = Site(bad)
        try:
            self.assertNotEqual(s.build.returncode, 0, 'the build refuses an invalid configuration')
            self.assertNotEqual(s.run('tools/release_check.py').returncode, 0)
        finally:
            s.close()

    def test_release_history_newest_first_withdrawn_hidden_localized(self):
        older = {'version': '0.8.9', 'status': 'public', 'date': '2026-11-02', 'minimumMacOS': '15.0', 'build': 1,
                 'architectures': ['arm64'], 'sha256': 'a' * 64, 'bytes': 10,
                 'url': 'https://github.com/example-owner/example-releases/releases/download/v0.8.9/Cliptika-0.8.9.dmg'}
        bad = dict(older, version='0.8.5', status='withdrawn', url=older['url'].replace('0.8.9', '0.8.5'))
        s = Site(launched(self.rel), strip_pending=True, history=[older, bad])
        try:
            self.assertEqual(s.build.returncode, 0, s.build.stdout)
            self.assertEqual(s.run('tools/release_check.py').returncode, 0, s.run('tools/release_check.py').stdout)
            audit = s.run('tests/check_analytics.py', str(s.root))
            self.assertEqual(audit.returncode, 0, audit.stdout + audit.stderr)
            en = s.page(LANGS[0], 'releases.html')
            self.assertLess(en.index('id="v0-9-0"'), en.index('id="v0-8-9"'), 'newest first')
            self.assertNotIn('0.8.5', en, 'a withdrawn version is suppressed')
            self.assertIn(f'href="{DMG}" data-umami-event="download_click" data-umami-event-placement="release-history"', en)
            self.assertIn(f'href="{older["url"]}" data-umami-event="download_previous_click" data-umami-event-placement="release-history"', en)
            self.assertIn('<span class="rh-badge">Latest</span>', en)
            self.assertIn('December 15, 2026', en)
            self.assertIn('Installing an older version', en, 'downgrade warning with more than one version')
            self.assertIn('<b>Test fixture:</b>', en)
            self.assertNotIn('alert(1)', en, 'release notes are sanitized, script bodies included')
            self.assertNotIn('onclick', en)
            self.assertNotIn('Cliptika 0.9</h2>', en, 'the notes title is dropped (the row has its own heading)')
            self.assertIn('macOS <bdi translate="no">15.0</bdi> or later', en)
            de, he = s.page(LANGS[1], 'releases.html'), s.page(LANGS[2], 'releases.html')
            self.assertIn('15. Dezember 2026', de)
            self.assertIn('Testdaten', de)
            self.assertIn('15 בדצמבר 2026', he)
            self.assertIn('נתוני בדיקה', he)
            self.assertIn('dir="rtl"', he)
            self.assertIn('href="releases.html">Alle Versionen →</a>', s.page(LANGS[1], 'download.html'))
            dl = s.page(LANGS[0], 'download.html')
            self.assertIn('<span data-sha>' + '0' * 63 + '1</span>', dl, 'the download page shows the SHA-256')
            self.assertIn('href="releases.html">All versions →</a>', dl)
        finally:
            s.close()

    def test_coming_soon_never_lists_a_version(self):
        s = Site(self.rel, stage=STAGE)   # imported and even marked public, but the site is not launched
        try:
            self.assertEqual(s.build.returncode, 0, s.build.stdout)
            self.assertEqual(s.run('tools/release_check.py').returncode, 0)
            for lang in LANGS:
                html = s.page(lang, 'releases.html')
                self.assertIn('class="rh-empty"', html)
                self.assertNotIn(DMG, html)
                self.assertNotIn('rh-item', html)
        finally:
            s.close()

    def test_import_checks_the_stage(self):
        s = Site(self.rel)
        try:
            def stage_with(mutate):
                d = Path(s.tmp.name) / 'stage'
                shutil.rmtree(d, ignore_errors=True)
                shutil.copytree(STAGE, d)
                mutate(d)
                return s.run('tools/release_import.py', '--stage', str(d))
            r = stage_with(lambda d: (d / 'updates' / 'appcast.xml').write_text((d / 'updates' / 'appcast.xml').read_text().replace('length="1234567"', 'length="1"')))
            self.assertIn('does not offer the same DMG', r.stdout + r.stderr)
            r = stage_with(lambda d: (d / 'updates' / 'Cliptika-0.9.0.ru.html').unlink())
            self.assertIn('missing localized release notes', r.stdout + r.stderr)
            r = stage_with(lambda d: None)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual((s.root / 'updates' / 'appcast.xml').read_bytes(), (STAGE / 'updates' / 'appcast.xml').read_bytes(), 'byte-for-byte')
            row = json.loads((s.root / 'releases.json').read_text())['releases'][0]
            self.assertEqual((row['version'], row['status'], row['date']), ('0.9.0', 'pending', '2026-12-15'))
            rel = json.loads((s.root / 'release.json').read_text())
            self.assertEqual((rel['mode'], rel['direct']['download']['url'], rel['direct']['download']['available']), ('coming-soon', DMG, False),
                             'import points release.json at the DMG but never launches')
            self.assertEqual(s.run('tools/release_import.py', '--set-status', '0.9.0', 'public').returncode, 0)
            def resigned(d):
                w = json.loads((d / 'website-release.json').read_text()); w['sha256'] = 'b' * 64
                (d / 'website-release.json').write_text(json.dumps(w))
            r = stage_with(resigned)
            self.assertIn('never replace a published release', r.stdout + r.stderr)
        finally:
            s.close()

    def test_launch_gate_needs_the_feed_and_the_history(self):
        s = Site(launched(self.rel), strip_pending=True)
        try:
            (s.root / 'updates' / 'appcast.xml').unlink()
            self.assertIn('updates/appcast.xml is missing', s.run('tools/release_check.py').stdout)
            h = json.loads((s.root / 'releases.json').read_text())
            h['releases'][0]['status'] = 'withdrawn'
            (s.root / 'releases.json').write_text(json.dumps(h))
            self.assertIn('no public release while the download is live', s.run('tools/release_check.py').stdout)
        finally:
            s.close()
        rel = launched(self.rel)
        problems = ' '.join(dist.validate_history(rel, {'releases': [dict(dist.SAMPLE_ROW, version='1.0.0', url=DMG.replace('0.9.0', '1.0.0'))]}))
        self.assertIn("is not release.json's version", problems)
        problems = ' '.join(dist.validate_history(rel, {'releases': [dict(dist.SAMPLE_ROW, url='https://example.com/x.dmg')]}))
        self.assertIn('url must be the https GitHub release asset', problems)

    def test_every_state_is_translated(self):
        """A switch to any state must never meet a missing translation (the build checks every variant)."""
        for frag in dist.variants(self.rel):
            frag = re.sub(r'<(p|pre|div)\b[^>]* translate="no"[^>]*>.*?</\1>', '', frag, flags=re.S)   # sample data, the same in every language
            for lang in LANGS[1:]:
                cat = json.loads((ROOT / 'i18n' / f'{lang["code"]}.json').read_text())['strings']
                for text in re.findall(r'>([^<>]*[A-Za-z][^<>]*)<', frag):
                    if text.strip() and text.strip() not in ('Cliptika',):
                        self.assertTrue(any(text.strip() in k for k in cat), (lang['code'], text))


if __name__ == '__main__':
    unittest.main(verbosity=2)
