"""The whole public launch, rehearsed in a throwaway git repository against a local stand-in for GitHub Pages.

  python3 tests/launch_sequence_test.py

Coming soon → import the app's release stage → checkout stays blocked until the price is confirmed and the Terms are
approved → direct launch with the exact launch instant → assemble (tools/assemble_site.py, as the Pages workflow does)
→ tools/verify_published.py while the edge still serves the previous deploy (exit 2, then 1 after the cache window)
and once it serves the new one (exit 0) → localized 404 → the offer-end rebuild → rollback by `git revert` → verify.

Uses the synthetic stage in tests/fixtures/release-stage (example URLs, fake signatures). Nothing leaves this machine:
the DMG and Polar checkout links are not requested (gate without --deploy, verify
with --no-external); the real repository is never touched.
"""
import functools
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from distribution_test import IGNORE, LANGS, LAUNCH, PAGES, ROOT, STAGE, launched  # noqa: E402

LIVE = {}   # the directory the stand-in edge currently serves


class Pages(http.server.SimpleHTTPRequestHandler):
    """GitHub Pages stand-in: serves LIVE['dir']; a missing address gets /404.html with status 404."""

    def __init__(self, *a, **k):
        super().__init__(*a, directory=LIVE['dir'], **k)

    def log_message(self, *a):
        pass

    def send_error(self, code, message=None, explain=None):
        page = Path(LIVE['dir']) / '404.html'
        if code != 404 or not page.exists():
            return super().send_error(code, message, explain)
        body = page.read_bytes()
        self.send_response(404)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class LaunchSequenceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self.root = t / 'site'
        shutil.copytree(ROOT, self.root, ignore=IGNORE)
        shutil.copytree(ROOT / 'assets', self.root / 'assets')   # the assembly needs the icons and social images
        shutil.copy2(ROOT / 'favicon.png', self.root / 'favicon.png')
        self.deploys = t / 'deploys'
        self.deploys.mkdir()
        self.git('init', '-q')
        self.commit('baseline', build=False)
        self.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Pages)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.base = f'http://127.0.0.1:{self.server.server_address[1]}/'
        self.today = '2026-12-20'

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    # ---- helpers
    def git(self, *args):
        r = subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', *args], cwd=self.root,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def run_tool(self, script, *args, **env):
        e = dict(os.environ, CLIPTIKA_BUILD_DATE=self.today, UMAMI_WEBSITE_ID='', UMAMI_SCRIPT_URL='', **env)
        return subprocess.run([sys.executable, str(self.root / script), *args], cwd=self.root, capture_output=True,
                              text=True, env=e)

    def ok(self, r):
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def commit(self, msg, build=True):
        if build:
            self.ok(self.run_tool('tools/i18n_build.py'))
        self.git('add', '-A')
        self.git('commit', '-qm', msg)

    def rel(self):
        return json.loads((self.root / 'release.json').read_text())

    def set_rel(self, rel):
        (self.root / 'release.json').write_text(json.dumps(rel, indent=2) + '\n')

    def deploy(self, name):
        """What the Pages workflow does: build for today, gate, assemble. Returns the assembled folder (not yet live).
        The gate runs without --deploy: the same checks minus the online DMG/checkout request (no network in tests)."""
        self.ok(self.run_tool('tools/i18n_build.py'))
        self.ok(self.run_tool('tools/release_check.py'))
        out = self.deploys / name
        self.ok(self.run_tool('tools/assemble_site.py', str(out)))
        return out

    def verify(self, *args):
        return self.run_tool('tools/verify_published.py', '--base', self.base, '--timeout', '0', '--interval', '0',
                             '--no-external', *args)

    def fetch(self, path):
        import urllib.error
        import urllib.request
        try:
            with urllib.request.urlopen(self.base + path) as r:
                return r.status, r.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()

    def approve_terms(self):
        """The owner's approval edit: draft notes and pending markers removed from terms.html (and the pages that cite it)."""
        for p in PAGES:
            f = self.root / p
            src = re.sub(r'<p class="legal-draft"[^>]*>.*?</p>\n?', '', f.read_text())
            src = re.sub(r'<p class="muted">Draft for owner review[^<]*</p>', '', src)
            f.write_text(re.sub(r' data-pending="[^"]*"', '', src))

    # ---- the rehearsal
    def test_launch_cache_offer_end_and_rollback(self):
        # 1. Coming soon is live and verified: no feed, no Terms, a localized 404
        LIVE['dir'] = str(self.deploy('0-coming-soon'))
        self.assertEqual(self.verify().returncode, 0, self.verify().stdout)
        self.assertEqual(self.fetch('updates/appcast.xml')[0], 404)
        self.assertEqual(self.fetch('terms.html')[0], 404)
        st, body = self.fetch('de/alte-seite.html')
        self.assertEqual(st, 404)
        self.assertIn('<section data-nf="de"', body)

        # 2. Import the app's stage (public) — checkout must stay blocked until price and Terms are signed off
        self.ok(self.run_tool('tools/release_import.py', '--stage', str(STAGE), '--public', '--date', '2027-01-04'))
        rel = launched(self.rel(), checkout=True, offer_start=LAUNCH)
        rel['legal']['termsApproved'] = False
        self.set_rel(rel)
        self.run_tool('tools/i18n_build.py')
        blocked = self.run_tool('tools/release_check.py')
        self.assertNotEqual(blocked.returncode, 0, 'checkout without approved Terms must not deploy')
        self.assertIn('termsApproved', blocked.stdout + blocked.stderr)
        rel['legal']['termsApproved'] = True
        rel['direct']['checkout']['priceConfirmed'] = False
        self.set_rel(rel)
        self.run_tool('tools/i18n_build.py')
        blocked = self.run_tool('tools/release_check.py')
        self.assertNotEqual(blocked.returncode, 0, 'checkout with an unconfirmed price must not deploy')

        # 3. Launch: price confirmed, Terms approved, exact launch instant; built the moment the owner merges
        rel['direct']['checkout']['priceConfirmed'] = True
        self.set_rel(rel)
        self.approve_terms()
        self.today = LAUNCH
        self.commit('launch 0.8.0')
        launch_commit = self.git('rev-parse', 'HEAD').strip()
        new = self.deploy('1-launch')
        self.assertIn('data-offer-ends="2027-02-03T15:30:00Z"', (new / 'download.html').read_text())
        self.assertTrue((new / 'updates' / 'appcast.xml').exists() and (new / 'terms.html').exists())
        # Release History is generated from the imported release; What's New stays the hand-written page
        for code in ('', 'he/'):
            self.assertIn('id="v0-8-0"', (new / code / 'releases.html').read_text())
            wn = (new / code / 'whats-new.html').read_text()
            self.assertNotIn('dist:release-history', wn)
            self.assertEqual(re.sub(r'<!-- dist:.*?<!-- /dist:[^>]*-->', '', wn, flags=re.S),
                             re.sub(r'<!-- dist:.*?<!-- /dist:[^>]*-->', '', (self.deploys / '0-coming-soon' / code / 'whats-new.html').read_text(), flags=re.S),
                             "launching changes only What's New's generated blocks, never its editorial copy")

        # 4. The edge still serves coming soon: "not current yet" inside the window, a failure after it
        r = self.verify('--cache-window', '600')
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn('NOT CURRENT YET', r.stdout)
        self.assertEqual(self.verify('--cache-window', '0').returncode, 1)
        # … then the edge refreshes: every page, the feed and the now-approved Terms are current
        LIVE['dir'] = str(new)
        r = self.verify()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn('offer active', r.stdout)
        self.assertEqual(self.fetch('he/terms.html')[0], 200)
        st, body = self.fetch('ru/nope.html')
        self.assertEqual((st, '<section data-nf="ru"' in body), (404, True))

        # 5. Offer end: the scheduled run at 00:07 UTC after the end instant rebuilds with the regular price only
        self.today = '2027-02-04T00:07:00Z'
        sys.path.insert(0, str(self.root / 'tools'))
        import distribution as d
        when = d.parse_instant(self.today)
        self.assertTrue(d.offer_boundary_recent(self.rel(), now=when))
        ended = self.deploy('2-offer-ended')
        dl = (ended / 'download.html').read_text()
        self.assertNotIn('data-offer-ends', dl)
        self.assertIn('19.99', dl)
        LIVE['dir'] = str(ended)
        self.assertEqual(self.verify().returncode, 0)
        self.assertFalse(d.offer_boundary_recent(self.rel(), now=d.parse_instant('2027-02-07T00:07:00Z')),
                         'later scheduled runs deploy nothing')

        # 6. Rollback: revert the launch commit → coming soon again (no feed, no checkout, Terms back to draft)
        self.git('checkout', '--', '.')   # the scheduled rebuild ran in CI and committed nothing
        self.git('revert', '--no-edit', launch_commit)
        back = self.deploy('3-rollback')
        self.assertEqual(self.rel()['mode'], 'coming-soon')
        self.assertFalse((back / 'updates').exists() or (back / 'terms.html').exists())
        r = self.verify('--cache-window', '600')
        self.assertEqual(r.returncode, 2, 'the edge still has the launched site for up to 10 minutes')
        LIVE['dir'] = str(back)
        r = self.verify()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(self.fetch('updates/appcast.xml')[0], 404)


if __name__ == '__main__':
    unittest.main()
