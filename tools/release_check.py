#!/usr/bin/env python3
"""Release consistency check: the website shows exactly the version in release.json, and (with --app-store) that
version is the one publicly available in the Mac App Store.

  python3 tools/release_check.py              every page (en/de/he) shows release.json's label and no other version
  python3 tools/release_check.py --app-store  also asks Apple's public lookup API which version is live; fails when the
                                              app is not live yet or the live major.minor differs from release.json

The Pages workflow runs it with --app-store before every deploy when release.json says "requireLiveMatch": true, so a
website announcing a version that is not yet available cannot be published. No personal data is sent: only the public
bundle identifier and storefront.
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
problems = []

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

if '--app-store' in sys.argv:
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
print('PASS release check' if not problems else f'{len(problems)} problem(s)')
sys.exit(1 if problems else 0)
