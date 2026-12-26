#!/usr/bin/env python3
"""Local preview of the launched (direct) website, for review before the owner flips release.json. Never deployed.

  python3 tools/preview_launch.py [--no-checkout] [--offer-start YYYY-MM-DDTHH:MM:SSZ] [--stage <stage>/publish/website]

Builds a copy of this site into _preview/launch/ (gitignored) with release.json switched to "direct", the price confirmed
and every launch verification marked, using placeholder URLs on the reserved .invalid domain: the buttons look and track
exactly as at launch, but a click can never reach a real download or checkout. The copy is served by the normal local
server at /_preview/launch/ (python3 tools/serve-local.py 4880 → http://localhost:4880/_preview/launch/).
Release History, the SHA-256 and the release notes come from a release stage imported with tools/release_import.py:
tests/fixtures/release-stage (synthetic) by default, or the app's real stage with --stage, whose notes are shown but whose
DMG link is replaced by the placeholder too. data-pending notes stay visible, so unverified copy is easy to spot. The build reports the placeholder URLs as invalid
(they are not GitHub or Polar links); that is expected here and is exactly what the real deploy gate would refuse.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '_preview' / 'launch'
SKIP = shutil.ignore_patterns('.git', '.github', '_preview', 'marketing', 'qa', 'tests', '*.md')

if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(ROOT, OUT, ignore=SKIP)
stage = Path(sys.argv[sys.argv.index('--stage') + 1]) if '--stage' in sys.argv else ROOT / 'tests' / 'fixtures' / 'release-stage'
imp = subprocess.run([sys.executable, str(OUT / 'tools' / 'release_import.py'), '--stage', str(stage.resolve()), '--public'],
                     cwd=OUT, capture_output=True, text=True)
if imp.returncode:
    sys.exit(imp.stdout + imp.stderr)
rel = json.loads((OUT / 'release.json').read_text())
rel['mode'] = 'direct'
d = rel['direct']
d['download'].update(available=True, url='https://downloads.example.invalid/Cliptika-' + rel['version'] + '.dmg')
d['checkout'].update(priceConfirmed=True, regularPriceConfirmed=True)   # a full launch: #2a decided (preview only)
if '--no-checkout' not in sys.argv:
    d['checkout'].update(available=True, url='https://checkout.example.invalid/cliptika-lifetime-pro')
    # as at launch: the 30-day launch offer starts now (UTC); --offer-start 2027-01-04T15:00:00Z previews another instant
    i = sys.argv.index('--offer-start') + 1 if '--offer-start' in sys.argv else 0
    d['checkout']['launchOffer']['start'] = sys.argv[i] if i else __import__('datetime').datetime.now(__import__('datetime').timezone.utc).strftime('%Y-%m-%dT%H:%M:00Z')
rel.setdefault('legal', {})['termsApproved'] = True   # preview the Terms footer link and refund line (draft text kept)
for k in d['verified']:
    if not k.startswith('_'):
        d['verified'][k] = True
(OUT / 'release.json').write_text(json.dumps(rel, indent=2))
hist = json.loads((OUT / 'releases.json').read_text())
for r in hist['releases']:
    r['url'] = d['download']['url'] if r['version'] == rel['version'] else r['url'].replace('github.com', 'downloads.example.invalid')
(OUT / 'releases.json').write_text(json.dumps(hist, indent=2))
r = subprocess.run([sys.executable, str(OUT / 'tools' / 'i18n_build.py')], cwd=OUT, capture_output=True, text=True)
print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr)
print(f'Preview built: {OUT.relative_to(ROOT)}/  →  http://localhost:4880/_preview/launch/')
