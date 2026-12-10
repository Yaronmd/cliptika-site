#!/usr/bin/env python3
"""Safari (WebKit) QA of the coming-soon site and the launch preview through safaridriver. No third-party packages.

  python3 tests/safari_qa.py

Needs Safari's Settings › Developer › "Allow remote automation" (the owner's switch; this script never changes it).
Without it the script prints how to enable it and exits 2. It builds the launch preview, starts tools/serve-local.py
and safaridriver on free ports, and opens one automated Safari window (Safari's own WebDriver mode; it cannot touch
other windows or browsing data).

Per page × language, in the coming-soon site and the launch preview, at 1280 px and 600 px wide:
- lang/dir;
- no horizontal overflow;
- no download or checkout link before launch;
- the launch offer shows with the regular price hidden, then swaps when data-offer-ends passes (site.js);
- the language menu keeps the reader at the top (Task 2 regression).
"""
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / 'i18n' / 'languages.json').read_text())


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def call(base, method, path, body=None):
    req = urllib.request.Request(base + path, method=method, data=json.dumps(body or {}).encode() if method != 'GET' else None,
                                 headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b'{}').get('value')
    except urllib.error.HTTPError as e:
        return json.loads(e.read() or b'{}').get('value')


def main():
    subprocess.run([sys.executable, str(ROOT / 'tools' / 'preview_launch.py')], check=True, capture_output=True)
    web, wd = free_port(), free_port()
    server = subprocess.Popen([sys.executable, str(ROOT / 'tools' / 'serve-local.py'), str(web)], cwd=ROOT,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    driver = subprocess.Popen(['safaridriver', '-p', str(wd)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    fails, checks = [], 0
    try:
        base = f'http://127.0.0.1:{wd}'
        for _ in range(40):
            try:
                urllib.request.urlopen(base + '/status', timeout=1)
                break
            except OSError:
                time.sleep(0.25)
        sess = call(base, 'POST', '/session', {'capabilities': {'alwaysMatch': {'browserName': 'safari'}}})
        if not sess or 'sessionId' not in sess:
            print('SKIP Safari QA:', (sess or {}).get('message', 'no session'))
            print('Enable Safari › Settings › Developer › "Allow remote automation" (or run `safaridriver --enable` once, '
                  'which asks for an administrator password), then run this again.')
            return 2
        sid = f"/session/{sess['sessionId']}"
        js = lambda script: call(base, 'POST', sid + '/execute/sync', {'script': script, 'args': []})

        def expect(cond, msg):
            nonlocal checks
            checks += 1
            if not cond:
                fails.append(msg)
                print('FAIL', msg)
        site = f'http://localhost:{web}/'
        def forget_language():
            # The language switch test below stores an explicit choice (by design, English pages then redirect to it);
            # clear it so each round starts as a first visit.
            call(base, 'POST', sid + '/url', {'url': f'{site}download.html?lang=en'})
            js('try { localStorage.clear(); } catch (e) {} return true')

        for width in (1280, 600):
            forget_language()
            call(base, 'POST', sid + '/window/rect', {'width': width, 'height': 900})
            for mode, pre in (('coming-soon', ''), ('launch', '_preview/launch/')):
                for lang in CFG['languages']:
                    for page in CFG['pages']:
                        tag = f'{mode} {width}px {lang["code"]}/{page}'
                        call(base, 'POST', sid + '/url', {'url': f'{site}{pre}{lang["path"]}{page}'})
                        r = js("""const d = document.documentElement; return {lang: d.lang, dir: d.dir || 'ltr',
                          over: d.scrollWidth - innerWidth,
                          dl: document.querySelectorAll('[data-umami-event="download_click"]').length,
                          buy: document.querySelectorAll('[data-umami-event="buy_click"]').length,
                          offer: [...document.querySelectorAll('.plan-offer')].filter((e) => e.offsetParent).length,
                          regular: [...document.querySelectorAll('.plan-regular')].filter((e) => e.offsetParent).length}""")
                        expect(r['lang'] == lang['hreflang'] and r['dir'] == lang['dir'], f'{tag}: lang/dir {r}')
                        expect(r['over'] <= 1, f'{tag}: horizontal overflow {r["over"]}px')
                        if mode == 'coming-soon':
                            expect(r['dl'] == 0 and r['buy'] == 0, f'{tag}: no download/checkout before launch')
                        elif page in ('index.html', 'download.html'):
                            expect(r['offer'] == 1 and r['regular'] == 0, f'{tag}: launch offer shown, regular hidden {r}')
                            swapped = js("""document.querySelectorAll('[data-offer-ends]').forEach((e) => e.setAttribute('data-offer-ends', '2000-01-01T00:00:00Z'));
                              const own = document.querySelector('script[src*="site.js"]');
                              const s = document.createElement('script'); s.src = own.src.replace(/\\?.*$/, '') + '?swap=' + Date.now(); document.body.append(s);
                              return new Promise((res) => s.onload = () => res([...document.querySelectorAll('.plan-regular')].filter((e) => e.offsetParent).length))""")
                            expect(swapped == 1, f'{tag}: regular price after the offer ends ({swapped})')
            # language menu: switching keeps the reader at the top of the new page (Task 2)
            forget_language()
            call(base, 'POST', sid + '/url', {'url': f'{site}download.html'})
            found = js("""const a = document.querySelector('a[hreflang="de"], a[lang="de"]'); if (!a) return false;
                          setTimeout(() => a.click(), 0); return true""")
            y = -1
            for _ in range(20):   # the click navigates: read the new page in a fresh call, not in the old page's script
                time.sleep(0.25)
                r = js("return document.readyState === 'complete' && location.pathname.includes('/de/') ? scrollY : null")
                if isinstance(r, (int, float)):
                    y = r
                    break
            expect(found and y == 0, f'{width}px: language switch lands at the top of /de/download.html (scrollY {y})')
            forget_language()
        call(base, 'DELETE', sid)
    finally:
        driver.terminate()
        server.terminate()
    print(f'=== Safari QA: {checks - len(fails)} of {checks} checks passed ===')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
