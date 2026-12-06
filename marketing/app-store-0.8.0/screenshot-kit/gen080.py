#!/usr/bin/env python3
"""Cliptika 0.8.0 App Store screenshots: 10 frames x 5 locales, 2880x1800.

Rules (see ../SCREENSHOT_PRODUCTION_0.8.0.md):
  * App UI comes ONLY from genuine captures of the app (captures/<lang>/<slot>.png). No mock UI is drawn here.
    A frame whose capture is missing is NOT rendered (reported as pending), never faked.
  * Every caption and pillar line is a website string, translated from the reviewed site catalogs (i18n/<lang>.json),
    so the listing says exactly what the site says in each language. No new marketing copy is introduced here.
  * Frame 10 (toolkit) is a vector composition of the site's four pillars. No frame mentions pricing (0.7 review).

Usage: python3 gen080.py --captures DIR --out DIR [--lang en,de] [--slots 01,10]
Renders with Playwright's chromium headless shell (no browser profile, nothing on screen).
"""
import hashlib
import argparse, glob, html, json, os, re, shutil, subprocess, sys

KIT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.abspath(os.path.join(KIT, '..', '..', '..'))
LANGS = ['en', 'de', 'he', 'es', 'ru']

def catalog(lang):
    if lang == 'en': return {}
    return json.load(open(os.path.join(SITE, 'i18n', f'{lang}.json')))['strings']

def T(lang, key):
    """Site string in `lang`; the release number is filled the way the site's i18n.js does."""
    if lang == 'en': s = key
    else:
        cat = catalog(lang)
        if key not in cat: sys.exit(f'missing site translation [{lang}]: {key}')
        s = cat[key]
    return s.replace('<span data-release></span>', '0.8')

PILLAR = {'capture': '#5aa9f0', 'organize': '#63d27f', 'transform': '#9b99ff', 'create': '#f2a24c', 'brand': '#b9b4ff'}

# slot: (pillar, eyebrow key, headline key, sub key, layout)
FRAMES = {
 '01': ('brand',     'Productivity Toolkit for Mac', 'Make more of <span>what you copy.</span>',
        'Capture, organize, transform and create with powerful everyday tools, right on your Mac.', 'panel'),
 '02': ('create',    'Instant Chart', 'Copy a table. Paste a chart.',
        'A copied table becomes a chart. Pick a type and colors, then paste it as an image or save it.', 'wide'),
 '03': ('create',    'Create', 'Instant Flow',
        'Copied steps become a flow diagram. Choose its direction, then paste it or save it.', 'wide'),
 '04': ('create',    'Create', 'Quick Visuals',
        'Edit the data in a table, choose a chart type and colors, and see every change at once.', 'wide'),
 '05': ('transform', 'Smart Paste', 'Paste the link, not the tracking.',
        'Clean a link, fix text or format copied JSON before you paste it.', 'panel'),
 '06': ('transform', 'Transform', 'Cliptika Lens',
        'Press ⌥A to insert the date, a UUID or a recent clip at the cursor.', 'panel'),
 '07': ('capture',   'Capture', 'Capture Stack',
        'Several screenshots, one paste. Collect them as you go, put them in order, then copy one combined image or each one separately.', 'wide'),
 '08': ('capture',   'Capture', 'It starts with your clipboard.',
        'Keep a searchable history of what you copy, and collect screenshots as you go.', 'wide'),
 '09': ('organize',  'Organize Folder', 'See where your files will go.',
        'Preview every move, organize your files in one click, and undo when you need to.', 'wide'),
 '10': ('brand',     'Productivity Toolkit for Mac', 'Make more of <span>what you copy.</span>',
        None, 'pillars'),
}
# Frame 10 (toolkit): the site's four pillars. No pricing anywhere in the App Store frames (0.7 review feedback,
# 2026-12-06): the Free/Pro comparison stays on the website.
# Genuine captures that must not ship: they show pricing or upsell UI (0.7 review feedback) or do not match the caption.
# A rejected capture is reported like a missing one and never edited or cropped. Remove an entry only after recapture.
# Captures held back because they show pricing/upsell UI (0.7 review feedback). Each entry is tied to the exact rejected
# file (SHA-256 prefix): a genuine recapture (owner decision 2026-12-06: Pro mode) has a different hash and renders
# automatically; the rejected file itself can never render.
REJECTED = {
    'en/07': ('be89ac29e71ba474', 'Capture Stack full banner: "Cliptika Free supports up to 3 … Upgrade to Pro"'),
    'he/07': ('466af29361886b0a', 'Capture Stack full banner (Free limit, Upgrade to Pro)'),
    'ru/07': ('a7f82b3defe9b7cc', 'Capture Stack full banner (Free limit, Upgrade to Pro)'),
    'en/04': ('dc86a76006528bc9', 'Editor shows "Get Pro…"'), 'de/04': ('5814f2e931e88cc3', 'Editor shows "Get Pro…"'),
    'he/04': ('8b2234505b1d06e1', 'Editor shows "Get Pro…"'), 'es/04': ('40f248fcfc59720c', 'Editor shows "Get Pro…"'),
    'ru/04': ('c74e95583c924519', 'Editor shows "Get Pro…"'),
    'es/09': ('a3a5570830b34727', 'Organize Folder "3 free uses left" badge'),
    'ru/09': ('576709866f2d354f', 'Organize Folder "3 free uses left" badge'),
    'es/01': ('79ed1e7a62b4fec2', 'Quick Actions Pro lock badge on Extract Text (Free-plan tier marker)'),
    'ru/01': ('32575a9aec222119', 'Quick Actions Pro lock badge on Extract Text (Free-plan tier marker)'),
}
PILLARS = [
    ('capture', 'Capture', 'Keep a searchable history of what you copy, and collect screenshots as you go.',
     '<path d="M4 8V6a2 2 0 0 1 2-2h2M16 4h2a2 2 0 0 1 2 2v2M20 16v2a2 2 0 0 1-2 2h-2M8 20H6a2 2 0 0 1-2-2v-2"/><circle cx="12" cy="12" r="3.2"/>'),
    ('organize', 'Organize', 'Pin clips you reuse, group them in Collections, and tidy a folder of files in one step.',
     '<path d="M3.5 7.5a2 2 0 0 1 2-2h4l2 2h7a2 2 0 0 1 2 2v7.5a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/><path d="M8 13h8"/>'),
    ('transform', 'Transform', 'Clean a link, fix text or format copied JSON before you paste it.',
     '<path d="M4 7h11M12 4l3 3-3 3M20 17H9M12 14l-3 3 3 3"/>'),
    ('create', 'Create', 'Turn a copied table into a chart and a list of steps into a flow diagram.',
     '<path d="M5 19V11M10 19V6M15 19v-5M20 19V9M3.5 19.5h17"/>'),
]

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1440px;height:900px;overflow:hidden;background:#06061a}
body{font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display","SF Pro Text",system-ui,sans-serif;-webkit-font-smoothing:antialiased;color:#fff}
.stage{position:relative;width:1440px;height:900px;overflow:hidden;
  background:radial-gradient(900px 640px at 100% 0%,#1f2a8a 0%,transparent 62%),radial-gradient(860px 620px at 92% 100%,#3a1f7a 0%,transparent 64%),
  radial-gradient(700px 520px at 0% 100%,#101040 0%,transparent 70%),linear-gradient(160deg,#04040f 0%,#0a0a26 55%,#120d33 100%)}
.orbit{position:absolute;inset:0;width:100%;height:100%;opacity:.55}
.brand{position:absolute;top:58px;inset-inline-start:72px;display:flex;align-items:center;gap:12px;font-size:19px;font-weight:650;letter-spacing:-.01em;color:rgba(255,255,255,.86)}
.brand img{width:34px;height:34px;border-radius:8px}
.copy{position:absolute;inset-inline-start:72px;top:50%;transform:translateY(-50%);width:520px}
.rule{width:44px;height:4px;border-radius:2px;background:var(--pc);margin-bottom:22px}
.eyebrow{font-size:17px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--pc);margin-bottom:22px}
[dir=rtl] .eyebrow{letter-spacing:0}
h1{font-size:66px;line-height:1.02;letter-spacing:-.035em;font-weight:760;color:#fff;text-wrap:balance}
h1 span{color:#c6c1ff}
h1 .nw{white-space:nowrap;color:#fff}
h1 .nw:last-of-type{color:#c6c1ff}
[dir=rtl] h1{letter-spacing:0;line-height:1.12}
.sub{margin-top:26px;font-size:24px;line-height:1.38;color:rgba(232,230,255,.80);letter-spacing:-.005em;text-wrap:pretty}
.sub kbd{font:600 .82em ui-monospace,SFMono-Regular,Menlo,monospace;padding:1px 8px;border:1px solid rgba(255,255,255,.3);border-bottom-width:3px;border-radius:8px;background:rgba(255,255,255,.08);unicode-bidi:isolate;direction:ltr;display:inline-block}
.shot{position:absolute;display:flex;align-items:center;justify-content:center}
.shot img{display:block;max-width:100%;max-height:100%;
  filter:drop-shadow(0 0 1px rgba(255,255,255,.22)) drop-shadow(0 40px 60px rgba(0,0,0,.6)) drop-shadow(0 16px 30px rgba(10,8,40,.5))}
.panel .shot{inset-inline-end:90px;top:110px;bottom:110px;width:640px}
.wide .copy{width:450px}
.wide .shot{inset-inline-end:64px;top:96px;bottom:96px;width:820px}
.wide h1{font-size:58px}
/* Toolkit (frame 10) */
.pillars .copy{top:120px;transform:none;width:auto;inset-inline-end:72px}
.pillars .rule,.pillars .eyebrow{margin-bottom:16px}
.pillars h1{font-size:64px}
.cards{position:absolute;inset-inline:72px;top:360px;bottom:96px;display:grid;grid-template-columns:repeat(4,1fr);gap:24px}
.card{display:flex;flex-direction:column;gap:18px;border-radius:26px;padding:34px 30px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-top:3px solid var(--pc)}
.card svg{width:46px;height:46px;fill:none;stroke:var(--pc);stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.card h2{font-size:34px;font-weight:740;letter-spacing:-.02em;color:#fff}
.card p{font-size:22px;line-height:1.36;color:rgba(236,234,255,.86)}
[dir=rtl] .card h2{letter-spacing:0}
"""

ORBIT = """<svg class="orbit" viewBox="0 0 1440 900" aria-hidden="true" fill="none" stroke="rgba(170,165,255,.16)" stroke-width="1.2">
<ellipse cx="1180" cy="470" rx="720" ry="420" transform="rotate(-18 1180 470)"/>
<ellipse cx="1180" cy="470" rx="560" ry="330" transform="rotate(-18 1180 470)" stroke="rgba(170,165,255,.11)"/>
<ellipse cx="1180" cy="470" rx="900" ry="560" transform="rotate(-18 1180 470)" stroke="rgba(120,140,255,.10)"/>
<path d="M-40 900 C 420 640, 980 520, 1480 560" stroke="rgba(140,130,255,.28)" stroke-width="1.6"/></svg>"""

def page(lang, slot, capture):
    pillar, eb, hk, sk, layout = FRAMES[slot]
    d = 'rtl' if lang == 'he' else 'ltr'
    h = T(lang, hk)
    if slot in ('03', '04', '06', '07'):   # feature-name headlines stay as the app shows them
        h = html.escape(T(lang, hk))
    body = [ORBIT, f'<div class="brand"><img src="file://{KIT}/icon.png" alt="">Cliptika</div>',
            f'<div class="copy" style="--pc:{PILLAR[pillar]}"><div class="rule"></div><div class="eyebrow">{T(lang, eb)}</div><h1>{h}</h1>']
    if sk: body.append(f'<p class="sub">{T(lang, sk).replace("⌥A", "<kbd>⌥A</kbd>")}</p>')
    body.append('</div>')
    if layout == 'pillars':
        cards = ''.join(f'<section class="card" style="--pc:{PILLAR[k]}"><svg viewBox="0 0 24 24" aria-hidden="true">{svg}</svg>'
                        f'<h2>{T(lang, t)}</h2><p>{T(lang, b)}</p></section>' for k, t, b, svg in PILLARS)
        body.append(f'<div class="cards">{cards}</div>')
    else:
        body.append(f'<div class="shot"><img src="file://{capture}" alt=""></div>')
    return (f'<!doctype html><html lang="{lang}" dir="{d}"><meta charset="utf-8"><style>{CSS}</style>'
            f'<body><div class="stage {layout}">{"".join(body)}</div></body></html>')

def headless_shell():
    c = sorted(glob.glob(os.path.expanduser('~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell')))
    if not c: sys.exit('chromium headless shell not found (Playwright cache)')
    return c[-1]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--captures', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--lang', default=','.join(LANGS)); ap.add_argument('--slots', default=','.join(FRAMES))
    a = ap.parse_args()
    work = os.path.join(a.out, '.html'); os.makedirs(work, exist_ok=True)
    prof = os.path.join(work, '.profile')
    shell = headless_shell(); done, pending, rejected = [], [], []
    for lang in a.lang.split(','):
        os.makedirs(os.path.join(a.out, lang), exist_ok=True)
        for slot in a.slots.split(','):
            cap = os.path.join(a.captures, lang, f'{slot}.png')
            if FRAMES[slot][4] != 'pillars' and not os.path.exists(cap):
                pending.append(f'{lang}/{slot}'); continue
            if f'{lang}/{slot}' in REJECTED and hashlib.sha256(open(cap,'rb').read()).hexdigest().startswith(REJECTED[f'{lang}/{slot}'][0]):
                rejected.append(f'{lang}/{slot}')
                stale = os.path.join(a.out, lang, f'{slot}.png')
                if os.path.exists(stale): os.remove(stale)   # never leave an earlier render of a rejected capture behind
                continue
            hp = os.path.join(work, f'{lang}-{slot}.html'); open(hp, 'w').write(page(lang, slot, cap))
            png = os.path.join(a.out, lang, f'{slot}.png')
            subprocess.run([shell, '--headless', '--disable-gpu', '--hide-scrollbars', f'--user-data-dir={prof}',
                            '--force-device-scale-factor=2', '--window-size=1440,900', '--virtual-time-budget=3000',
                            f'--screenshot={png}', 'file://' + hp], check=True, capture_output=True)
            done.append(f'{lang}/{slot}')
    sheet = os.path.join(work, 'contact.html'); cells = ''
    for lang in LANGS:
        for slot in FRAMES:
            png = os.path.join(a.out, lang, f'{slot}.png')
            cells += (f'<div class="c"><img src="file://{png}"><b>{lang} {slot}</b></div>' if os.path.exists(png)
                      else f'<div class="c p"><span>{lang} {slot}<br>{"rejected: recapture" if f"{lang}/{slot}" in REJECTED else "pending genuine capture"}</span></div>')
    open(sheet, 'w').write('<!doctype html><meta charset=utf-8><style>body{margin:0;background:#111;font:14px system-ui;color:#ddd;'
        'display:grid;grid-template-columns:repeat(10,288px);gap:8px;padding:8px}.c{position:relative;height:180px}.c img{width:288px;height:180px;display:block}'
        '.c b{position:absolute;left:6px;bottom:4px;background:#0009;padding:1px 6px;border-radius:4px}.p{border:1px dashed #555;display:grid;place-items:center;text-align:center;color:#888}</style>' + cells)
    subprocess.run([shell, '--headless', '--disable-gpu', '--hide-scrollbars', f'--user-data-dir={prof}', '--window-size=2968,960',
                    '--virtual-time-budget=3000', f'--screenshot={os.path.join(a.out, "contact-sheet.png")}', 'file://' + sheet], check=True, capture_output=True)
    shutil.rmtree(prof, ignore_errors=True)
    print(f'rendered {len(done)}: {" ".join(done)}')
    print(f'pending capture {len(pending)}: {" ".join(pending)}')
    print(f'rejected (recapture) {len(rejected)}: ' + '; '.join(f'{r}: {REJECTED[r][1]}' for r in rejected))

if __name__ == '__main__':
    main()
