#!/usr/bin/env python3
"""Cliptika 0.8.0 App Store screenshots: 10 frames x 5 locales, 2880x1800.

Rules (see ../SCREENSHOT_PRODUCTION_0.8.0.md):
  * App UI comes ONLY from genuine captures of the app (captures/<lang>/<slot>.png). No mock UI is drawn here.
    A frame whose capture is missing is NOT rendered (reported as pending), never faked.
  * Every caption and Free/Pro line is a website string, translated from the reviewed site catalogs (i18n/<lang>.json),
    so the listing says exactly what the site says in each language. No new marketing copy is introduced here.
  * Frame 10 (Free/Pro) is a vector composition of the site's reviewed lists; limits match the code at qv-rc-0.8.0-c.

Usage: python3 gen080.py --captures DIR --out DIR [--lang en,de] [--slots 01,10]
Renders with Playwright's chromium headless shell (no browser profile, nothing on screen).
"""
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
        'Press <kbd>⌥A</kbd> to insert the date, a UUID or a recent clip at the cursor.', 'panel'),
 '07': ('capture',   'Capture', 'Capture Stack',
        'Several screenshots, one paste. Collect them as you go, put them in order, then copy one combined image or each one separately.', 'wide'),
 '08': ('capture',   'Capture', 'It starts with your clipboard.',
        'Keep a searchable history of what you copy, and collect screenshots as you go.', 'wide'),
 '09': ('organize',  'Organize Folder', 'See where your files will go.',
        'Preview every move, organize your files in one click, and undo when you need to.', 'wide'),
 '10': ('brand',     'Free and Pro', 'Free for <span class="nw">everyday use.</span> <span class="nw">Pro, paid once.</span>',
        None, 'plans'),
}
FREE = ['Searchable clipboard history', 'Unlimited Selection and Full Screen screenshots', 'Pins and Collections',
        'Smart Paste for links, lists and letter case', 'Capture Stacks of up to 3 screenshots',
        'Quick Visuals charts and flows, saved as PNG', 'Templates, Clipboard to File and Organize Folder basics']
PRO = ['Extract Text, JSON and image actions', 'Translate', 'Unlimited Pins and Collections', 'Capture Stacks of up to 10 screenshots',
       'Every Quick Visuals chart type, larger visuals, PDF and SVG', 'Unlimited Templates and Organize Folder',
       'Try Extract Text, Translate, JSON and image actions 3 times free']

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
.shot img{display:block;max-width:100%;max-height:100%;border-radius:18px;
  box-shadow:0 0 0 1px rgba(255,255,255,.14),0 50px 120px -20px rgba(0,0,0,.75),0 20px 50px rgba(10,8,40,.55)}
.panel .shot{inset-inline-end:90px;top:110px;bottom:110px;width:640px}
.wide .copy{width:450px}
.wide .shot{inset-inline-end:64px;top:96px;bottom:96px;width:820px}
.wide h1{font-size:58px}
/* Free / Pro */
.plans .copy{top:104px;transform:none;width:auto;inset-inline-end:72px}
.plans .rule,.plans .eyebrow{margin-bottom:16px}
.plans h1{font-size:54px}
.cards{position:absolute;inset-inline:72px;top:338px;bottom:70px;display:grid;grid-template-columns:1fr 1fr;gap:28px}
.card{border-radius:26px;padding:34px 38px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);backdrop-filter:blur(10px)}
.card.pro{background:linear-gradient(160deg,rgba(124,118,255,.22),rgba(124,118,255,.08));border-color:rgba(185,180,255,.45)}
.card h2{font-size:32px;font-weight:720;letter-spacing:-.02em;display:flex;align-items:center;gap:12px}
.card h2 .mp-tag{font-size:14px;font-weight:750;letter-spacing:.1em;text-transform:uppercase;padding:5px 11px;border-radius:999px;background:rgba(185,180,255,.2);color:#d9d6ff}
[dir=rtl] .card h2 .mp-tag{letter-spacing:0}
.card .lead{margin-top:6px;font-size:20px;font-weight:600;color:#d9d6ff}
.card ul{list-style:none;margin-top:20px;display:grid;gap:13px}
.card li{position:relative;padding-inline-start:34px;font-size:21px;line-height:1.32;color:rgba(240,239,255,.9)}
.card li::before{content:"";position:absolute;inset-inline-start:2px;top:.28em;width:20px;height:20px;border-radius:6px;background:rgba(255,255,255,.12)}
.card li::after{content:"";position:absolute;inset-inline-start:8px;top:.42em;width:6px;height:10px;border:solid #fff;border-width:0 2.5px 2.5px 0;transform:rotate(45deg)}
.card.pro li::before{background:#6f69ff}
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
    if sk: body.append(f'<p class="sub">{T(lang, sk)}</p>')
    body.append('</div>')
    if layout == 'plans':
        free = ''.join(f'<li>{T(lang, k)}</li>' for k in FREE); pro = ''.join(f'<li>{T(lang, k)}</li>' for k in PRO)
        body.append(f'<div class="cards"><section class="card"><h2>{T(lang, "Free forever")}</h2><ul>{free}</ul></section>'
                    f'<section class="card pro"><h2>{T(lang, "Cliptika Pro <span class=\"mp-tag\">Lifetime</span>")}</h2>'
                    f'<p class="lead">{T(lang, "One purchase, no subscription.")}</p><ul>{pro}</ul></section></div>')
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
    shell = headless_shell(); done, pending = [], []
    for lang in a.lang.split(','):
        os.makedirs(os.path.join(a.out, lang), exist_ok=True)
        for slot in a.slots.split(','):
            cap = os.path.join(a.captures, lang, f'{slot}.png')
            if FRAMES[slot][4] != 'plans' and not os.path.exists(cap):
                pending.append(f'{lang}/{slot}'); continue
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
                      else f'<div class="c p"><span>{lang} {slot}<br>pending genuine capture</span></div>')
    open(sheet, 'w').write('<!doctype html><meta charset=utf-8><style>body{margin:0;background:#111;font:14px system-ui;color:#ddd;'
        'display:grid;grid-template-columns:repeat(10,288px);gap:8px;padding:8px}.c{position:relative;height:180px}.c img{width:288px;height:180px;display:block}'
        '.c b{position:absolute;left:6px;bottom:4px;background:#0009;padding:1px 6px;border-radius:4px}.p{border:1px dashed #555;display:grid;place-items:center;text-align:center;color:#888}</style>' + cells)
    subprocess.run([shell, '--headless', '--disable-gpu', '--hide-scrollbars', f'--user-data-dir={prof}', '--window-size=2968,960',
                    '--virtual-time-budget=3000', f'--screenshot={os.path.join(a.out, "contact-sheet.png")}', 'file://' + sheet], check=True, capture_output=True)
    shutil.rmtree(prof, ignore_errors=True)
    print(f'rendered {len(done)}: {" ".join(done)}')
    print(f'pending capture {len(pending)}: {" ".join(pending)}')

if __name__ == '__main__':
    main()
