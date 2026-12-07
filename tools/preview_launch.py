#!/usr/bin/env python3
"""Local preview of the launched (direct) website, for review before the owner flips release.json. Never deployed.

  python3 tools/preview_launch.py [--no-checkout]

Builds a copy of this site into _preview/launch/ (gitignored) with release.json switched to "direct", the price confirmed
and every launch verification marked, using placeholder URLs on the reserved .invalid domain: the buttons look and track
exactly as at launch, but a click can never reach a real download or checkout. The copy is served by the normal local
server at /_preview/launch/ (python3 tools/serve-local.py 4880 → http://localhost:4880/_preview/launch/).
data-pending notes stay visible, so unverified copy is easy to spot. The build reports the placeholder URLs as invalid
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
rel = json.loads((ROOT / 'release.json').read_text())
rel['mode'] = 'direct'
d = rel['direct']
d['download'].update(available=True, url='https://downloads.example.invalid/Cliptika-' + rel['version'] + '.dmg')
d['checkout'].update(priceConfirmed=True)
if '--no-checkout' not in sys.argv:
    d['checkout'].update(available=True, url='https://checkout.example.invalid/cliptika-lifetime-pro')
for k in d['verified']:
    if not k.startswith('_'):
        d['verified'][k] = True
(OUT / 'release.json').write_text(json.dumps(rel, indent=2))
r = subprocess.run([sys.executable, str(OUT / 'tools' / 'i18n_build.py')], cwd=OUT, capture_output=True, text=True)
print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr)
print(f'Preview built: {OUT.relative_to(ROOT)}/  →  http://localhost:4880/_preview/launch/')
