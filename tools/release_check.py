#!/usr/bin/env python3
"""Release consistency check: the website shows exactly the version in release.json, and (with --app-store) that
version is the one publicly available in the Mac App Store.

  python3 tools/release_check.py              every page (en/de/he) shows release.json's label and no other version
  python3 tools/release_check.py --app-store  also asks Apple's public lookup API which version is live; fails when the
                                              app is not live yet or the live major.minor differs from release.json
  python3 tools/release_check.py --deploy     the gate the Pages workflow runs before every deploy; depends on
                                              release.json "mode":
                                                "coming-soon"  offline: no page (en/de/he) or script links to the App
                                                               Store or says the app is available; every header CTA
                                                               is the inert "Coming soon" one. No network needed.
                                                "live"         the --app-store check (when "requireLiveMatch"), plus
                                                               no "Coming soon" CTA left anywhere.

So a website that claims availability before the app is public cannot be published, and a live site cannot keep saying
"Coming soon". No personal data is sent: only the public bundle identifier and storefront.
"""
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REL = json.loads((ROOT / 'release.json').read_text())
CFG = json.loads((ROOT / 'i18n' / 'languages.json').read_text())
label = REL['label']
mode = REL.get('mode', 'live')
problems = []
if mode not in ('coming-soon', 'live'):
    problems.append(f'release.json: mode must be "coming-soon" or "live", not {mode!r}')

if not REL['version'].startswith(label + '.') and REL['version'] != label:
    problems.append(f"release.json: version {REL['version']} does not start with label {label}")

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

# Phrases that announce availability. Kept to unambiguous claims; "Coming soon to the Mac App Store" is allowed.
AVAILABLE = re.compile(r'(?i)download on the mac app store|available (?:now|on the mac app store|in the mac app store)|'
                       r'disponible (?:ya|ahora)|desc[aá]rga(?:lo|la) ahora|уже доступн[ао]|скачать сейчас|'
                       r'download (?:now|cliptika)|get (?:it|cliptika) (?:now|on)|buy now|jetzt (?:verfügbar|laden|herunterladen)|'
                       r'(?:im|aus dem) mac app store laden|זמינה? עכשיו|הורידו עכשיו|להורדה ב')
STORE_LINK = re.compile(r'(?:apps|itunes)\.apple\.com|macappstore:', re.I)


def page_sources():
    for lang in CFG['languages']:
        for page in CFG['pages']:
            p = ROOT / lang['path'] / page
            yield p, p.read_text()
    for name in CFG['scripts'] + [f'i18n/{lang["code"]}.js' for lang in CFG['languages'] if lang['code'] != CFG['default']]:
        p = ROOT / name
        if p.exists():
            yield p, p.read_text()


if mode == 'coming-soon':
    for path, src in page_sources():
        rel = path.relative_to(ROOT)
        if STORE_LINK.search(src):
            problems.append(f'{rel}: links to the App Store while release.json mode is coming-soon')
        text = re.sub(r'<!--.*?-->', '', src, flags=re.S)
        for m in AVAILABLE.finditer(text):
            problems.append(f'{rel}: "{m.group(0)}" claims availability while release.json mode is coming-soon')
        if path.suffix == '.html':
            ctas = re.findall(r'<(?:a|span)\b[^>]*class="download\b[^"]*"', src)
            if not ctas:
                problems.append(f'{rel}: no header CTA found')
            for c in ctas:
                if 'is-soon' not in c or c.startswith('<a'):
                    problems.append(f'{rel}: header CTA is not the inert "Coming soon" one: {c[:80]}')
elif '--deploy' in sys.argv:
    for path, src in page_sources():
        if 'is-soon' in src:
            problems.append(f'{path.relative_to(ROOT)}: still shows a "Coming soon" CTA while release.json mode is live')

if '--app-store' in sys.argv or ('--deploy' in sys.argv and mode == 'live' and REL['appStore'].get('requireLiveMatch')):
    store = REL['appStore']
    q = urllib.parse.urlencode({'bundleId': store['bundleId'], 'country': store.get('country', 'us'), 'entity': 'macSoftware'})
    try:
        with urllib.request.urlopen(f'https://itunes.apple.com/lookup?{q}', timeout=20) as r:
            data = json.load(r)
    except Exception as e:  # network failure must not let an unverified site deploy
        problems.append(f'App Store lookup failed: {e}')
        data = None
    if data is not None:
        results = data.get('results') or []
        if not results:
            problems.append(f"App Store: {store['bundleId']} is not publicly available yet; the site announces {label}")
        else:
            live = results[0].get('version', '')
            print(f'App Store live version: {live}')
            if not (live == label or live.startswith(label + '.')):
                problems.append(f'App Store has {live}; the site announces {label} (update release.json and What\'s New)')

for p in problems:
    print('FAIL', p)
print(f'PASS release check (mode: {mode})' if not problems else f'{len(problems)} problem(s)')
sys.exit(1 if problems else 0)
