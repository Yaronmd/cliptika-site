#!/usr/bin/env python3
"""Bring one Cliptika Direct release from the app's release stage into the website. Local files only: nothing is
uploaded, deployed or published.

  python3 tools/release_import.py --stage <stage>/publish/website [--public] [--date YYYY-MM-DD]
  python3 tools/release_import.py --set-status VERSION public|withdrawn|pending

--stage  The folder Tools/release-direct.sh prepare writes (publish/website/: website-release.json + updates/).
         1. checks website-release.json, the signed appcast and the five localized release notes agree;
         2. copies updates/ (appcast.xml + Cliptika-X.Y.Z[.lang].html) byte-for-byte into this site's updates/: the
            appcast and the notes are EdDSA-signed, so they are never reformatted;
         3. adds or updates the version in releases.json (Release History), "pending" unless --public;
         4. points release.json at it (version, label, minimum macOS, architectures, DMG URL and SHA-256).
         release.json "mode" and the availability flags are not touched: launching stays the owner's switch.
--public  Mark the entry public (do this only after the GitHub release is public and its SHA-256 is verified).
--set-status  Change one entry: "withdrawn" removes a version from Release History (unsafe, broken, incompatible).
Refused: importing a version older than one already imported (a downgrade; roll back with git revert instead), or a
build number that is not above every imported build (Sparkle would never offer it).

Afterwards: python3 tools/i18n_build.py && python3 tools/release_check.py, review the diff, commit. Rolling back a
release = reverting that commit (it restores the previous appcast, Release History and download).
"""
import argparse
import filecmp
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import distribution as dist  # noqa: E402

LANG_CODES = [l['code'] for l in json.loads((ROOT / 'i18n' / 'languages.json').read_text())['languages']]


def fail(msg):
    raise SystemExit(f'release_import: {msg}')


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')


def check_stage(stage):
    info = json.loads((stage / 'website-release.json').read_text())
    v = str(info.get('version', ''))
    if not re.fullmatch(r'\d+\.\d+\.\d+', v):
        fail(f'version {v!r} is not like 0.8.0')
    url = str(info.get('downloadURL', ''))
    u = urlparse(url)
    if u.scheme != 'https' or u.hostname != 'github.com' or f'/releases/download/v{v}/' not in u.path or not u.path.endswith('.dmg'):
        fail(f'downloadURL {url!r} is not the GitHub release asset for v{v}')
    if not re.fullmatch(r'[0-9a-f]{64}', str(info.get('sha256', ''))):
        fail('sha256 is missing or malformed')
    if not isinstance(info.get('bytes'), int) or info['bytes'] <= 0:
        fail('bytes is missing')
    if tuple(sorted(info.get('architectures') or [])) not in dist.ARCH_TEXT:
        fail(f"architectures {info.get('architectures')} are not supported")
    appcast = (stage / 'updates' / 'appcast.xml').read_text()
    if f'<sparkle:shortVersionString>{v}</sparkle:shortVersionString>' not in appcast:
        fail(f'updates/appcast.xml has no item for {v}')
    if f'url="{url}"' not in appcast or f'length="{info["bytes"]}"' not in appcast:
        fail('updates/appcast.xml does not offer the same DMG (URL and length) as website-release.json')
    if 'sparkle:edSignature' not in appcast:
        fail('updates/appcast.xml is not signed')
    stem = url.rsplit('/', 1)[-1][:-4]
    for code in LANG_CODES:
        f = stage / 'updates' / (f'{stem}.html' if code == 'en' else f'{stem}.{code}.html')
        if not f.exists():
            fail(f'missing localized release notes {f.name}')
    return info


def import_stage(stage, public, date):
    info = check_stage(stage)
    v = info['version']
    hist = dist.load_history()
    entry = next((r for r in hist['releases'] if r.get('version') == v), None)
    if entry and entry.get('status') == 'public' and (entry['sha256'] != info['sha256'] or entry['url'] != info['downloadURL']):
        fail(f'{v} is already public with another DMG; never replace a published release, ship a new version')
    newer = [r for r in hist['releases'] if r.get('status') in ('public', 'pending') and dist.vkey(r['version']) > dist.vkey(v)]
    if newer:   # importing would point the site, Release History and the Sparkle feed back at an older build
        fail(f"downgrade refused: {', '.join(r['version'] + ' (' + r['status'] + ')' for r in newer)} is newer than {v}. "
             'To roll back a release, revert the commit that imported it (git revert); to hide a broken newer version, '
             'revert its import and then --set-status VERSION withdrawn. Never re-import an older stage over a newer one.')
    builds = [r.get('build') for r in hist['releases'] if r.get('version') != v and isinstance(r.get('build'), int)]
    if isinstance(info.get('build'), int) and builds and info['build'] <= max(builds):
        fail(f"build {info['build']} is not above the highest build already imported ({max(builds)}): Sparkle compares "
             'build numbers (sparkle:version), so users would never be offered this update')
    dest = ROOT / 'updates'
    dest.mkdir(exist_ok=True)
    for f in sorted((stage / 'updates').iterdir()):
        if f.suffix not in ('.xml', '.html'):
            continue
        shutil.copyfile(f, dest / f.name)
        if not filecmp.cmp(f, dest / f.name, shallow=False):
            fail(f'copy of {f.name} differs from the stage')
    row = {'version': v, 'build': info.get('build'), 'date': date or info.get('releaseDate', ''),
           'minimumMacOS': info['minimumSystemVersion'], 'architectures': info['architectures'], 'url': info['downloadURL'],
           'sha256': info['sha256'], 'bytes': info['bytes'],
           'status': 'public' if public else (entry or {}).get('status', 'pending')}
    if entry:
        entry.update(row)
    else:
        hist['releases'].append(row)
    hist['releases'].sort(key=lambda r: dist.vkey(r['version']), reverse=True)
    write_json(ROOT / 'releases.json', hist)
    rel = dist.load()
    rel['version'], rel['label'] = v, '.'.join(v.split('.')[:2])
    d = rel['direct']
    d['minimumMacOS'], d['architectures'] = info['minimumSystemVersion'], info['architectures']
    d['download']['url'], d['download']['sha256'] = info['downloadURL'], info['sha256']
    write_json(ROOT / 'release.json', rel)
    problems = dist.validate(rel) + dist.validate_history(rel, hist)
    for p in problems:
        print('WARN', p)
    print(f'Imported Cliptika {v} ({row["status"]}): updates/ copied byte-for-byte, releases.json and release.json updated.')
    print('Next: python3 tools/i18n_build.py && python3 tools/release_check.py, review the diff, commit (no deploy).')


def set_status(version, status):
    if status not in dist.STATUSES:
        fail(f'status must be one of {dist.STATUSES}')
    hist = dist.load_history()
    entry = next((r for r in hist['releases'] if r.get('version') == version), None)
    if not entry:
        fail(f'{version} is not in releases.json')
    entry['status'] = status
    write_json(ROOT / 'releases.json', hist)
    rel = dist.load()
    for p in dist.validate_history(rel, hist):
        print('WARN', p)
    print(f'{version} is now {status}.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--stage', type=Path)
    ap.add_argument('--public', action='store_true')
    ap.add_argument('--date')
    ap.add_argument('--set-status', nargs=2, metavar=('VERSION', 'STATUS'))
    a = ap.parse_args()
    if a.set_status:
        set_status(*a.set_status)
    elif a.stage:
        if not (a.stage / 'website-release.json').exists():
            fail(f'{a.stage} has no website-release.json (pass the stage\'s publish/website folder)')
        if a.date and not re.fullmatch(r'\d{4}-\d{2}-\d{2}', a.date):
            fail('--date must be YYYY-MM-DD')
        import_stage(a.stage, a.public, a.date)
    else:
        ap.print_help()
