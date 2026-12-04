// Builds the capture fixtures for each locale from the website's reviewed catalogs (same sample data as the site demo).
// node make_fixtures.mjs  -> fixtures/<lang>/{chart.tsv,flow.txt}
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path'; import { fileURLToPath } from 'node:url';
const KIT = dirname(fileURLToPath(import.meta.url)), SITE = join(KIT, '..', '..', '..');
const REVENUE = [32400, 35100, 38900, 41200, 39800, 45600], COSTS = [21000, 22400, 23900, 24100, 25200, 26000];
for (const lang of ['en', 'de', 'he', 'es', 'ru']) {
  const cat = lang === 'en' ? {} : JSON.parse(readFileSync(join(SITE, 'i18n', `${lang}.json`), 'utf8')).strings;
  const L = (k) => { if (lang !== 'en' && !(k in cat)) throw new Error(`${lang}: ${k}`); return lang === 'en' ? k : cat[k]; };
  const loc = { en: 'en-US', de: 'de-DE', he: 'he-IL', es: 'es-ES', ru: 'ru-RU' }[lang];
  const months = [0, 1, 2, 3, 4, 5].map((m) => new Intl.DateTimeFormat(loc, { month: 'short' }).format(new Date(2026, m, 15)).replace(/\.$/, ''));
  const money = (n) => new Intl.NumberFormat(loc).format(n);
  const chart = [[L('Month'), L('Revenue'), L('Costs')].join('\t'), ...months.map((m, i) => [m, money(REVENUE[i]), money(COSTS[i])].join('\t'))].join('\n');
  const flow = [`${L('Order received')} -> ${L('Check stock')}`, `${L('Check stock')} -(${L('In stock')})-> ${L('Pack and ship')}`,
    `${L('Check stock')} -(${L('Back-ordered')})-> ${L('Notify customer')}`, `${L('Notify customer')} -> ${L('Pack and ship')}`,
    `${L('Pack and ship')} -> ${L('Delivered')}`].join('\n');
  mkdirSync(join(KIT, 'fixtures', lang), { recursive: true });
  writeFileSync(join(KIT, 'fixtures', lang, 'chart.tsv'), chart + '\n');
  writeFileSync(join(KIT, 'fixtures', lang, 'flow.txt'), flow + '\n');
  writeFileSync(join(KIT, 'fixtures', lang, 'chart-title.txt'), L('Revenue and costs, first half of 2026') + '\n');
}
console.log('fixtures written');
