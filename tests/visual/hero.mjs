export default async ({ open }) => {
  for (const lang of (process.env.LANGS||'en,de,he').split(',')) for (const w of [1024,1100,1280,1440,1920,768,390,375]) {
    const p = await open(`http://localhost:4873/${lang==='en'?'':lang+'/'}`, { width: w, height: 900, mobile: w < 600 });
    const r = await p.evaluate(`const h=[...document.querySelectorAll('.hero h1')].find(x=>x.getClientRects().length); const c=h.parentElement.getBoundingClientRect(); const demo=document.querySelector('.hero-mb').getBoundingClientRect();
      const spans=[...h.querySelectorAll('span')].map(s=>s.getBoundingClientRect());
      const right=Math.max(...spans.map(s=>s.right)), left=Math.min(...spans.map(s=>s.left));
      return {fs:getComputedStyle(h).fontSize, colL:Math.round(c.left), colR:Math.round(c.right), textL:Math.round(left), textR:Math.round(right), demoL:Math.round(demo.left), demoR:Math.round(demo.right), demoT:Math.round(demo.top), hB:Math.round(h.getBoundingClientRect().bottom)}`);
    const dir = lang==='he' ? 'rtl':'ltr';
    const bad = w>1020 ? (dir==='ltr' ? r.textR > r.demoL - 8 : r.textL < r.demoR + 8) : (r.textR > w || r.textL < 0);
    console.log(lang, w, bad ? 'COLLIDES' : 'ok', JSON.stringify(r));
    await p.close();
  }
};
