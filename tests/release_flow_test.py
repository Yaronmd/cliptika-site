"""Release import → update → downgrade attempt → rollback → withdrawal, simulated in a throwaway git repository.

  python3 tests/release_flow_test.py

Uses synthetic app release stages (tests/fixtures/release-stage, and a 0.9.1 copy made here with example URLs and fake
signatures). The repository is never touched; nothing is uploaded or deployed.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from distribution_test import IGNORE, ROOT, STAGE, launched  # noqa: E402

TODAY = '2027-01-10'


def make_stage(dst, version, build, sha_digit):
    shutil.copytree(STAGE, dst)
    info = json.loads((dst / 'website-release.json').read_text())
    info.update(version=version, build=build, sha256='0' * 63 + sha_digit, releaseDate='2027-01-08',
                downloadURL=info['downloadURL'].replace('0.9.0', version))
    (dst / 'website-release.json').write_text(json.dumps(info, indent=2))
    feed = dst / 'updates' / 'appcast.xml'
    feed.write_text(feed.read_text().replace('0.9.0', version).replace('<sparkle:version>1<', f'<sparkle:version>{build}<'))
    for f in list((dst / 'updates').glob('Cliptika-0.9.0*.html')):
        f.rename(f.with_name(f.name.replace('0.9.0', version)))
        f.with_name(f.name.replace('0.9.0', version)).write_text(f'<h2>{version}</h2><ul><li>Fixes in {version}</li></ul>')
    return dst


class ReleaseFlowTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / 'site'
        shutil.copytree(ROOT, self.root, ignore=IGNORE)
        # The owner's January edit: business identity completed in the Privacy Policy (its legal-entity marker blocks
        # direct mode until then, by design). This test is about releases, so start from that completed state.
        for f in self.root.glob('**/privacy.html'):
            f.write_text(f.read_text().replace(' data-pending="legal-entity"', ''))
        self.git('init', '-q')
        self.git('add', '-A')
        self.git('-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-qm', 'baseline')
        self.stage81 = make_stage(Path(self.tmp.name) / 'stage-0.9.1', '0.9.1', 2, '2')

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        r = subprocess.run(['git', *args], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def run_tool(self, script, *args):
        env = dict(__import__('os').environ, CLIPTIKA_BUILD_DATE=TODAY)
        return subprocess.run([sys.executable, str(self.root / script), *args], cwd=self.root, capture_output=True, text=True,
                              env=env)

    def commit(self, msg):
        self.assertEqual(self.run_tool('tools/i18n_build.py').returncode, 0)
        self.git('add', '-A')
        self.git('-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-qm', msg)

    def gate(self):
        return self.run_tool('tools/release_check.py')

    def rel(self):
        return json.loads((self.root / 'release.json').read_text())

    def history(self):
        return [(r['version'], r['status']) for r in json.loads((self.root / 'releases.json').read_text())['releases']]

    def launch_080(self):
        r = self.run_tool('tools/release_import.py', '--stage', str(STAGE), '--public', '--date', '2026-12-15')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        (self.root / 'release.json').write_text(json.dumps(launched(self.rel(), checkout=False), indent=2))
        self.commit('release 0.9.0')
        self.assertEqual(self.gate().returncode, 0, self.gate().stdout)

    def test_update_downgrade_rollback(self):
        self.launch_080()
        # 0.9.1 imported as pending: the gate refuses to deploy until it is public
        r = self.run_tool('tools/release_import.py', '--stage', str(self.stage81))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("newest public release 0.9.0 is not release.json's version 0.9.1", self.gate().stdout)
        # … then public: site, Release History and the Sparkle feed all move to 0.9.1
        r = self.run_tool('tools/release_import.py', '--stage', str(self.stage81), '--public')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.commit('release 0.9.1')
        self.assertEqual(self.gate().returncode, 0, self.gate().stdout)
        self.assertEqual(self.rel()['version'], '0.9.1')
        self.assertEqual(self.history(), [('0.9.1', 'public'), ('0.9.0', 'public')])
        page = (self.root / 'releases.html').read_text()
        self.assertLess(page.index('id="v0-9-1"'), page.index('id="v0-9-0"'))
        self.assertIn('download_previous_click', page, 'the earlier version is offered as a previous download')
        self.assertIn('<sparkle:shortVersionString>0.9.1<', (self.root / 'updates' / 'appcast.xml').read_text())
        # Re-importing the older stage is refused and changes nothing
        r = self.run_tool('tools/release_import.py', '--stage', str(STAGE), '--public')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('downgrade refused: 0.9.1 (public) is newer than 0.9.0', r.stderr + r.stdout)
        self.assertEqual(self.git('status', '--porcelain'), '', 'a refused import leaves the working tree untouched')
        # A rebuilt stage that reuses an old build number would never reach Sparkle users
        stale = make_stage(Path(self.tmp.name) / 'stage-0.9.2', '0.9.2', 2, '3')
        r = self.run_tool('tools/release_import.py', '--stage', str(stale))
        self.assertIn('build 2 is not above the highest build already imported (2)', r.stderr + r.stdout)
        self.assertEqual(self.git('status', '--porcelain'), '')
        # Rollback = revert the import commit: the feed, download and Release History return to 0.9.0 together
        self.git('revert', '--no-edit', 'HEAD')
        self.assertEqual(self.gate().returncode, 0, self.gate().stdout)
        self.assertEqual(self.rel()['version'], '0.9.0')
        self.assertEqual(self.history(), [('0.9.0', 'public')])
        self.assertIn('<sparkle:shortVersionString>0.9.0<', (self.root / 'updates' / 'appcast.xml').read_text())
        self.assertNotIn('0.9.1', (self.root / 'download.html').read_text())

    def test_withdraw(self):
        self.launch_080()
        r = self.run_tool('tools/release_import.py', '--stage', str(self.stage81), '--public')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.commit('release 0.9.1')
        # Withdrawing an older version hides it everywhere; the current download is unaffected
        self.assertEqual(self.run_tool('tools/release_import.py', '--set-status', '0.9.0', 'withdrawn').returncode, 0)
        self.commit('withdraw 0.9.0')
        self.assertEqual(self.gate().returncode, 0, self.gate().stdout)
        page = (self.root / 'releases.html').read_text()
        self.assertIn('id="v0-9-1"', page)
        self.assertNotIn('id="v0-9-0"', page)
        self.assertNotIn('download_previous_click', page)
        # Withdrawing the CURRENT version alone is caught: the gate demands the rollback (revert) instead
        self.run_tool('tools/release_import.py', '--set-status', '0.9.1', 'withdrawn')
        self.assertEqual(self.run_tool('tools/i18n_build.py').returncode, 1)
        out = self.gate().stdout
        self.assertNotEqual(self.gate().returncode, 0)
        self.assertIn('no public release while the download is live', out)


if __name__ == '__main__':
    unittest.main()
