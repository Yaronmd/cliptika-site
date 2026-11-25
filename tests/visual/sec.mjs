// Capture each top-level section of a page as its own PNG: SEC="lang:page:width[:scheme]" (comma-separated). OUT dir.
import { writeFileSync } from 'node:fs';
export default async ({ open, sleep }) => {
  for (const spec of process.env.SEC.split(',')) {
    const [lang, page, w, scheme = 'light', only] = spec.split(':');
    const pre = lang === 'en' ? '' : lang + '/';
    const p = await open(`${process.env.BASE || "http://localhost:4873/"}${pre}${page}.html`, { width: +w, height: 900, mobile: +w < 600, scheme });
    const boxes = await p.evaluate(`window.scrollTo(0,0); return [...document.querySelectorAll('header.site-header, main > section, main > div > section, footer')].filter(s=>{const cs=getComputedStyle(s);return cs.display!=='none'&&s.offsetHeight>20}).map((s,i)=>{const r=s.getBoundingClientRect();return {i, id:(s.id||s.className.split(' ')[0]||s.tagName).slice(0,24), x:0,y:r.top+scrollY,w:innerWidth,h:Math.min(r.height,2400)}})`);
    for (const b of boxes) {
      if (only && !only.split('+').includes(String(b.i))) continue;
      const { data } = await p.s('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: 0, y: b.y, width: b.w, height: b.h, scale: +w > 1000 ? 0.75 : 1 } });
      writeFileSync(`${process.env.OUT}/${lang}-${page}-${w}-${scheme}-${b.i}-${b.id}.png`, Buffer.from(data, 'base64'));
    }
    console.log(spec, boxes.map(b => b.i + ':' + b.id).join(' '));
    await p.close();
  }
};
