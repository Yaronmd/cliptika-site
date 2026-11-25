export default async ({ open }) => {
  for (const lang of (process.env.LANGS||'de,he,en').split(',')) for (const w of [1024,1280,1440,1920,768,390]) {
    const p = await open(`http://localhost:4873/${lang==='en'?'':lang+'/'}${w<761?'smart-paste.html':''}`, { width: w, height: 900, mobile: w<600 });
    const tabs = await p.evaluate(`return document.querySelectorAll('[data-demo="smartpaste"] .sc-tab, [data-demo-explore] .sc-tab').length`);
    const trunc = new Set();
    for (let i=0;i<tabs;i++) {
      const r = await p.evaluate(`const t=[...document.querySelectorAll('[data-demo="smartpaste"] .sc-tab, [data-demo-explore] .sc-tab')][${i}]; t.click(); await new Promise(r=>setTimeout(r,500));
        const scope=t.closest('article,section,.sc-card,[data-demo-explore]'); const m=(q)=>[...scope.querySelectorAll(q)].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.textContent.trim()); const a=m('.hud .rt, .hud .row span'); const go=scope.querySelector('[data-go]'); if(go) go.click(); await new Promise(r=>setTimeout(r,500)); const b=m('.hud .rt, .hud .row span, .hud .crumb'); return a.concat(b); const rows=[...t.closest('article,section,.sc-card,[data-demo-explore]').querySelectorAll('.hud .rt, .hud .row span')];
        return rows.filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.textContent.trim())`);
      r.forEach(x=>trunc.add(x));
    }
    console.log(lang, w, [...trunc].join(' | ') || 'none'); await p.close();
  }
};
