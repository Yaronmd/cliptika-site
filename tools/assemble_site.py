#!/usr/bin/env python3
"""Assemble the public website into a folder, exactly as the GitHub Pages workflow publishes it.

  python3 tools/assemble_site.py [OUT]          default OUT: _site (must not exist yet)

Run after tools/i18n_build.py and tools/release_check.py --deploy (the workflow does both first). Environment:
UMAMI_WEBSITE_ID / UMAMI_SCRIPT_URL (repository variables; empty means analytics stays off).

Publishes only the website files (README.md, *.md notes, tests/, tools/ and .github/ stay out). The Sparkle feed and
signed release notes are copied byte for byte and only in direct mode. The Terms of Service are left out until
release.json legal.termsApproved is true. Used by .github/workflows/pages.yml and by tests/launch_sequence_test.py.
"""
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import distribution as dist  # noqa: E402

FILES = '''index.html 404.html privacy.html terms.html support.html download.html releases.html smart-paste.html lens.html
capture-stack.html organize-folder.html quick-visuals.html whats-new.html style.css site.css showcase.css organize.css
whats-new.css qv.css script.js site.js showcase.js organize.js whats-new.js home-organize.js qv.js i18n.js i18n.css
analytics.js analytics-config.js favicon.png robots.txt sitemap.xml .nojekyll'''.split()
LANGS = ['de', 'he', 'es', 'ru']
CATALOGS = ['i18n/de.js', 'i18n/he.js', 'i18n/es.js', 'i18n/ru.js']
UUID = r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}'


def fail(msg):
    sys.exit(f'assemble_site: {msg}')


def assemble(out, root=ROOT, env=os.environ):
    out = Path(out)
    if out.exists():
        fail(f'{out} already exists')
    rel = dist.load()
    out.mkdir(parents=True)
    for f in FILES:
        shutil.copy2(root / f, out / f)
    w, u = env.get('UMAMI_WEBSITE_ID', ''), env.get('UMAMI_SCRIPT_URL', '')
    if w and not re.fullmatch(UUID, w):
        fail('Invalid Umami website ID')
    if u and not u.startswith('https://'):
        fail('Invalid tracker URL')
    (out / 'analytics-config.js').write_text('window.CLIPTIKA_ANALYTICS = ' + json.dumps({'websiteId': w, 'scriptUrl': u}) + ';')
    shutil.copytree(root / 'assets', out / 'assets', ignore=shutil.ignore_patterns('*.md'))
    (out / 'i18n').mkdir()
    for c in CATALOGS:
        shutil.copy2(root / c, out / c)
    for l in LANGS:
        shutil.copytree(root / l, out / l)
    # Sparkle feed + signed release notes: only once launched, byte for byte (their EdDSA signatures cover these bytes).
    if rel['mode'] == 'direct':
        (out / 'updates').mkdir()
        for f in [root / 'updates' / 'appcast.xml', *sorted((root / 'updates').glob('*.html'))]:
            shutil.copy2(f, out / 'updates' / f.name)
        if (out / 'updates' / 'appcast.xml').read_bytes() != (root / 'updates' / 'appcast.xml').read_bytes():
            fail('appcast.xml changed while copying')
    # Terms of Service: deployed only once the owner approves them.
    if not dist.terms_approved(rel):
        for p in [out / 'terms.html', *(out / l / 'terms.html' for l in LANGS)]:
            p.unlink(missing_ok=True)
    for l in LANGS:
        for f in (out / l).glob('*.html'):
            if not f.stat().st_size:
                fail(f'empty page {f}')
    for l in ['en', *LANGS]:
        if not (out / 'assets' / 'og' / f'cliptika-og-{l}.png').is_file():
            fail(f'missing social image for {l}')
    for f in out.glob('*.html'):
        if f.name != '404.html' and 'dist:header' not in f.read_text():
            fail(f'missing header CTA block: {f}')
    return out


if __name__ == '__main__':
    o = assemble(sys.argv[1] if len(sys.argv) > 1 else ROOT / '_site')
    print(f'assembled {sum(1 for p in o.rglob("*") if p.is_file())} files in {o}')
