// Minimal headless-Chrome driver over the DevTools protocol (Node 20 --experimental-websocket). No GUI.
// usage: node --experimental-websocket cdp.mjs <script.mjs>   (the script default-exports async ({open, shot}) => …)
import { spawn } from 'node:child_process';
import { mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const port = 9333 + Math.floor(Math.random() * 300);
const profile = mkdtempSync(path.join(process.env.SCRATCH || tmpdir(), 'chrome-'));
const proc = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, '--no-first-run',
  '--no-default-browser-check', '--disable-extensions', '--hide-scrollbars', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let ver;
for (let i = 0; i < 50 && !ver; i++) { try { ver = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json(); } catch { await sleep(200); } }
const ws = new WebSocket(ver.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r, { once: true }));
let id = 0; const pending = new Map(); const listeners = [];
ws.addEventListener('message', (e) => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result); }
  else listeners.forEach((l) => l(m));
});
const send = (method, params = {}, sessionId) => new Promise((res, rej) => { const i = ++id; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });

async function open(url, { width = 1280, height = 900, mobile = false, scheme = 'light', storage = null, setup = null } = {}) {
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  const s = (m, p) => send(m, p, sessionId);
  const errors = [];
  listeners.push((m) => {
    if (m.sessionId !== sessionId) return;
    if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map((a) => a.value || a.description).join(' '));
    if (m.method === 'Network.loadingFailed' && !m.params.canceled) errors.push('load failed ' + m.params.errorText);
    if (m.method === 'Network.responseReceived' && m.params.response.status >= 400) errors.push(`${m.params.response.status} ${m.params.response.url}`);
  });
  await s('Runtime.enable'); await s('Page.enable'); await s('Network.enable');
  await s('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile });
  await s('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: 'reduce' }] });
  if (storage) await s('Page.addScriptToEvaluateOnNewDocument', { source: `try{localStorage.setItem('cliptika.lang', ${JSON.stringify(storage)})}catch(e){}` });
  // setup(s, on): runs before the first navigation, e.g. Fetch.enable to serve or capture requests; on(fn) gets this tab's events
  if (setup) await setup(s, (fn) => listeners.push((m) => { if (m.sessionId === sessionId) fn(m); }));
  const loaded = new Promise((r) => listeners.push((m) => { if (m.sessionId === sessionId && m.method === 'Page.loadEventFired') r(); }));
  await s('Page.navigate', { url });
  await Promise.race([loaded, sleep(8000)]); await sleep(900);
  const evaluate = async (expr) => { const r = await s('Runtime.evaluate', { expression: `(async()=>{${expr}})()`, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description); return r.result.value; };
  const shot = async (file, full = false) => {
    let clip;
    if (full) { const h = await evaluate('return document.documentElement.scrollHeight'); clip = { x: 0, y: 0, width, height: Math.min(h, 9000), scale: 1 }; }
    const { data } = await s('Page.captureScreenshot', { format: 'png', captureBeyondViewport: full, ...(clip ? { clip } : {}) });
    writeFileSync(file, Buffer.from(data, 'base64'));
  };
  const close = () => send('Target.closeTarget', { targetId });
  return { evaluate, shot, errors, close, s };
}

const script = (await import(path.resolve(process.argv[2]))).default;
try { await script({ open, sleep }); } catch (e) { console.error('SCRIPT ERROR', e); process.exitCode = 1; }
ws.close(); proc.kill();
