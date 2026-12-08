"""tools/verify_published.py against a local stand-in for GitHub Pages (no network).

  python3 tests/verify_published_test.py

The stand-in serves the files the Pages workflow would publish from this checkout (the draft Terms dropped) and can
play a CDN edge that keeps serving an old copy of a file to plain requests (no query string) for a while, the way
GitHub Pages' 10-minute max-age behaves after a deploy.
"""
import functools
import http.server
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / 'i18n' / 'languages.json').read_text())
STALE = {}   # path -> (old bytes, monotonic time until which plain requests get them)


class Edge(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        path = self.path.lstrip('/')
        if '?' not in path and path in STALE and time.monotonic() < STALE[path][1]:
            body = STALE[path][0]
            self.send_response(200)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Age', '120')
            self.send_header('Cache-Control', 'max-age=600')
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()


class VerifyPublishedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        site = cls.site = Path(cls.tmp.name)
        for lang in CFG['languages']:
            for page in CFG['pages']:
                if page == 'terms.html':
                    continue   # what the Pages workflow does while legal.termsApproved is false
                (site / lang['path']).mkdir(parents=True, exist_ok=True)
                shutil.copy(ROOT / lang['path'] / page, site / lang['path'] / page)
        for f in ('sitemap.xml', 'robots.txt', 'site.css', 'site.js'):
            shutil.copy(ROOT / f, site / f)
        cls.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Edge, directory=str(site)))
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f'http://127.0.0.1:{cls.server.server_address[1]}/'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.tmp.cleanup()

    def run_check(self, timeout, window=600, interval='0.5'):
        return subprocess.run([sys.executable, str(ROOT / 'tools' / 'verify_published.py'), '--base', self.base,
                               '--timeout', str(timeout), '--interval', interval, '--cache-window', str(window),
                               '--no-external'],
                              capture_output=True, text=True)

    def tearDown(self):
        STALE.clear()

    def test_current_deploy_passes(self):
        r = self.run_check(0)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn('PASS all', r.stdout)

    def test_waits_for_a_stale_edge_copy(self):
        STALE['download.html'] = (b'<html>old</html>', time.monotonic() + 1.5)
        r = self.run_check(10)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn('1 not current yet', r.stdout)

    def test_reports_caches_still_stale_at_timeout(self):
        STALE['he/index.html'] = (b'<html>old</html>', time.monotonic() + 60)
        r = self.run_check(1)
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn('FAIL he/index.html: differs', r.stdout)
        self.assertIn('Age 120', r.stdout)
        self.assertIn('NOT CURRENT YET', r.stdout)

    def test_origin_mismatch_and_published_draft_fail(self):
        f = self.site / 'index.html'
        orig = f.read_bytes()
        f.write_bytes(orig + b'<!-- other commit -->')
        (self.site / 'terms.html').write_text('draft')
        try:
            r = self.run_check(1, window=1)   # still different once the cache window has passed
        finally:
            f.write_bytes(orig)
            (self.site / 'terms.html').unlink()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn('FAIL index.html: differs', r.stdout)
        self.assertIn('FAIL terms.html: HTTP 200 (want 404)', r.stdout)
        self.assertIn('NOT PUBLISHED', r.stdout)


if __name__ == '__main__':
    unittest.main()
