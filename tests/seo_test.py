"""SEO and social metadata audit of the generated pages (every page × every language). No network.

  python3 tests/seo_test.py

Checks per page: one non-empty <title> and meta description (unique per language), lang/dir, canonical = the page's own
URL, hreflang alternates for all five languages plus x-default (reciprocal, same set on every language version),
Open Graph and Twitter tags that match the page's title/description/URL/locale, an existing 1200×630 og:image, at most
one valid JSON-LD block, descriptions ≤170 characters, the language's own og image. Site-wide: sitemap.xml lists exactly the published pages with the same alternates, robots.txt
points to it and keeps /updates/ and /_preview/ out, the draft Terms are noindex and unlisted, and 404.html is
localized (five sections, catalog labels, root-absolute links) and noindex.
"""
import html
import json
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import distribution as dist  # noqa: E402

CFG = json.loads((ROOT / 'i18n' / 'languages.json').read_text())
LANGS, PAGES, SITE = CFG['languages'], CFG['pages'], CFG['site']
REL = dist.load()


def url(lang, page):
    return f'{SITE}/{lang["path"]}' + ('' if page == 'index.html' else page)


def meta(head, attr, key):
    found = re.findall(rf'<meta {attr}="{re.escape(key)}" content="([^"]*)"', head)
    return [html.unescape(v) for v in found]


def published(page):
    return page != 'terms.html' or dist.terms_approved(REL)


class SeoTest(unittest.TestCase):
    def test_every_page(self):
        titles = {}
        for lang in LANGS:
            for page in PAGES:
                tag = f'{lang["code"]}/{page}'
                src = (ROOT / lang['path'] / page).read_text()
                head = src.split('</head>', 1)[0]
                t = re.findall(r'<title>([^<]*)</title>', head)
                self.assertEqual(len(t), 1, tag)
                title = html.unescape(t[0]).strip()
                desc = meta(head, 'name', 'description')
                self.assertTrue(title and len(desc) == 1 and len(desc[0]) >= 50, f'{tag}: title/description')
                self.assertLessEqual(len(desc[0]), 170, f'{tag}: description is {len(desc[0])} characters (search results cut near 160)')
                titles.setdefault(lang['code'], {}).setdefault(title, []).append(page)
                self.assertRegex(src, rf'<html lang="{lang["hreflang"]}"', tag)
                self.assertEqual(re.findall(r'<link rel="canonical" href="([^"]+)"', head), [url(lang, page)], f'{tag}: canonical')
                alts = dict((h, u) for h, u in re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', head))
                want = {l['hreflang']: url(l, page) for l in LANGS}
                want['x-default'] = url(LANGS[0], page)
                self.assertEqual(alts, want, f'{tag}: hreflang')
                self.assertEqual(meta(head, 'property', 'og:url'), [url(lang, page)], f'{tag}: og:url')
                self.assertEqual(meta(head, 'property', 'og:title'), [title], f'{tag}: og:title matches <title>')
                self.assertEqual(meta(head, 'name', 'twitter:title'), [title], f'{tag}: twitter:title')
                self.assertEqual(meta(head, 'property', 'og:description'), desc, f'{tag}: og:description matches description')
                self.assertEqual(meta(head, 'name', 'twitter:description'), desc, f'{tag}: twitter:description')
                self.assertEqual(meta(head, 'property', 'og:locale'), [lang['ogLocale']], f'{tag}: og:locale')
                self.assertEqual(sorted(meta(head, 'property', 'og:locale:alternate')),
                                 sorted(l['ogLocale'] for l in LANGS if l is not lang), f'{tag}: og:locale:alternate')
                self.assertEqual(meta(head, 'name', 'twitter:card'), ['summary_large_image'], tag)
                img = meta(head, 'property', 'og:image')
                self.assertEqual(len(img), 1, tag)
                self.assertEqual(img[0], f'{SITE}/assets/og/cliptika-og-{lang["code"]}.png', f'{tag}: localized og:image')
                self.assertEqual(meta(head, 'name', 'twitter:image'), img, f'{tag}: twitter:image')
                f = ROOT / img[0][len(SITE) + 1:]
                self.assertTrue(f.exists(), f'{tag}: og:image {f} exists')
                w, h = struct.unpack('>II', f.read_bytes()[16:24])
                self.assertEqual((w, h), (1200, 630), f'{tag}: og:image size')
                self.assertTrue(meta(head, 'property', 'og:image:alt'), f'{tag}: og:image:alt')
                robots = meta(head, 'name', 'robots')
                self.assertEqual(robots, [] if published(page) else ['noindex'], f'{tag}: robots')
                blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', src, re.S)
                self.assertLessEqual(len(blocks), 1, tag)
                for b in blocks:
                    data = json.loads(b)
                    self.assertEqual(data['@context'], 'https://schema.org', tag)
                    self.assertEqual(data['softwareVersion'], REL['version'], tag)
        for code, by_title in titles.items():
            dupes = {t: p for t, p in by_title.items() if len(p) > 1}
            self.assertEqual(dupes, {}, f'{code}: duplicate titles')

    def test_sitemap_and_robots(self):
        sm = (ROOT / 'sitemap.xml').read_text()
        locs = re.findall(r'<loc>([^<]+)</loc>', sm)
        want = [url(l, p) for p in PAGES if published(p) for l in LANGS]
        self.assertEqual(sorted(locs), sorted(want))
        self.assertEqual(sm.count('hreflang="x-default"'), len(want))
        for u in want:
            self.assertIn(f'href="{u}"/>', sm)
        robots = (ROOT / 'robots.txt').read_text()
        self.assertIn(f'Sitemap: {SITE}/sitemap.xml', robots)
        for path in ('/updates/', '/_preview/'):
            self.assertIn(f'Disallow: {path}', robots)

    def test_localized_404(self):
        src = (ROOT / '404.html').read_text()
        self.assertIn('<meta name="robots" content="noindex">', src)
        self.assertNotRegex(src, r'(?:href|src)="(?!/|https://|#)', 'root-absolute links only: 404.html is served at any depth')
        labels = ['Home', 'Download', 'Release History', 'Support']
        for lang in LANGS:
            code = lang['code']
            m = re.search(rf'<section data-nf="{code}" lang="{code}" dir="{"rtl" if code == "he" else "ltr"}"[^>]*>(.*?)</section>', src, re.S)
            self.assertTrue(m, f'404: section {code}')
            links = re.findall(r'<a href="([^"]+)">([^<]+)</a>', m.group(1))
            cat = {} if code == 'en' else json.loads((ROOT / 'i18n' / f'{code}.json').read_text())['strings']
            self.assertEqual([t for _, t in links], [cat.get(k, k) for k in labels], f'404 {code}: labels follow the catalog')
            for href, _ in links:
                f = ROOT / href.lstrip('/')
                self.assertTrue((f / 'index.html' if href.endswith('/') else f).exists(), f'404 {code}: {href}')
        self.assertNotIn('404.html', (ROOT / 'sitemap.xml').read_text())

    def test_index_structured_data(self):
        for lang in LANGS:
            src = (ROOT / lang['path'] / 'index.html').read_text()
            data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', src, re.S).group(1))
            self.assertEqual(data['@type'], 'SoftwareApplication')
            self.assertEqual(data['operatingSystem'], f"macOS {REL['direct']['minimumMacOS']} or later")
            self.assertEqual([o['price'] for o in data['offers']], ['0'], 'no paid offer in structured data before checkout is live')
            self.assertNotIn('downloadUrl', data, 'no download before launch')


if __name__ == '__main__':
    unittest.main()
