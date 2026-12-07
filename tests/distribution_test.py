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
DMG = 'https://github.com/example-owner/example-releases/releases/download/v0.8.0/Cliptika-0.8.0.dmg'
CHECKOUT = 'https://buy.polar.sh/polar_cl_EXAMPLE'
NOTES = 'https://github.com/example-owner/example-releases/releases/tag/v0.8.0'
IGNORE = shutil.ignore_patterns('.git', 'marketing', 'qa', 'node_modules', '*.png', '*.jpg', '*.mp4', 'assets')


def launched(rel, checkout=True):
    rel = json.loads(json.dumps(rel))
    rel['mode'] = 'direct'
    d = rel['direct']
    d['download'].update(available=True, url=DMG, releaseNotesUrl=NOTES)
    d['checkout'].update(priceConfirmed=True, available=checkout, url=CHECKOUT if checkout else '')
    for k in d['verified']:
        if not k.startswith('_'):
            d['verified'][k] = True
    return rel


class Site:
    """A temporary copy of the website built with a given release.json."""

    def __init__(self, rel, strip_pending=False):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / 'site'
        shutil.copytree(ROOT, self.root, ignore=IGNORE)
        (self.root / 'release.json').write_text(json.dumps(rel, indent=2))
        if strip_pending:   # what the owner does once the license steps and privacy text are verified
            for p in PAGES:
                f = self.root / p
                f.write_text(re.sub(r' data-pending="[^"]*"', '', f.read_text()))
        self.build = self.run('tools/i18n_build.py')

    def run(self, script, *args):
        return subprocess.run([sys.executable, str(self.root / script), *args], cwd=self.root, capture_output=True, text=True)

    def page(self, lang, page):
        return (self.root / lang['path'] / page).read_text()

    def close(self):
        self.tmp.cleanup()


class DistributionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rel = dist.load()

    def test_repository_config_is_valid_and_coming_soon(self):
        self.assertEqual(dist.validate(self.rel), [])
        self.assertEqual(self.rel['mode'], 'coming-soon', 'launch is the owner\'s switch, not a default')
        self.assertEqual(dist.state(self.rel), {'download': 'soon', 'checkout': 'none'})
        self.assertFalse(self.rel['direct']['download']['available'] or self.rel['direct']['checkout']['available'])
        self.assertEqual(self.rel['direct']['download']['url'], '', 'no invented download URL')
        self.assertEqual(self.rel['direct']['checkout']['url'], '', 'no invented checkout URL')
        self.assertEqual(self.rel['direct']['checkout']['price'], '14.99')

    def test_repository_pages_match_config(self):
        for script in ('tools/release_check.py', 'tests/check_analytics.py'):
            r = subprocess.run([sys.executable, str(ROOT / script)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, script + '\n' + r.stdout + r.stderr)
        for lang in LANGS:
            for page in PAGES:
                html = (ROOT / lang['path'] / page).read_text()
                self.assertIn('class="download is-soon"', html, f'{lang["code"]}/{page}')
                self.assertNotRegex(html, r'\.dmg"|href="https://[^"]*polar\.sh|data-umami-event=|apps\.apple\.com', f'{lang["code"]}/{page}')
                self.assertNotIn('$14.99', html, 'price is shown only after the owner confirms it')

    def test_coming_soon_ignores_urls_until_launch(self):
        rel = json.loads(json.dumps(self.rel))
        rel['direct']['download'].update(available=True, url=DMG)
        rel['direct']['checkout'].update(available=True, url=CHECKOUT, priceConfirmed=True)
        s = Site(rel)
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
            buy = {'en': 'Get Lifetime Pro', 'de': 'Lifetime Pro kaufen', 'he': 'לרכישת Pro לכל החיים',
                   'es': 'Obtener Pro de por vida', 'ru': 'Купить бессрочную Pro'}
            for lang in LANGS:
                for page in PAGES:
                    html = s.page(lang, page)
                    self.assertNotIn('is-soon', html, f'{lang["code"]}/{page}')
                    self.assertRegex(html, r'<a class="download" href="' + re.escape(DMG) + r'" data-umami-event="download_click" '
                                     r'data-umami-event-placement="navigation"', f'{lang["code"]}/{page} header')
                home = s.page(lang, 'index.html')
                self.assertIn(cta[lang['code']], home)
                self.assertIn(f'href="{CHECKOUT}" data-umami-event="buy_click" data-umami-event-placement="pricing">{buy[lang["code"]]}</a>', home)
                self.assertIn('<span data-price>$14.99</span>', home)
                self.assertIn('<span data-version>0.8.0</span>', home)
                self.assertIn('<span data-macos>15.2</span>', home)
                ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', home, re.S).group(1))
                self.assertEqual(ld['downloadUrl'], DMG)
                self.assertEqual([o['price'] for o in ld['offers']], ['0', '14.99'])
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
                self.assertIn('<span data-price>$14.99</span>', home, 'the confirmed price is shown before checkout opens')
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

    def test_every_state_is_translated(self):
        """A switch to any state must never meet a missing translation (the build checks every variant)."""
        for frag in dist.variants(self.rel):
            for lang in LANGS[1:]:
                cat = json.loads((ROOT / 'i18n' / f'{lang["code"]}.json').read_text())['strings']
                for text in re.findall(r'>([^<>]*[A-Za-z][^<>]*)<', frag):
                    if text.strip() and text.strip() not in ('Cliptika',):
                        self.assertTrue(any(text.strip() in k for k in cat), (lang['code'], text))


if __name__ == '__main__':
    unittest.main(verbosity=2)
