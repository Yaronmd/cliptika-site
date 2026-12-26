#!/usr/bin/env python3
"""Local review builds of the coming-soon site for a release scenario. Never deployed; release.json is never changed.

  python3 tools/preview_release.py [--features compare,playground,finderCsv]   → _preview/0.9/       (default: all three)
  python3 tools/preview_release.py --features none                             → _preview/0.9-base/  (nothing gated is on)

Copies this site into _preview/ (gitignored) at release.json's version, switches on the given release features and confirms the price so the launch-price line is visible, then builds every language.
Mode stays "coming-soon", so every CTA is the inert one. Served by tools/serve-local.py at /_preview/<name>/.
Feature gates: Compare and the Finder CSV entry need FG-2 acceptance, Playground needs FG-3 acceptance, before any of
them is switched on in release.json for real.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALL = ['compare', 'playground', 'finderCsv']
feats = sys.argv[sys.argv.index('--features') + 1].split(',') if '--features' in sys.argv else ALL
feats = [] if feats == ['none'] else feats
label = json.loads((ROOT / 'release.json').read_text())['label']
name = label if feats else label + '-base'
OUT = ROOT / '_preview' / name
if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(ROOT, OUT, ignore=shutil.ignore_patterns('.git', '.github', '_preview', 'marketing', 'qa', 'tests', '*.md'))
rel = json.loads((OUT / 'release.json').read_text())
rel['features'] = {k: True for k in feats if k}
rel['direct']['checkout']['priceConfirmed'] = True   # review only: show the price line ("Available at launch")
(OUT / 'release.json').write_text(json.dumps(rel, indent=2))
r = subprocess.run([sys.executable, str(OUT / 'tools' / 'i18n_build.py')], cwd=OUT, capture_output=True, text=True)
if r.returncode:
    sys.exit(r.stdout + r.stderr)
print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else '')
print(f'Preview built: _preview/{name}/  features: {sorted(rel["features"]) or "none"}')
