export default async ({ open }) => {
  for (const lang of ['en','de','he']) for (const [page,w] of [['index',1024],['index',1100],['index',1280],['index',1440],['index',1920],['capture-stack',375],['capture-stack',390],['capture-stack',768],['capture-stack',1024],['capture-stack',1280],['organize-folder',1280],['organize-folder',768]]) {
    const p = await open(`http://localhost:4873/${lang==='en'?'':lang+'/'}${page}.html`, { width: w, height: 900, mobile: w<600 });
    const r = await p.evaluate(`const win=document.querySelector('.csw'); if(!win||!win.getClientRects().length) return 'no window';
      const wr=win.getBoundingClientRect(); const out=[...win.querySelectorAll('.btn,.link,.hint')].filter(b=>b.getClientRects().length).filter(b=>{const r=b.getBoundingClientRect(); return r.right>wr.right+1||r.left<wr.left-1}).map(b=>b.textContent.trim());
      const rows=[...win.querySelectorAll('.csw-r1,.csw-r2')].map(r=>{const tops=new Set([...r.children].filter(c=>c.getClientRects().length&&c.offsetWidth>0).map(c=>Math.round(c.getBoundingClientRect().top)));return tops.size});
      return {w:Math.round(wr.width), out, rows}`);
    console.log(lang, page, w, JSON.stringify(r)); await p.close();
  }
};
