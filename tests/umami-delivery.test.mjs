// Umami event delivery check (tests/visual/umami-delivery.mjs): builds the launch preview, serves it as
// https://cliptika.app inside headless Chrome and captures every Umami send locally. Nothing reaches Umami.
// Run: node tests/umami-delivery.test.mjs   (needs Google Chrome and a network connection for the public tracker script;
// UMAMI_SCRIPT_URL=… to test the tracker URL configured in the repository's Pages variables)
import { spawnSync } from 'node:child_process';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const build = spawnSync('python3', [path.join(root, 'tools/preview_launch.py')], { encoding: 'utf8' });
if (build.status !== 0) { console.error(build.stdout, build.stderr); process.exit(1); }
const run = spawnSync(process.execPath, ['--experimental-websocket', path.join(root, 'tests/visual/cdp.mjs'), path.join(root, 'tests/visual/umami-delivery.mjs')],
  { encoding: 'utf8', env: { ...process.env, SCRATCH: process.env.SCRATCH || mkdtempSync(path.join(tmpdir(), 'umami-')) } });
process.stdout.write(run.stdout); process.stderr.write(run.stderr);
process.exit(run.status === 0 && /checks passed/.test(run.stdout) ? 0 : 1);
