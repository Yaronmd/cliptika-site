#!/usr/bin/env python3
"""Verify a GitHub Pages deploy reached visitors: read-only GETs, nothing is changed, bought or published.

  python3 tools/verify_published.py                       check https://cliptika.app against this commit
  python3 tools/verify_published.py --base http://localhost:4872/ --timeout 0    (tests: against the local server)
  options: --timeout SECONDS (default 900)  --interval SECONDS (default 30)  --cache-window SECONDS (default 660)
           --no-external (skip the DMG/checkout links)

Why it polls: GitHub Pages sends `Cache-Control: max-age=600`, and its CDN edge ignores query strings (measured
2026-12-08: a unique ?verify= query was answered from the same cached object, Age 11 s), so nothing outside GitHub can
force a fresh copy. For up to 10 minutes after a deploy, browsers, the edge and Sparkle can still receive the previous
copy of a page or of updates/appcast.xml. The owner accepted that window (no CDN or extra infrastructure).

So the script fetches each published file exactly as a visitor or Sparkle does and compares the bytes with this
checkout, repeating until every file matches or the timeout passes. Start it once the Pages workflow run is green.

  exit 0  every file is current for visitors
  exit 2  some files still differ, but less than --cache-window has passed since the start: caches may still hold the
          previous deploy; run it again (or let it poll: the default timeout of 15 minutes covers the window)
  exit 1  a file still differs after the cache window (the deploy failed, is incomplete, or this checkout is not what
          was deployed), or the DMG/checkout link check failed

Files checked are exactly those the Pages workflow publishes from this checkout: every page in every language, the
sitemap, robots.txt, site.css/site.js, and, in direct mode, updates/appcast.xml and the release notes byte for byte
(their EdDSA signatures cover those bytes). The draft Terms must answer 404 until the owner approves them. In direct
mode it also checks that the DMG and the Polar checkout page answer (GET of the page only; nothing is bought).

Run it after every deploy and before announcing anything; for an app release, run the app's own
Tools/release-direct.sh verify-published --stage afterwards (see LAUNCH_READINESS.md › Publication order).
"""
import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import distribution as dist  # noqa: E402

UA = 'cliptika-publish-check/1.0'


def get(url, method='GET'):
    req = urllib.request.Request(url, method=method, headers={'User-Agent': UA, 'Accept-Encoding': 'identity'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, (r.read() if method == 'GET' else b''), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, b'', dict(e.headers or {})
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return 0, str(e).encode(), {}


def expected(rel):
    """(path, local bytes or None for 'must be 404') for every file this checkout publishes."""
    cfg = json.loads((ROOT / 'i18n' / 'languages.json').read_text())
    out = []
    for lang in cfg['languages']:
        for page in cfg['pages']:
            path = lang['path'] + page
            if page == 'terms.html' and not dist.terms_approved(rel):
                out.append((path, None))
            else:
                out.append((path, (ROOT / path).read_bytes()))
    for f in ('sitemap.xml', 'robots.txt', 'site.css', 'site.js'):
        out.append((f, (ROOT / f).read_bytes()))
    if rel.get('mode') == 'direct':
        out.append(('updates/appcast.xml', (ROOT / 'updates' / 'appcast.xml').read_bytes()))
        for f in sorted((ROOT / 'updates').glob('*.html')):
            out.append((f'updates/{f.name}', f.read_bytes()))
    else:
        out.append(('updates/appcast.xml', None))   # no feed before launch
    return out


def check(base, path, want):
    st, body, h = get(base + path)
    if want is None:
        return st == 404, f'HTTP {st} (want 404)'
    if st != 200:
        return False, f'HTTP {st}'
    if body == want:
        return True, 'current'
    return False, (f'differs (sha256 {hashlib.sha256(body).hexdigest()[:12]} vs local {hashlib.sha256(want).hexdigest()[:12]}'
                   f'; Age {h.get("Age", "-")}, {h.get("Cache-Control", "no Cache-Control")})')


def external(rel):
    st = dist.state(rel)
    d = rel.get('direct') or {}
    links = []
    if st['download'] == 'live':
        links.append(('DMG', d['download']['url']))
    if st['checkout'] == 'live':
        links.append(('checkout page', d['checkout']['url']))
        if d['checkout'].get('portalUrl'):
            links.append(('customer portal', d['checkout']['portalUrl']))
    problems = []
    for name, url in links:
        code, _, _ = get(url, 'HEAD' if name == 'DMG' else 'GET')
        print(f'  {"ok  " if 200 <= code < 400 else "FAIL"} {name}: HTTP {code}  {url}')
        if not 200 <= code < 400:
            problems.append(name)
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='https://cliptika.app/')
    ap.add_argument('--timeout', type=float, default=900)
    ap.add_argument('--interval', type=float, default=30)
    ap.add_argument('--cache-window', type=float, default=660)
    ap.add_argument('--no-external', action='store_true')
    a = ap.parse_args()
    base = a.base if a.base.endswith('/') else a.base + '/'
    rel = dist.load()
    files = expected(rel)
    print(f'Checking {len(files)} files at {base} (mode {rel["mode"]}, offer {dist.state(rel)["offer"]}); '
          f'GitHub Pages caches up to 10 minutes, polling for up to {int(a.timeout)} s.')
    t0 = time.monotonic()
    pending, stale = dict(files), {}
    while True:
        for path, want in list(pending.items()):
            ok, why = check(base, path, want)
            if ok:
                del pending[path]
                stale.pop(path, None)
            else:
                stale[path] = why
        if not pending or time.monotonic() - t0 >= a.timeout:
            break
        print(f'  … {len(pending)} not current yet; next check in {int(a.interval)} s')
        time.sleep(a.interval)
    for path, why in sorted(stale.items()):
        print(f'  FAIL {path}: {why}')
    problems = [] if a.no_external else external(rel)
    in_window = time.monotonic() - t0 < a.cache_window
    if stale and in_window and not problems:
        print(f'NOT CURRENT YET: {len(stale)} file(s) still differ within the {int(a.cache_window)} s cache window; '
              'caches may still hold the previous deploy. Run again.')
        return 2
    if stale or problems:
        print('NOT PUBLISHED: ' + (f'{len(stale)} file(s) still differ after the cache window' if stale else '')
              + (' and ' if stale and problems else '') + (f'{", ".join(problems)} failed' if problems else ''))
        return 1
    print(f'PASS all {len(files)} files are current for visitors at {base}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
