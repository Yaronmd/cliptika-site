// Localized social preview cards (1200×630): app icon, wordmark and each language's homepage tagline, rendered in
// headless Chrome. Output: assets/og/cliptika-og-<lang>.png. The tagline is the one quoted in each generated homepage's
// og:image:alt, so the cards never drift from the translations. Re-run after that alt text changes:
//   node --experimental-websocket tests/visual/cdp.mjs tools/og-images.mjs
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const cfg = JSON.parse(readFileSync(path.join(ROOT, 'i18n/languages.json'), 'utf8'));
const icon = readFileSync(path.join(ROOT, 'assets/icons/cliptika-app-icon-180.png')).toString('base64');
const esc = (s) => s.replace(/&amp;/g, '&').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

export default async ({ open, sleep }) => {
  const dir = mkdtempSync(path.join(process.env.SCRATCH || tmpdir(), 'og-'));
  for (const l of cfg.languages) {
    // The card's tagline is the one quoted in the homepage's og:image:alt, so the image and its alt text never disagree
    // (it can be shorter than the <title>, e.g. Hebrew "כלי עבודה חכמים למק").
    const alt = readFileSync(path.join(ROOT, l.path, 'index.html'), 'utf8').match(/<meta property="og:image:alt" content="([^"]*)"/)[1];
    const tagline = alt.match(/[“„«]([^”“»]+)[”“»]\s*$/)[1];
    const page = path.join(dir, `${l.code}.html`);
    writeFileSync(page, `<!doctype html><html lang="${l.hreflang}" dir="${l.dir}"><meta charset="utf-8"><style>
      html,body{margin:0;width:1200px;height:630px;overflow:hidden}
      body{display:grid;place-items:center;font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display","Helvetica Neue",Arial,sans-serif;
        background:radial-gradient(900px 420px at 30% 18%,#ece9f8 0%,#f6f5fb 45%,#fbfbfa 100%);color:#16151b}
      .card{display:grid;justify-items:center;gap:34px;max-width:1000px;text-align:center}
      .brand{display:flex;align-items:center;gap:40px;direction:ltr}
      .brand img{width:150px;height:150px;border-radius:34px;box-shadow:0 14px 40px rgba(40,30,90,.18)}
      .brand b{font-size:96px;font-weight:760;letter-spacing:-.03em}
      p{margin:0;font-size:${tagline.length > 52 ? 36 : 42}px;font-weight:560;line-height:1.25;color:#4a4760;max-width:1000px;text-wrap:balance}
    </style><body><div class="card"><div class="brand"><img src="data:image/png;base64,${icon}" alt=""><b>Cliptika</b></div><p>${esc(tagline)}</p></div></body></html>`);
    const t = await open('file://' + page, { width: 1200, height: 630 });
    await sleep(300);
    await t.shot(path.join(ROOT, 'assets/og', `cliptika-og-${l.code}.png`));
    await t.close();
    console.log(`assets/og/cliptika-og-${l.code}.png  ${tagline}`);
  }
};
