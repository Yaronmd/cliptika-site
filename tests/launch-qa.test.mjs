// Launch-readiness browser QA (tests/visual/launch-qa.mjs): all pages × 5 languages × 3 widths × coming-soon and launch preview.
// Run: node tests/launch-qa.test.mjs [SHOTS=dir]   (needs Google Chrome; starts its own local server on a free port, builds the
// gitignored launch preview with tools/preview_launch.py, and drives real clicks through tests/visual/cdp.mjs).
import { spawn, spawnSync } from 'node:child_process';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const port = 47000 + Math.floor(Math.random() * 900);
const build = spawnSync('python3', [path.join(root, 'tools/preview_launch.py')], { encoding: 'utf8' });
if (build.status !== 0) { console.error(build.stdout, build.stderr); process.exit(1); }
const server = spawn('python3', [path.join(root, 'tools/serve-local.py'), String(port)], { cwd: root, stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let up = false;
for (let i = 0; i < 50 && !up; i++) { try { up = (await fetch(`http://localhost:${port}/index.html`)).ok; } catch { await sleep(200); } }
if (!up) { server.kill(); console.error('local server did not start'); process.exit(1); }
const run = spawnSync(process.execPath, ['--experimental-websocket', path.join(root, 'tests/visual/cdp.mjs'), path.join(root, 'tests/visual/launch-qa.mjs')],
  { encoding: 'utf8', env: { ...process.env, BASE: `http://localhost:${port}/`, SCRATCH: process.env.SCRATCH || mkdtempSync(path.join(tmpdir(), 'launchqa-')) } });
server.kill();
process.stdout.write(run.stdout); process.stderr.write(run.stderr);
process.exit(run.status === 0 && /checks passed/.test(run.stdout) ? 0 : 1);
