#!/usr/bin/env python3
"""Release consistency check and deploy gate for Cliptika Direct.

  python3 tools/release_check.py            every page (all languages) shows release.json's version, the configuration
                                            is valid, and the pages match the configured state (offline)
  python3 tools/release_check.py --online   also requests the configured DMG and checkout URLs (direct mode only)
  python3 tools/release_check.py --deploy   the gate the Pages workflow runs before every deploy; depends on
                                            release.json "mode":
                                              "coming-soon"  offline: no page or script links to a download, a checkout
                                                             or the App Store, or claims the app is available; every
                                                             header CTA is the inert "Coming soon" one.
                                              "direct"       the download is marked available with a .dmg URL, every
                                                             launch verification in direct.verified is true, every page
                                                             offers the download, no "Coming soon" CTA or data-pending
                                                             note is left, and (--online, implied) the DMG and checkout
                                                             URLs answer.

So a website that offers a download before the owner publishes the release cannot be deployed, and a launched site
cannot keep saying "Coming soon". No personal data is sent: only requests to the two URLs in release.json.
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import distribution as dist  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
REL = dist.load()
CFG = json.loads((ROOT / 'i18n' / 'languages.json').read_text())
label = REL['label']
mode = REL.get('mode')
st = dist.state(REL)
deploy = '--deploy' in sys.argv
HIST = dist.load_history()
problems = list(dist.validate(REL)) + dist.validate_history(REL, HIST)

for lang in CFG['languages']:
    for page in CFG['pages']:
        path = ROOT / lang['path'] / page
        src = path.read_text()
        for v in re.findall(r'<span data-release>([^<]*)</span>', src):
            if v != label:
                problems.append(f'{path.relative_to(ROOT)}: shows version {v}, release.json says {label}')
        visible = re.sub(r'<span data-release>[^<]*</span>', '', src)
        visible = re.sub(r'<script\b.*?</script>|<!--.*?-->', '', visible, flags=re.S)
        for m in re.finditer(r'(?:New in|Neu in|חדש ב-⁠?|Cliptika) (\d+\.\d+)\b', visible):
            if m.group(1) != label:
                problems.append(f'{path.relative_to(ROOT)}: "{m.group(0)}" does not match release.json ({label})')

# Phrases that announce availability. Kept to unambiguous claims.
AVAILABLE = re.compile(r'(?i)download on the mac app store|available (?:now|on the mac app store|in the mac app store)|'
                       r'disponible (?:ya|ahora)|desc[aá]rga(?:lo|la) ahora|уже доступн[ао]|скачать сейчас|'
                       r'download (?:now|cliptika)|get (?:it|cliptika) (?:now|on)|buy now|jetzt (?:verfügbar|laden|herunterladen)|'
                       r'(?:im|aus dem) mac app store laden|זמינה? עכשיו|הורידו עכשיו|להורדה ב')
STORE_LINK = re.compile(r'(?:apps|itunes)\.apple\.com|macappstore:', re.I)
STORE_TEXT = re.compile(r'(?i)mac app store|app store\b|storekit')
DOWNLOAD_LINK = re.compile(r'href="[^"]+\.dmg"|data-umami-event="download_click"', re.I)
CHECKOUT_LINK = re.compile(r'href="https://[^"]*polar\.sh[^"]*"|data-umami-event="buy_click"', re.I)


def page_sources():
    for lang in CFG['languages']:
        for page in CFG['pages']:
            p = ROOT / lang['path'] / page
            yield p, p.read_text()
    for name in CFG['scripts'] + [f'i18n/{lang["code"]}.js' for lang in CFG['languages'] if lang['code'] != CFG['default']]:
        p = ROOT / name
        if p.exists():
            yield p, p.read_text()


def header_ctas(src):
    head = src.split('<main', 1)[0]
    return re.findall(r'<(?:a|span)\b[^>]*class="download\b[^"]*"[^>]*>', head)


for path, src in page_sources():
    rel = path.relative_to(ROOT)
    text = re.sub(r'<!--.*?-->', '', src, flags=re.S)
    if REL.get('appStore', {}).get('paused', True):
        if STORE_LINK.search(src):
            problems.append(f'{rel}: links to the App Store while the App Store Edition is paused')
        for m in STORE_TEXT.finditer(re.sub(r'<script type="application/ld\+json">.*?</script>', '', text, flags=re.S)):
            problems.append(f'{rel}: mentions "{m.group(0)}" while the App Store Edition is paused')
            break
    if st['download'] == 'soon':
        if DOWNLOAD_LINK.search(src):
            problems.append(f'{rel}: offers a download while the download is not live (release.json)')
        for m in AVAILABLE.finditer(text):
            problems.append(f'{rel}: "{m.group(0)}" claims availability while the download is not live')
    if st['checkout'] != 'live' and CHECKOUT_LINK.search(src):
        problems.append(f'{rel}: links to checkout while checkout is not live (release.json)')
    if path.suffix == '.html':
        ctas = header_ctas(src)
        if not ctas:
            problems.append(f'{rel}: no header CTA found')
        for c in ctas:
            soon = 'is-soon' in c and c.startswith('<span')
            if st['download'] == 'soon' and not soon:
                problems.append(f'{rel}: header CTA is not the inert "Coming soon" one: {c[:80]}')
            if st['download'] == 'live' and (soon or 'download_click' not in c):
                problems.append(f'{rel}: header CTA is not the download link: {c[:80]}')
        if st['download'] == 'live' and 'is-soon' in src:
            problems.append(f'{rel}: still shows a "Coming soon" CTA while the download is live')

# Terms of Service (with the refund policy): a draft until the owner approves it (release.json legal.termsApproved).
for lang in CFG['languages']:
    for page in CFG['pages']:
        src = (ROOT / lang['path'] / page).read_text()
        if page == 'terms.html':
            if dist.terms_approved(REL) and re.search(r'data-pending|class="legal-draft"|name="robots" content="noindex"|Draft for owner review', src):
                problems.append(f'{lang["path"]}terms.html: legal.termsApproved is true but the page still has draft notes '
                                '(data-pending, the draft banner or noindex)')
        elif not dist.terms_approved(REL) and 'href="terms.html' in src:
            problems.append(f'{lang["path"]}{page}: links to the draft Terms (legal.termsApproved is false)')
if not dist.terms_approved(REL) and 'terms.html' in (ROOT / 'sitemap.xml').read_text():
    problems.append('sitemap.xml lists the draft Terms')

if mode == 'direct':
    d = REL['direct']
    if st['download'] != 'live':
        problems.append('release.json: mode is direct but the download is not available with a URL')
    for k, v in d.get('verified', {}).items():
        if not k.startswith('_') and v is not True:
            problems.append(f'release.json: direct.verified.{k} must be true before launch')
    for lang in CFG['languages']:
        for page in CFG['pages']:
            if page == 'terms.html' and not dist.terms_approved(REL):
                continue   # the draft is not deployed (the Pages workflow drops it); checked below once approved
            src = (ROOT / lang['path'] / page).read_text()
            if 'data-pending' in src:
                problems.append(f'{lang["path"]}{page}: still has a data-pending note (unverified copy) in direct mode')

if mode == 'direct':
    # The signed Sparkle feed and notes ship in the same deploy as the download (app handoff §4), copied byte-for-byte.
    appcast = ROOT / 'updates' / 'appcast.xml'
    if not appcast.exists():
        problems.append('updates/appcast.xml is missing: import the release stage with tools/release_import.py')
    else:
        feed = appcast.read_text()
        if f'<sparkle:shortVersionString>{REL["version"]}</sparkle:shortVersionString>' not in feed:
            problems.append(f'updates/appcast.xml does not offer {REL["version"]}')
        if f'url="{REL["direct"]["download"].get("url")}"' not in feed:
            problems.append('updates/appcast.xml offers a different DMG URL than release.json')
    for r in dist.public_releases(HIST):
        for lang in CFG['languages']:
            f = ROOT / 'updates' / (dist.notes_stem(r) + ('' if lang['code'] == 'en' else '.' + lang['code']) + '.html')
            if not f.exists():
                problems.append(f'{f.relative_to(ROOT)} is missing (release notes for {r["version"]})')
elif (ROOT / 'updates').exists() and deploy:
    print('NOTE updates/ exists but mode is coming-soon: the workflow does not deploy it (no feed before launch)')

if mode == 'direct' and ('--online' in sys.argv or deploy):
    d = REL['direct']
    urls = [d['download'].get('url')] + ([d['checkout']['url']] if st['checkout'] == 'live' else [])
    for url in filter(None, urls):
        try:
            req = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'cliptika-site-release-check'})
            with urllib.request.urlopen(req, timeout=20) as r:
                print(f'{r.status} {url}')
        except Exception as e:  # an unverified link must not deploy
            problems.append(f'{url} did not answer: {e}')

for p in problems:
    print('FAIL', p)
print(f'PASS release check (mode: {mode}; download: {st["download"]}; checkout: {st["checkout"]})' if not problems
      else f'{len(problems)} problem(s)')
sys.exit(1 if problems else 0)
