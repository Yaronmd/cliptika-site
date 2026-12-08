// Umami event delivery, end to end in headless Chrome, without sending anything to Umami or changing production.
// The launch preview (_preview/launch/) is served AS https://cliptika.app through DevTools request interception, so
// analytics.js's hostname guard and the tracker's data-domains pass exactly as in production. analytics-config.js is
// replaced by a test config (an all-zero website id) that loads the real Umami Cloud tracker (UMAMI_SCRIPT_URL, a public
// GET); every request to …/api/send (gateway.umami.is) is captured and answered locally, so no event ever reaches an Umami account.
// Checks: the pageview, then download_click / buy_click / download_previous_click with their placement property, and
// that a do-not-track visitor and an unconfigured build send nothing. Run through tests/umami-delivery.test.mjs.
import { readFileSync, existsSync } from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');
const PREVIEW = path.join(ROOT, '_preview/launch');
const SCRIPT_URL = process.env.UMAMI_SCRIPT_URL || 'https://cloud.umami.is/script.js';
const WEBSITE = '00000000-0000-0000-0000-000000000000';
let failures = 0, checks = 0;
const expect = (cond, msg) => { checks++; if (!cond) { failures++; console.log('FAIL', msg); } else console.log('ok  ', msg); };
const TYPES = { html: 'text/html', js: 'text/javascript', css: 'text/css', png: 'image/png', svg: 'image/svg+xml', json: 'application/json',
  webp: 'image/webp', jpg: 'image/jpeg', mp4: 'video/mp4', xml: 'application/xml', woff2: 'font/woff2' };

function serve(configured) {
  const sent = [];
  const setup = async (s, on) => {
    await s('Fetch.enable', { patterns: [{ urlPattern: 'https://cliptika.app/*' }, { urlPattern: '*/api/send*' }] });
    on(async (m) => {
      if (m.method !== 'Fetch.requestPaused') return;
      const { requestId, request } = m.params;
      const reply = (status, body, type = 'text/plain') => s('Fetch.fulfillRequest', { requestId, responseCode: status,
        responseHeaders: [{ name: 'Content-Type', value: type }, { name: 'Access-Control-Allow-Origin', value: 'https://cliptika.app' },
          { name: 'Access-Control-Allow-Methods', value: 'POST, OPTIONS' }, { name: 'Access-Control-Allow-Headers', value: 'content-type, x-umami-hostname, x-umami-website-id, x-umami-cache' }],
        body: Buffer.from(body).toString('base64') }).catch(() => {});
      if (/\/api\/send/.test(request.url)) {
        if (request.method === 'POST') sent.push(JSON.parse(request.postData || '{}'));
        return reply(200, '{"ok":true}', 'application/json');
      }
      const p = new URL(request.url).pathname.replace(/^\//, '') || 'index.html';
      if (p === 'analytics-config.js') {
        return reply(200, `window.CLIPTIKA_ANALYTICS = ${JSON.stringify(configured ? { websiteId: WEBSITE, scriptUrl: SCRIPT_URL } : { websiteId: '', scriptUrl: '' })};`, 'text/javascript');
      }
      const f = path.join(PREVIEW, p.endsWith('/') ? p + 'index.html' : p);
      if (!f.startsWith(PREVIEW) || !existsSync(f)) return reply(404, 'not found');
      return reply(200, readFileSync(f), TYPES[path.extname(f).slice(1)] || 'application/octet-stream');
    });
  };
  return { sent, setup };
}

const events = (sent) => sent.filter((e) => e.type === 'event');
const named = (sent, name) => events(sent).filter((e) => e.payload?.name === name);

export default async ({ open, sleep }) => {
  // 1. Pageview + buy_click on the homepage pricing card
  let srv = serve(true);
  let t = await open('https://cliptika.app/index.html', { setup: srv.setup });
  await sleep(1500);
  const loaded = await t.evaluate(`return !!document.querySelector('script[data-website-id]')`);
  expect(loaded, 'analytics.js loads the tracker on cliptika.app');
  const pv = events(srv.sent).find((e) => !e.payload?.name);
  expect(pv && pv.payload.website === WEBSITE && pv.payload.hostname === 'cliptika.app' && /index\.html|\/$/.test(pv.payload.url),
    `pageview delivered (${JSON.stringify(pv?.payload || null).slice(0, 160)})`);
  await t.evaluate(`document.querySelector('[data-umami-event="buy_click"][data-umami-event-placement="pricing"]').click()`);
  await sleep(1200);
  const buy = named(srv.sent, 'buy_click')[0];
  expect(buy && buy.payload.data?.placement === 'pricing', `buy_click with placement pricing (${JSON.stringify(buy?.payload?.data || null)})`);
  await t.close();

  // 2. download_click from the Download page, in Hebrew
  srv = serve(true);
  t = await open('https://cliptika.app/he/download.html', { setup: srv.setup });
  await sleep(1500);
  await t.evaluate(`document.querySelector('[data-umami-event="download_click"][data-umami-event-placement="download-page"]').click()`);
  await sleep(1200);
  const dl = named(srv.sent, 'download_click')[0];
  expect(dl && dl.payload.data?.placement === 'download-page' && /\/he\/download\.html/.test(dl.payload.url),
    `download_click with placement download-page from /he/ (${JSON.stringify(dl?.payload?.data || null)} ${dl?.payload?.url})`);
  await t.close();

  // 3. download_previous_click from Release History, when an earlier version is listed
  srv = serve(true);
  t = await open('https://cliptika.app/releases.html', { setup: srv.setup });
  await sleep(1500);
  const hasPrev = await t.evaluate(`const a = document.querySelector('[data-umami-event="download_previous_click"]'); if (a) a.click(); return !!a`);
  await sleep(1200);
  if (hasPrev) {
    const prev = named(srv.sent, 'download_previous_click')[0];
    expect(prev && prev.payload.data?.placement === 'release-history', `download_previous_click (${JSON.stringify(prev?.payload?.data || null)})`);
  } else {
    const cur = named(srv.sent, 'download_click')[0];
    await t.evaluate(`document.querySelector('[data-umami-event="download_click"][data-umami-event-placement="release-history"]')?.click()`);
    await sleep(1200);
    const rh = named(srv.sent, 'download_click').find((e) => e.payload.data?.placement === 'release-history') || cur;
    expect(rh && rh.payload.data?.placement === 'release-history', `Release History download_click (only one version listed, so no previous-version link) (${JSON.stringify(rh?.payload?.data || null)})`);
  }
  await t.close();

  // 4. Do Not Track: the tracker is loaded with data-do-not-track and must send nothing
  srv = serve(true);
  t = await open('https://cliptika.app/index.html', { setup: async (s, on) => {
    await srv.setup(s, on);
    await s('Page.addScriptToEvaluateOnNewDocument', { source: "Object.defineProperty(navigator, 'doNotTrack', { get: () => '1' })" });
  } });
  await sleep(1500);
  await t.evaluate(`document.querySelector('[data-umami-event="buy_click"]').click()`);
  await sleep(1000);
  expect(srv.sent.length === 0, `Do Not Track sends nothing (${srv.sent.length})`);
  await t.close();

  // 5. Unconfigured build (the repository default): no tracker, nothing sent
  srv = serve(false);
  t = await open('https://cliptika.app/index.html', { setup: srv.setup });
  await sleep(1500);
  expect(!(await t.evaluate(`return !!document.querySelector('script[data-website-id]')`)) && srv.sent.length === 0, 'no website id: no tracker, nothing sent');
  await t.close();

  console.log(failures ? `${failures} of ${checks} checks failed` : `=== Umami delivery: ${checks} checks passed ===`);
  if (failures) process.exitCode = 1;
};
