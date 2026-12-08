#!/usr/bin/env python3
"""Export every customer-facing website string in all five languages for one independent editorial review.

Writes (never deployed; tools/assemble_site.py copies an explicit file list):
  WEBSITE_LOCALIZATION_REVIEW.xlsx   one sheet per area + a coverage summary (filters, frozen header, wrapped text)
  WEBSITE_LOCALIZATION_REVIEW.csv    the same rows, UTF-8, for automated review

The rows come from the same extraction the build uses (tools/i18n_build.py: units/attr_units over the generated English
pages, js_keys for the scripts, distribution.variants for every download/checkout state), so the export covers exactly
what the site renders. Every translation is then checked against the generated output it ends up in: the localized page,
the rendered state fragment or i18n/<lang>.js. A row that is missing in a language or not found in the output says so.

English is the catalog key exactly as stored: inline tags (<strong>, <kbd>, <a …>) and placeholders ({0}, {version},
{day}) are part of the text and must survive any correction. Corrections can be matched back by that English text.

Usage: python3 tools/l10n_export.py [--notes DIR]   (DIR: the app's release-stage updates/ folder with the signed
       Cliptika-X.Y.Z[.lang].html notes; default: the frozen candidate's export, if present)
"""
import csv
import hashlib
import html
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import i18n_build as B  # noqa: E402
import distribution as dist  # noqa: E402

ROOT = B.ROOT
OUT_XLSX = ROOT / 'WEBSITE_LOCALIZATION_REVIEW.xlsx'
OUT_CSV = ROOT / 'WEBSITE_LOCALIZATION_REVIEW.csv'
LANG_ORDER = ['en', 'he', 'de', 'es', 'ru']
LANG_NAME = {'en': 'English', 'he': 'Hebrew', 'de': 'German', 'es': 'Spanish', 'ru': 'Russian'}
DEFAULT_NOTES = Path.home() / 'Documents/Cliptika-0.8.0-ReviewBuilds/Direct-RC-D2-a3a33fa/updates'

SHEETS = [
    ('HM', 'Home and marketing'),
    ('FD', 'Features and demonstrations'),
    ('NV', 'Navigation and common UI'),
    ('PR', 'Pricing and purchase'),
    ('DL', 'Download and installation'),
    ('SL', 'Support and licensing'),
    ('RH', "Release History and What's New"),
    ('LG', 'Privacy and Terms'),
    ('SE', 'SEO and social sharing'),
    ('ER', 'Error messages and other'),
]
SHEET_TITLE = dict(SHEETS)
PAGE_TITLE = {'index.html': 'Home', 'smart-paste.html': 'Smart Paste', 'lens.html': 'Lens',
              'capture-stack.html': 'Capture Stack', 'organize-folder.html': 'Organize Folder',
              'quick-visuals.html': 'Quick Visuals', 'whats-new.html': "What's New", 'privacy.html': 'Privacy Policy',
              'terms.html': 'Terms of Service (draft)', 'support.html': 'Support', 'download.html': 'Download',
              'releases.html': 'Release History'}
PAGE_SHEET = {'index.html': 'HM', 'smart-paste.html': 'FD', 'lens.html': 'FD', 'capture-stack.html': 'FD',
              'organize-folder.html': 'FD', 'quick-visuals.html': 'FD', 'whats-new.html': 'RH', 'releases.html': 'RH',
              'privacy.html': 'LG', 'terms.html': 'LG', 'support.html': 'SL', 'download.html': 'DL'}
JS_SHEET = {'script.js': 'FD', 'showcase.js': 'FD', 'organize.js': 'FD', 'home-organize.js': 'FD', 'qv.js': 'FD',
            'whats-new.js': 'RH', 'site.js': 'NV', 'i18n.js': 'NV'}
TAG_ROLE = {'h1': 'Main heading (h1)', 'h2': 'Section heading (h2)', 'h3': 'Heading (h3)', 'h4': 'Heading (h4)',
            'p': 'Paragraph', 'li': 'List item', 'a': 'Link text', 'button': 'Button label', 'summary': 'Expandable label',
            'label': 'Form label', 'td': 'Table cell', 'th': 'Table header', 'figcaption': 'Image caption',
            'title': 'Browser tab title', 'dt': 'Term', 'dd': 'Description', 'option': 'Menu option',
            'caption': 'Table caption', 'small': 'Small print', 'strong': 'Emphasized label', 'span': 'Inline label',
            'b': 'Emphasized label', 'div': 'Text block', 'kbd': 'Key label', 'time': 'Date', 'blockquote': 'Quote'}
ATTR_ROLE = {'alt': 'Image alt text (screen readers)', 'title': 'Tooltip (title attribute)',
             'aria-label': 'Accessibility label (screen readers)', 'placeholder': 'Input placeholder',
             'data-i18n-label': 'Label set by script', 'value': 'Sample text in a demo field'}
META_ROLE = {'description': 'Meta description (search results)', 'og:title': 'Social share title (Open Graph)',
             'og:description': 'Social share description (Open Graph)',
             'og:image:alt': 'Social image alt text (Open Graph)', 'twitter:title': 'Social share title (X/Twitter)',
             'twitter:description': 'Social share description (X/Twitter)',
             'twitter:image:alt': 'Social image alt text (X/Twitter)'}
PRICING_HINT = re.compile(r'free-pro|pricing|price|offer|checkout|buy|pro-card|lifetime', re.I)
ERROR_HINT = re.compile(r"\b(error|failed|couldn.t|can.t|cannot|not found|unavailable|try again|went wrong)\b", re.I)
HEAD = re.compile(r'<h([1-3])\b[^>]*>(.*?)</h\1>', re.S)


def plain(s, n=70):
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()
    return t if len(t) <= n else t[:n - 1] + '…'


def rnorm(s):
    """Comparable form of rendered output: whitespace collapsed, value spans emptied, version text normalized."""
    return B.norm(s)


class Row:
    def __init__(self, key):
        self.key = key
        self.locs = []          # (sheet hint, location text)
        self.roles = []
        self.types = []
        self.vals = {}          # lang -> value ('' = missing)
        self.verified = {}      # lang -> True/False/None (None: not checkable)
        self.note = []
        self.sheet = None
        self.dormant = False
        self.fixed = None       # explicit per-language values that do not come from a catalog (404, notes, hardcoded)


ROWS = {}


def row(key):
    if key not in ROWS:
        ROWS[key] = Row(key)
    return ROWS[key]


def add(key, sheet, loc, role, ctype):
    r = row(key)
    if loc not in [l for _, l in r.locs]:
        r.locs.append((sheet, loc))
    if role not in r.roles:
        r.roles.append(role)
    if ctype not in r.types:
        r.types.append(ctype)
    return r


def container(tree, s0, s1):
    """The chain of elements (outermost first) enclosing [s0, s1)."""
    chain, n = [], tree.root
    while True:
        nxt = None
        for c in n.children:
            if c.e0 is not None and c.s1 <= s0 and s1 <= max(c.e0, c.s1) and c.e1 > c.s1:
                nxt = c; break
        if not nxt:
            return chain
        chain.append(nxt); n = nxt


def owner(tree, s0):
    """The element whose start tag holds offset s0 (attribute values)."""
    chain, n = [], tree.root
    while True:
        nxt = None
        for c in n.children:
            if c.s0 <= s0 < c.e1:
                nxt = c; break
        if not nxt:
            return chain
        chain.append(nxt)
        if nxt.s0 <= s0 < nxt.s1:
            return chain
        n = nxt


def collect_pages():
    for page in B.PAGES:
        src = (ROOT / page).read_text()
        tree = B.Tree(src)
        heads = [(m.start(), plain(m.group(2), 60)) for m in HEAD.finditer(src)]
        spans = [(s0, s1, raw, False) for s0, s1, raw in B.units(tree)] + \
                [(s0, s1, raw, True) for s0, s1, raw in B.attr_units(tree)]
        for s0, s1, raw, is_attr in spans:
            key = B.norm(raw)
            chain = owner(tree, s0) if is_attr else container(tree, s0, s1)
            tags = [c.tag for c in chain]
            el = chain[-1] if chain else None
            ids = [c.attrs.get('id') for c in chain if c.attrs.get('id')]
            classes = ' '.join((c.attrs.get('class') or '') + ' ' + (c.attrs.get('id') or '') for c in chain)
            head = next((h for p, h in reversed(heads) if p < s0), '')
            in_head = 'head' in tags
            in_chrome = bool({'header', 'footer', 'nav'} & set(tags)) or 'skip' in classes.split()
            # role
            if is_attr:
                attr = re.search(r'\s([\w:-]+)="[^"]*$', src[el.s0:s0]).group(1) if el else 'attr'
                if el is not None and el.tag == 'meta':
                    prop = el.attrs.get('property') or el.attrs.get('name')
                    role = META_ROLE.get(prop, 'Meta ' + str(prop))
                else:
                    role = f'{ATTR_ROLE.get(attr, attr)} on <{el.tag}>' if el else attr
            else:
                tag = next((t for t in reversed(tags) if t in TAG_ROLE and t not in ('span', 'strong', 'b', 'small', 'kbd')), None) \
                    or (tags[-1] if tags else 'text')
                role = TAG_ROLE.get(tag, f'Text in <{tag}>')
            # sheet + content type
            if in_head:
                sheet, ctype = 'SE', 'Metadata (SEO / social)'
            elif in_chrome:
                sheet, ctype = 'NV', 'UI / navigation'
            elif page in ('privacy.html', 'terms.html'):
                sheet, ctype = 'LG', 'LEGAL' if page == 'terms.html' else 'LEGAL (privacy policy)'
            elif PRICING_HINT.search(classes) and page in ('index.html', 'download.html', 'support.html'):
                sheet, ctype = 'PR', 'Pricing / purchase'
            else:
                sheet = PAGE_SHEET[page]
                ctype = {'HM': 'Marketing copy', 'FD': 'Marketing copy', 'RH': 'Release information',
                         'SL': 'Help / instructions', 'DL': 'Help / instructions'}[sheet]
            if is_attr and ('alt' in role.lower() or 'accessibility' in role.lower()) and not in_head:
                ctype += ' · accessibility'
            where = f'{PAGE_TITLE[page]} ({page})' + (f' › #{ids[-1]}' if ids else '') + (f' › under “{head}”' if head and not in_head else '')
            add(key, sheet, where, role, ctype)
    # the language switch label is looked up directly by the build (switch_block)
    add('Language', 'NV', 'Every page › language menu', 'Accessibility label of the language menu ("Language: <name>")',
        'UI / navigation · accessibility')


def collect_states():
    seen = set()
    for frag in dist.variants(dist.load()):
        tree = B.Tree(frag)
        for s0, s1, raw in B.units(tree) + B.attr_units(tree):
            key = B.norm(raw)
            if key in ROWS or key in seen:
                if key in ROWS:
                    ROWS[key].note.append('also in download/checkout states') if 'also in download/checkout states' not in ROWS[key].note else None
                continue
            seen.add(key)
            pricing = bool(re.search(r'\$|price|Lifetime|Pro\b|offer|checkout|buy|purchase|sale', key, re.I))
            add(key, 'PR' if pricing else 'DL',
                'Download / checkout block (state-dependent: coming soon, launch, launch offer)',
                'Text in a download or buy block', 'Pricing / purchase' if pricing else 'Download state')
    for k in sorted(dist.required_keys()):
        if k in dist.DATE_KEYS:
            add(k, 'PR', 'Generated date (launch-offer end date, release dates)', 'Date pattern: {day} and {year} are filled in',
                'Generated value')
        elif k == dist.PERCENT_KEY:
            add(k, 'PR', 'Generated value (launch-offer saving)', 'Percent format: {n} is the number', 'Generated value')
        else:
            add(k, 'DL', 'Generated value (download block, system requirements)', 'Processor architecture label',
                'Generated value')


def js_locations():
    pat = re.compile(r"""\bL\(\s*(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)")""")
    where = {}
    for f in B.JS_FILES:
        for m in pat.finditer((ROOT / f).read_text()):
            raw = m.group(1) if m.group(1) is not None else m.group(2)
            k = json.loads('"' + raw.replace('"', '\\"').replace("\\'", "'") + '"')
            where.setdefault(k, []).append(f)
    for name, group in B.CONFIG.get('scriptKeys', {}).items():
        if not name.startswith('_'):
            for k in group:
                where.setdefault(k, []).append(f'scriptKeys.{name}')
    return where


def collect_js():
    where = js_locations()
    for k in sorted(B.js_keys()):
        files = sorted(set(where.get(k, ['script'])))
        f0 = next((f for f in files if f.endswith('.js')), 'showcase.js')
        sheet = JS_SHEET.get(f0, 'FD')
        if ERROR_HINT.search(k):
            sheet = 'ER'
        sample = '\n' in k or k.strip() != k or re.search(r'[{};=]|\.ts\b|\.json\b|^[a-z_]+$', k)
        role = 'Demo sample content (text shown inside a demo window)' if sample else 'Message or label in an interactive demo'
        if f0 in ('site.js', 'i18n.js'):
            role = 'Script-set label'
        add(k, sheet, 'Script: ' + ', '.join(files) + ' (shown at runtime)', role,
            'Interactive demo' if sheet in ('FD', 'RH') else 'UI / navigation' if sheet == 'NV' else 'Message')


def catalog_rows():
    cats = {c: B.load_catalog(c) for c in LANG_ORDER if c != 'en'}
    for r in ROWS.values():
        if r.fixed is None:
            r.vals['en'] = r.key
            for c in cats:
                r.vals[c] = cats[c].get(r.key, '')
    return cats


def verify(cats):
    rel = dist.load()
    langs = {l['code']: l for l in B.LANGS}
    pages = {c: {p: rnorm((ROOT / langs[c]['path'] / p).read_text()) for p in B.PAGES} for c in LANG_ORDER}
    js = {}
    for c in cats:
        t = (ROOT / 'i18n' / f'{c}.js').read_text()
        js[c] = json.loads(t[t.index('= ') + 2:t.rindex(';')])
    frags = {c: [] for c in cats}
    for frag in dist.variants(rel):
        for c in cats:
            frags[c].append(rnorm(B.translate_page(frag, langs[c], cats[c], {}, [], 'x')))
    frags = {c: '\n'.join(v) for c, v in frags.items()}
    label = rel['label']
    for r in ROWS.values():
        if r.fixed is not None:
            continue
        is_js = any(l.startswith('Script:') for _, l in r.locs)
        page_locs = [p for p in B.PAGES if any(f'({p})' in l for _, l in r.locs)]
        state = any(l.startswith('Download / checkout') for _, l in r.locs)
        for c in cats:
            v = r.vals[c]
            if not v:
                r.verified[c] = False; continue
            if r.key in dist.required_keys() or r.key == 'Language':
                r.verified[c] = None; continue
            ok = False
            if is_js:
                ok = js[c].get(r.key) == v
            if not ok and (page_locs or state):
                probe = rnorm(v.replace('{version}', label))
                probe_attr = rnorm(v.replace('{version}', label).replace('"', '&quot;'))
                hay = '\n'.join(pages[c][p] for p in page_locs) + ('\n' + frags[c] if state else '')
                ok = probe in hay or probe_attr in hay
            r.verified[c] = ok


def collect_404():
    src = (ROOT / '404.html').read_text()
    secs = dict(re.findall(r'<section data-nf="(\w+)"[^>]*>(.*?)</section>', src, re.S))
    titles = dict((k, v) for k, v in re.findall(r"(\w\w): \['([^']+)'", src))
    parts = {c: [('Browser tab title', titles.get(c, ''))] +
             [('Main heading (h1)', m) for m in re.findall(r'<h1>(.*?)</h1>', secs.get(c, ''))] +
             [('Paragraph', m) for m in re.findall(r'<p>(.*?)</p>', secs.get(c, ''))] +
             [('Link text', m) for m in re.findall(r'<li><a [^>]*>(.*?)</a>', secs.get(c, ''))] for c in LANG_ORDER}
    for i, (role, en) in enumerate(parts['en']):
        r = add('404:' + en, 'ER', 'Page not found (404.html; one page holding all five languages)', role, 'Error page')
        r.fixed = True
        r.vals = {c: (parts[c][i][1] if i < len(parts[c]) else '') for c in LANG_ORDER}
        r.verified = {c: None for c in LANG_ORDER}
        r.note.append('hand-written in 404.html (not from the catalogs)')


def collect_og():
    tag = {}
    for c in LANG_ORDER:
        p = ROOT / dict((l['code'], l['path']) for l in B.LANGS)[c] / 'index.html'
        alt = re.search(r'<meta property="og:image:alt" content="([^"]*)"', p.read_text()).group(1)
        tag[c] = re.search(r'[“„«]([^”“»]+)[”“»]\s*$', html.unescape(alt)).group(1)
    r = add('og-image:tagline', 'SE', 'Social sharing image assets/og/cliptika-og-<lang>.png (rendered by tools/og-images.mjs)',
            'Slogan drawn into the 1200×630 social image under the Cliptika wordmark', 'Image text · social slogan')
    r.fixed = True
    r.vals = tag
    r.verified = {c: (ROOT / f'assets/og/cliptika-og-{c}.png').exists() or None for c in LANG_ORDER}
    r.note.append('read from each homepage og:image:alt, the same source the image renderer uses')


def collect_hardcoded():
    """English written directly in script.js, outside the catalogs: the demo-video player's button labels and its
    screen-reader description of the keys shown. Listed so nothing is omitted; the player is only live if a page has
    a [data-vplayer] video."""
    js = (ROOT / 'script.js').read_text()
    live = any('data-vplayer' in (ROOT / p).read_text() for p in B.PAGES)
    items = []
    m = re.search(r"const LABEL = \{([^}]*)\}", js)
    if m:
        for word in dict.fromkeys(re.findall(r":\s*'([^']+)'", m.group(1))):
            items.append((word, 'Demo-video play button label (also prefixed to its aria-label)'))
    m = re.search(r"textContent = '(Keyboard shortcuts shown in this demo: )'", js)
    if m:
        items.append((m.group(1) + '{shortcuts}.', 'Screen-reader description of the keys shown in a demo video'))
    for name in ('MODS', 'KEY_SPEAK'):
        m = re.search(name + r' = \{([^}]*)\}', js)
        if m:
            for word in re.findall(r":\s*'([^']+)'", m.group(1)):
                items.append((word, 'Key name read aloud in the screen-reader description of demo videos'))
    for en, role in items:
        r = add('hardcoded:' + en, 'NV' if live else 'ER', 'script.js demo-video player (built at runtime)', role,
                'Accessibility' if 'screen-reader' in role else 'UI')
        r.fixed = True
        r.dormant = not live
        r.vals = {'en': en, 'he': '', 'de': '', 'es': '', 'ru': ''}
        r.verified = {c: (None if not live else False) for c in LANG_ORDER if c != 'en'}
        r.note.append('HARDCODED IN ENGLISH (script.js, no L())' + ('' if live else
                      ': NOT SHOWN on the current site (no page has a demo video); translate only if video demos return'))


def collect_notes(folder):
    if not folder or not Path(folder).is_dir():
        return None
    base = Path(folder)
    found = sorted(base.glob('Cliptika-*.html'))
    stems = sorted({re.sub(r'\.(de|he|es|ru)$', '', p.stem) for p in found})
    for stem in stems:
        items = {}
        for c in LANG_ORDER:
            f = base / (stem + ('' if c == 'en' else f'.{c}') + '.html')
            clean = dist.clean_notes(f.read_text()) if f.exists() else ''
            items[c] = [x.strip() for x in re.findall(r'<(?:li|p)>(.*?)</(?:li|p)>', clean, re.S)]
        for i, en in enumerate(items['en']):
            r = add(f'notes:{stem}:{i}', 'RH', f'Release History › {stem} release notes (item {i + 1})',
                    'Release note item (signed in-app notes, shown on Release History after launch)',
                    'Release information · APP-OWNED')
            r.fixed = True
            r.vals = {c: (items[c][i] if i < len(items[c]) else '') for c in LANG_ORDER}
            r.verified = {c: None for c in LANG_ORDER}
            r.note.append('APP-OWNED: signed with the app update; corrections go to the app team, not the website catalogs')
    return base


# ---------- output ----------

def finalize():
    order = [s for s, _ in SHEETS]
    for r in ROWS.values():
        hints = [s for s, _ in r.locs]
        r.sheet = 'NV' if 'NV' in hints and len(hints) > 1 else hints[0]
        if r.sheet == 'NV' and len(r.locs) > 1 and r.types and r.types[0].startswith('Metadata'):
            r.sheet = 'SE'
    buckets = {s: [] for s in order}
    for r in ROWS.values():
        buckets[r.sheet].append(r)
    page_rank = {p: i for i, p in enumerate(B.PAGES)}

    def rank(r):
        loc = r.locs[0][1]
        p = next((i for pg, i in page_rank.items() if f'({pg})' in loc), 99)
        return (p, 0 if loc.startswith(tuple(PAGE_TITLE.values())) else 1)
    for s in order:
        buckets[s].sort(key=rank)   # stable: keeps page order within a page
        for i, r in enumerate(buckets[s], 1):
            r.id = f'{s}-{i:04d}'
    return buckets


def status(r):
    out = []
    miss = [] if r.dormant else [c for c in LANG_ORDER if c != 'en' and not r.vals.get(c)]
    if miss:
        out.append('MISSING: ' + ', '.join(miss))
    bad = [c for c in LANG_ORDER if c != 'en' and r.vals.get(c) and r.verified.get(c) is False]
    if bad:
        out.append('NOT FOUND IN RENDERED OUTPUT: ' + ', '.join(bad))
    same = [c for c in LANG_ORDER if c != 'en' and r.vals.get(c) and r.vals.get(c) == r.vals.get('en')]
    if same:
        out.append('same as English: ' + ', '.join(same) + ' (brand/code/sample? check)')
    out += r.note
    return '; '.join(out) or 'OK'


COLS = ['Page / Section', 'String ID', 'Context / Purpose', 'English', 'Hebrew', 'German', 'Spanish', 'Russian',
        'Content type', 'Status / notes', 'Used in', 'Key']
WIDTHS = [34, 10, 30, 46, 46, 46, 46, 46, 20, 30, 7, 12]


def cells(r):
    locs = [l for _, l in r.locs]
    shown = '\n'.join(locs[:8]) + (f'\n… and {len(locs) - 8} more' if len(locs) > 8 else '')
    key = hashlib.sha1(r.key.encode()).hexdigest()[:10]
    return [shown, r.id, ' / '.join(r.roles), r.vals.get('en', ''), r.vals.get('he', ''), r.vals.get('de', ''),
            r.vals.get('es', ''), r.vals.get('ru', ''), ' / '.join(r.types), status(r), len(locs), key]


def summary(buckets):
    allrows = [r for s in buckets.values() for r in s]
    t = [['Cliptika website localization review'], [],
         ['What this is', 'Every customer-facing string of cliptika.app in English, Hebrew, German, Spanish and Russian, '
          'exported from the final generated website (tools/l10n_export.py). One row per unique English string; '
          '"Page / Section" lists every place it is used.'],
         ['How to edit', 'Change only the Hebrew/German/Spanish/Russian cells (or English, if the source needs a fix). Keep '
          'inline tags (<strong>, <kbd>, <a …>, <span class="pro">), entities (&amp;) and placeholders ({0}, {version}, '
          '{day}, {year}, {n}) exactly. Rows are matched back by the English text and the Key column.'],
         ['Legal text', 'Rows whose Content type starts with LEGAL (sheet "Privacy and Terms") are legal wording, not '
          'marketing copy. The Terms are an unapproved draft.'],
         ['App-owned text', 'Rows marked APP-OWNED (signed release notes) and quoted app labels follow the app; corrections '
          'there go to the app team.'],
         ['Hebrew', 'The clipboard is "לוח ההעתקה". Some cells contain an invisible word joiner (U+2060) after "ב-"/"ל-" '
          'before a Latin word; keep it.'],
         ['Verification', 'Each translation was looked up in the generated output it is shown in (localized page, '
          'download/checkout state, or i18n/<lang>.js). "NOT FOUND IN RENDERED OUTPUT" would flag a mismatch.'],
         [], ['Coverage by language', 'Unique strings', 'Translated', 'Missing', 'Same as English (check)',
              'Verified in rendered output', 'Not checkable (generated values, 404, app notes)']]
    live = [r for r in allrows if not r.dormant]
    for c in LANG_ORDER:
        n = len(live)
        tr = sum(1 for r in live if r.vals.get(c))
        same = sum(1 for r in allrows if c != 'en' and r.vals.get(c) and r.vals.get(c) == r.vals.get('en'))
        ver = sum(1 for r in allrows if c != 'en' and r.verified.get(c) is True) if c != 'en' else tr
        nck = sum(1 for r in allrows if c != 'en' and r.vals.get(c) and r.verified.get(c) is None) if c != 'en' else 0
        t.append([LANG_NAME[c], n, tr, n - tr, same if c != 'en' else '', ver, nck])
    bad = sum(1 for r in allrows for c in LANG_ORDER if c != 'en' and r.vals.get(c) and r.verified.get(c) is False)
    t.append(['Translations not found in rendered output', bad])
    t.append(['Not shown on the current site (dormant script text, not counted above)', len(allrows) - len(live)])
    t += [[], ['Strings by sheet', 'Unique strings', 'Missing (any language)', 'Legal rows']]
    for s, title in SHEETS:
        rs = buckets[s]
        t.append([title, len(rs), sum(1 for r in rs if not r.dormant and any(not r.vals.get(c) for c in LANG_ORDER)),
                  sum(1 for r in rs if any(x.startswith('LEGAL') for x in r.types))])
    return t


def col_letter(i):
    s = ''
    while i:
        i, m = divmod(i - 1, 26); s = chr(65 + m) + s
    return s


BAD = re.compile('[\x00-\x08\x0b\x0c\x0e-\x1f￾￿]')


def xcell(ref, v, style):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return f'<c r="{ref}" s="{style}"><v>{v}</v></c>'
    v = BAD.sub('', str(v))
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{escape(v)}</t></is></c>'


def sheet_xml(rows, widths, header=True, styles=None):
    out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
           'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">']
    if header:
        out.append('<sheetViews><sheetView workbookViewId="0"><pane xSplit="2" ySplit="1" topLeftCell="C2" activePane="bottomRight" '
                   'state="frozen"/><selection pane="bottomRight" activeCell="C2" sqref="C2"/></sheetView></sheetViews>')
    else:
        out.append('<sheetViews><sheetView workbookViewId="0"/></sheetViews>')
    out.append('<sheetFormatPr defaultRowHeight="15"/><cols>' +
               ''.join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, w in enumerate(widths, 1)) + '</cols>')
    out.append('<sheetData>')
    for ri, rr in enumerate(rows, 1):
        cs = []
        for ci, v in enumerate(rr, 1):
            st = styles(ri, ci, rr) if styles else (1 if (header and ri == 1) else 2)
            cs.append(xcell(f'{col_letter(ci)}{ri}', v, st))
        out.append(f'<row r="{ri}">' + ''.join(cs) + '</row>')
    out.append('</sheetData>')
    if header and rows:
        out.append(f'<autoFilter ref="A1:{col_letter(len(rows[0]))}{len(rows)}"/>')
    out.append('<pageMargins left="0.5" right="0.5" top="0.5" bottom="0.5" header="0.3" footer="0.3"/></worksheet>')
    return ''.join(out)


STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
          '<fonts count="3"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font>'
          '<font><b/><sz val="14"/><name val="Calibri"/></font></fonts>'
          '<fills count="5"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
          '<fill><patternFill patternType="solid"><fgColor rgb="FFDDE3EA"/><bgColor indexed="64"/></patternFill></fill>'
          '<fill><patternFill patternType="solid"><fgColor rgb="FFFDE2E1"/><bgColor indexed="64"/></patternFill></fill>'
          '<fill><patternFill patternType="solid"><fgColor rgb="FFFFF4D6"/><bgColor indexed="64"/></patternFill></fill></fills>'
          '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
          '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
          '<cellXfs count="7">'
          '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
          '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>'
          '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>'
          '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment horizontal="right" vertical="top" wrapText="1" readingOrder="2"/></xf>'
          '<xf numFmtId="0" fontId="0" fillId="3" borderId="0" xfId="0" applyFill="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>'
          '<xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
          '<xf numFmtId="0" fontId="0" fillId="4" borderId="0" xfId="0" applyFill="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>'
          '</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')


def row_style(ri, ci, rr):
    if ri == 1:
        return 1
    if ci in (5, 6, 7, 8) and rr[ci - 1] == '':
        return 4                                   # missing translation: red
    if ci == 9 and str(rr[8]).startswith('LEGAL'):
        return 6                                   # legal wording: amber
    if ci == 5:
        return 3                                   # Hebrew: right-to-left
    return 2


def write_xlsx(buckets, summ):
    names = ['Coverage summary'] + [t for _, t in SHEETS]
    sheets = [sheet_xml(summ, [40, 90, 14, 12, 22, 26, 34], header=False,
                        styles=lambda ri, ci, rr: 5 if ri == 1 else (1 if rr and rr[0] in (
                            'Coverage by language', 'Strings by sheet') else 2))]
    for s, _ in SHEETS:
        sheets.append(sheet_xml([COLS] + [cells(r) for r in buckets[s]], WIDTHS, styles=row_style))
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
          '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
          + ''.join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                    for i in range(1, len(sheets) + 1)) + '</Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
    defined = ''.join(f'<definedName name="_xlnm._FilterDatabase" localSheetId="{i}" hidden="1">\'{escape(n)}\'!$A$1:$L${len(buckets[s]) + 1}</definedName>'
                      for i, ((s, _), n) in enumerate(zip(SHEETS, names[1:]), 1))
    wb = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
          + ''.join(f'<sheet name="{escape(n[:31])}" sheetId="{i}" r:id="rId{i}"/>' for i, n in enumerate(names, 1))
          + f'</sheets><definedNames>{defined}</definedNames></workbook>')
    wrels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
             + ''.join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
                       for i in range(1, len(sheets) + 1))
             + f'<Relationship Id="rId{len(sheets) + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
    with zipfile.ZipFile(OUT_XLSX, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in [('[Content_Types].xml', ct), ('_rels/.rels', rels), ('xl/workbook.xml', wb),
                           ('xl/_rels/workbook.xml.rels', wrels), ('xl/styles.xml', STYLES)] + \
                          [(f'xl/worksheets/sheet{i}.xml', x) for i, x in enumerate(sheets, 1)]:
            zi = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data)


def write_csv(buckets):
    with open(OUT_CSV, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['Sheet'] + COLS)
        for s, title in SHEETS:
            for r in buckets[s]:
                w.writerow([title] + cells(r))


def main():
    args = sys.argv[1:]
    notes = Path(args[args.index('--notes') + 1]) if '--notes' in args else DEFAULT_NOTES
    collect_pages()
    collect_states()
    collect_js()
    cats = catalog_rows()
    verify(cats)
    collect_404()
    collect_og()
    collect_hardcoded()
    used_notes = collect_notes(notes)
    buckets = finalize()
    summ = summary(buckets)
    if used_notes:
        summ.insert(8, ['Release notes', f'Read from {used_notes} (the app\'s signed notes; app-owned).'])
    else:
        summ.insert(8, ['Release notes', 'Not included: no release-stage notes folder found (pass --notes DIR).'])
    write_xlsx(buckets, summ)
    write_csv(buckets)
    total = sum(len(v) for v in buckets.values())
    bad = [(r.id, c) for v in buckets.values() for r in v for c in LANG_ORDER
           if c != 'en' and r.vals.get(c) and r.verified.get(c) is False]
    miss = {c: sum(1 for v in buckets.values() for r in v if not r.dormant and not r.vals.get(c)) for c in LANG_ORDER}
    print(f'{total} unique strings; missing per language: {miss}; not found in rendered output: {len(bad)}')
    for x in bad[:20]:
        print('  NOT RENDERED', x)
    print(f'wrote {OUT_XLSX.name} and {OUT_CSV.name}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
