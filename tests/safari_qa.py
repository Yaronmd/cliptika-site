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
- home feature cards: whole card links to its localized feature page, chips stay clickable; real click + Enter (1280/600/400 px).
- v4 demos: tests/visual/text-overlap-audit.js runs in WebKit through every step of every demo sample, 0.9-base and 0.9 previews,
  every language, 1280 and 400 px.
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
        call(base, 'POST', sid + '/timeouts', {'script': 120000})   # the demo audit steps through every sample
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
        # Home feature cards: the whole card is a link to its feature page (in its own language); the feature chips stay
        # separately clickable. Hit-testing at 25 points per card, then one real pointer click and one Enter key per language.
        cards = ['capture-stack.html', 'organize-folder.html', 'smart-paste.html', 'quick-visuals.html']
        for width in (1280, 600, 400):
            forget_language()
            call(base, 'POST', sid + '/window/rect', {'width': width, 'height': 900})
            for lang in CFG['languages']:
                tag = f'cards {width}px {lang["code"]}'
                call(base, 'POST', sid + '/url', {'url': f'{site}{lang["path"]}index.html?lang={lang["code"]}'})
                r = js("""document.documentElement.style.scrollBehavior = 'auto'; const out = {n: 0, bad: [], pills: 0, dest: []};
                  document.querySelectorAll('.pillar').forEach((c, i) => {
                    c.scrollIntoView({block: 'center'}); const b = c.getBoundingClientRect();
                    const main = c.querySelector('.pillar-link'); out.dest.push(main && new URL(main.href).pathname);
                    for (const x of [.06, .3, .5, .7, .94]) for (const y of [.08, .3, .5, .7, .94]) {
                      out.n++; const e = document.elementFromPoint(b.left + b.width * x, b.top + b.height * y); const a = e && e.closest('a');
                      if (!a || !(a === main || a.closest('.pillar ul'))) out.bad.push(i + '@' + x + ',' + y); }
                    c.querySelectorAll('ul a').forEach((p) => { if (!p.offsetParent) return; out.pills++; const q = p.getBoundingClientRect();
                      const e = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2); if (!e || e.closest('a') !== p) out.bad.push('pill ' + p.getAttribute('href')); });
                  }); out.w = innerWidth; return out""")
                expect(not r['bad'] and r['n'] == 100, f'{tag}: whole card clickable, chips on top (w {r["w"]}, misses {r["bad"][:5]})')
                expect(r['dest'] == [f'/{lang["path"]}{c}' for c in cards], f'{tag}: localized destinations {r["dest"]}')
                # real pointer click on the description text of the last card
                pt = js("""const p = document.querySelectorAll('.pillar')[3].querySelector('p'); p.scrollIntoView({block: 'center'});
                  const b = p.getBoundingClientRect(); return [Math.round(b.left + b.width / 2), Math.round(b.top + b.height / 2)]""")
                call(base, 'POST', sid + '/actions', {'actions': [{'type': 'pointer', 'id': 'm', 'parameters': {'pointerType': 'mouse'},
                    'actions': [{'type': 'pointerMove', 'origin': 'viewport', 'x': pt[0], 'y': pt[1]}, {'type': 'pointerDown', 'button': 0},
                                {'type': 'pointerUp', 'button': 0}]}]})
                call(base, 'DELETE', sid + '/actions')
                path = ''
                for _ in range(20):
                    time.sleep(0.25)
                    path = js("return document.readyState === 'complete' ? location.pathname : ''")
                    if path and path.endswith(cards[3]):
                        break
                expect(path == f'/{lang["path"]}{cards[3]}', f'{tag}: click on card text opens {path}')
                # keyboard: Enter on the focused card link
                call(base, 'POST', sid + '/url', {'url': f'{site}{lang["path"]}index.html?lang={lang["code"]}'})
                js("document.querySelectorAll('.pillar-link')[1].focus(); return true")
                call(base, 'POST', sid + '/actions', {'actions': [{'type': 'key', 'id': 'k', 'actions': [
                    {'type': 'keyDown', 'value': ''}, {'type': 'keyUp', 'value': ''}]}]})
                call(base, 'DELETE', sid + '/actions')
                for _ in range(20):
                    time.sleep(0.25)
                    path = js("return document.readyState === 'complete' ? location.pathname : ''")
                    if path and path.endswith(cards[1]):
                        break
                expect(path == f'/{lang["path"]}{cards[1]}', f'{tag}: Enter on focused card opens {path}')
        # v4 demos in WebKit itself: every step of every demo sample (tests/visual/text-overlap-audit.js), in both
        # release previews, all languages, desktop and phone widths. Safari is where the Compare strip overlap was found.
        for rel in ('0.9-base', '0.9'):
            subprocess.run([sys.executable, str(ROOT / 'tools' / 'preview_release.py'), rel], check=True, capture_output=True)
            for width in (1280, 400):
                forget_language()
                call(base, 'POST', sid + '/window/rect', {'width': width, 'height': 900})
                for lang in CFG['languages']:
                    for page in ('index.html', 'smart-paste.html', 'lens.html'):
                        tag = f'demos {rel} {width}px {lang["code"]}/{page}'
                        call(base, 'POST', sid + '/url', {'url': f'{site}_preview/{rel}/{lang["path"]}{page}?lang={lang["code"]}'})
                        time.sleep(0.4)
                        r = call(base, 'POST', sid + '/execute/async', {'args': [], 'script': """const done = arguments[arguments.length - 1];
                          import('/tests/visual/text-overlap-audit.js?' + Date.now()).then(() => textOverlapAudit())
                            .then((f) => done({f: f.slice(0, 6), n: [...(window.__cliptikaDemos || []), window.__cliptikaExploreDemo, window.__cliptikaLensPage]
                              .filter((d) => d && d.root.getBoundingClientRect().height).length}), (e) => done({err: String(e)}));"""})
                        r = r if isinstance(r, dict) else {'err': r}
                        expect(not r.get('err') and r.get('n', 0) > 0 and not r.get('f'), f'{tag}: demo text never overlaps or spills {r}')
        forget_language()
        call(base, 'DELETE', sid)
    finally:
        driver.terminate()
        server.terminate()
    print(f'=== Safari QA: {checks - len(fails)} of {checks} checks passed ===')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
