#!/usr/bin/env python3
"""Cliptika website localization build (never deployed itself; it writes the static pages that are).

Source of truth
  * The English pages in the site root (index.html, smart-paste.html, …) are written and edited by hand, as before.
  * i18n/languages.json lists the languages and the localized pages.
  * i18n/<code>.json is one catalog per language: { "strings": { "<English>": "<translation>" } }.
    Keys are the English text exactly as it appears in the page (inner HTML of a text block, whitespace collapsed),
    an attribute value (alt, title, aria-label, placeholder, meta descriptions) or a string the scripts pass to
    L('…') (see i18n.js). Inline markup in a key (<kbd>, <strong>, <span class="pro">, links) must appear in the
    translation with the same tags and attributes, in any order.

What it writes (all generated; do not edit by hand)
  * <code>/<page>.html for every non-default language: lang/dir on <html>, translated text and attributes, asset URLs
    pointing one level up, localized canonical / Open Graph / hreflang, the language switch.
  * i18n/<code>.js: the catalog subset the scripts use (window.CLIPTIKA_STRINGS).
  * The marked blocks in the English pages (<!-- i18n:head --> and <!-- i18n:switch -->), so English pages carry the same
    hreflang set and language switch.
  * sitemap.xml with xhtml:link alternates for every page.

Usage
  python3 tools/i18n_build.py            build
  python3 tools/i18n_build.py --check    exit 1 if a translation is missing/invalid or a generated file is stale
  python3 tools/i18n_build.py --missing de   print the missing keys for one language as a JSON object (to fill in)

Adding a language: add it to i18n/languages.json, create i18n/<code>.json (run --missing <code> for the key list),
translate, build, and add the folder to the Pages workflow file list.
"""
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import distribution as dist  # noqa: E402  (release.json → download/checkout blocks and value spans)

ROOT = Path(__file__).resolve().parents[1]
I18N = ROOT / 'i18n'
CONFIG = json.loads((I18N / 'languages.json').read_text())
SITE = CONFIG['site'].rstrip('/')
DEFAULT = CONFIG['default']
LANGS = CONFIG['languages']
PAGES = CONFIG['pages']
JS_FILES = CONFIG['scripts']

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
# Inline tags that may sit inside a translated sentence. Everything else (svg, img, button, div, …) ends a unit.
INLINE = {'a', 'abbr', 'b', 'bdi', 'br', 'code', 'del', 'em', 'i', 'ins', 'kbd', 'mark', 'q', 's', 'small', 'span',
          'strong', 'sub', 'sup', 'time', 'u', 'wbr'}
SKIP = {'script', 'style', 'svg', 'pre', 'template'}
ATTRS = ('alt', 'title', 'aria-label', 'placeholder', 'data-i18n-label')
META_KEYS = {('name', 'description'), ('property', 'og:title'), ('property', 'og:description'),
             ('property', 'og:image:alt'), ('name', 'twitter:title'), ('name', 'twitter:description'),
             ('name', 'twitter:image:alt')}
LETTER = re.compile(r'[^\W\d_]', re.UNICODE)


RELEASE = dist.load()
VERSION_SPAN = dist.VALUE_SPAN
VERSION_TEXT = re.compile(r'\bCliptika \d+\.\d+\b')


def norm(s):
    """Catalog key for a piece of English text: whitespace collapsed and version-independent (the version shown comes
    from release.json, so a new release never invalidates translations)."""
    s = re.sub(r'\s+', ' ', s).strip()
    s = VERSION_SPAN.sub(r'\1\3', s)
    return VERSION_TEXT.sub('Cliptika {version}', s)


def apply_release(src, strings=None, lang='en'):
    """Show release.json's values everywhere: the value spans (<span data-release>, data-version, data-macos,
    data-price, data-arch; see tools/distribution.py), "Cliptika X.Y" in titles and meta tags, {version} in
    translations."""
    label = RELEASE['label']
    src = dist.fill_values(src, RELEASE, strings, lang)
    head_end = src.find('</head>')
    if head_end > 0:
        src = VERSION_TEXT.sub('Cliptika ' + label, src[:head_end]) + src[head_end:]
    return src.replace('{version}', label)


class Node:
    __slots__ = ('tag', 'attrs', 's0', 's1', 'e0', 'e1', 'children', 'parent')

    def __init__(self, tag, attrs, s0, s1, parent):
        self.tag, self.attrs, self.s0, self.s1, self.parent = tag, dict(attrs), s0, s1, parent
        self.e0 = self.e1 = None
        self.children = []


class Tree(HTMLParser):
    """Element tree with exact source offsets (start tag, end tag), so text can be replaced in place."""

    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.src = src
        self.lines = [0]
        for m in re.finditer('\n', src):
            self.lines.append(m.end())
        self.root = Node('#root', [], 0, 0, None)
        self.stack = [self.root]
        self.feed(src)
        self.close()
        while len(self.stack) > 1:                          # tolerate an unclosed element at the very end
            n = self.stack.pop(); n.e0 = n.e1 = len(src)
        self.root.e0 = self.root.e1 = len(src)

    def off(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        s0 = self.off(); s1 = s0 + len(self.get_starttag_text())
        n = Node(tag, attrs, s0, s1, self.stack[-1]); self.stack[-1].children.append(n)
        if tag in VOID:
            n.e0 = n.e1 = s1
        else:
            self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        s0 = self.off(); s1 = s0 + len(self.get_starttag_text())
        n = Node(tag, attrs, s0, s1, self.stack[-1]); n.e0 = n.e1 = s1
        self.stack[-1].children.append(n)

    def handle_endtag(self, tag):
        e0 = self.off(); e1 = self.src.index('>', e0) + 1
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                while len(self.stack) > i:
                    n = self.stack.pop(); n.e0, n.e1 = (e0, e1) if n.tag == tag else (e0, e0)
                return


COMMENT = re.compile(r'<!--.*?-->', re.S)


def direct_text(n, src):
    pos = n.s1
    for c in n.children:
        if COMMENT.sub('', src[pos:c.s0]).strip():   # block markers (<!-- dist:… -->) are not text
            return True
        pos = c.e1
    return bool(n.e0 is not None and COMMENT.sub('', src[pos:n.e0]).strip())


def is_unit(n, src):
    """An inline-only block is one sentence, unless it is just a row of links (a nav): then each link is its own unit."""
    return inline_only(n) and (direct_text(n, src) or not any(c.tag == 'a' for c in n.children))


def inline_only(n):
    return all(c.tag in INLINE and c.attrs.get('translate') != 'no' and inline_only(c) for c in n.children)


def has_letters(raw):
    return bool(LETTER.search(html.unescape(re.sub(r'<[^>]+>', '', raw))))


def units(tree):
    """Yield (start, end, raw) spans to translate: whole inline-only blocks, else bare text runs between child tags."""
    src = tree.src
    out = []

    def walk(n):
        if n.tag in SKIP or n.attrs.get('translate') == 'no':
            return
        if n.tag != '#root' and n.tag not in INLINE | {'html', 'head', 'body'} and is_unit(n, src):
            raw = src[n.s1:n.e0]
            if has_letters(raw):
                out.append((n.s1, n.e0, raw))
            return
        if n.tag in INLINE and is_unit(n, src):
            raw = src[n.s1:n.e0]
            if has_letters(raw):
                out.append((n.s1, n.e0, raw))
            return
        pos = n.s1
        for c in n.children:
            gap = src[pos:c.s0]
            if has_letters(gap):
                lead = len(gap) - len(gap.lstrip()); trail = len(gap) - len(gap.rstrip())
                out.append((pos + lead, c.s0 - trail, gap.strip()))
            walk(c)
            pos = c.e1
        if n.tag != '#root' and n.e0 is not None:
            gap = src[pos:n.e0]
            if has_letters(gap):
                lead = len(gap) - len(gap.lstrip()); trail = len(gap) - len(gap.rstrip())
                out.append((pos + lead, n.e0 - trail, gap.strip()))

    walk(tree.root)
    return out


def attr_units(tree):
    """Yield (start, end, value) spans of translatable attribute values inside start tags."""
    src, out = tree.src, []

    def walk(n):
        if n.tag != '#root' and n.attrs.get('translate') != 'no':
            names = [a for a in ATTRS if n.attrs.get(a)]
            if n.tag == 'meta' and any((k, n.attrs.get(k)) in META_KEYS for k in ('name', 'property')):
                names.append('content')
            if n.tag == 'input' and n.attrs.get('type', 'text') == 'text' and n.attrs.get('value'):
                names.append('value')                       # sample text in a demo field
            tag_src = src[n.s0:n.s1]
            for a in names:
                m = re.search(r'\s' + re.escape(a) + r'="([^"]*)"', tag_src)
                if m and has_letters(m.group(1)):
                    out.append((n.s0 + m.start(1), n.s0 + m.end(1), m.group(1)))
        if n.tag in ('script', 'style') or n.attrs.get('translate') == 'no':
            return
        for c in n.children:
            walk(c)

    walk(tree.root)
    return out


TAG = re.compile(r'<(/?)([a-zA-Z][\w-]*)([^>]*)>')


def tag_signature(s):
    """Tags a translation must keep. Plain <bdi>…</bdi> may be added freely (isolates a filename or code in RTL text)."""
    return sorted(norm(m.group(0)) for m in TAG.finditer(s) if m.group(0) not in ('<bdi>', '</bdi>'))


def js_keys():
    keys = set()
    pat = re.compile(r"""\bL\(\s*(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)")""")
    for f in JS_FILES:
        for m in pat.finditer((ROOT / f).read_text()):
            raw = m.group(1) if m.group(1) is not None else m.group(2)
            keys.add(json.loads('"' + raw.replace('"', '\\"').replace("\\'", "'") + '"'))
    for name, group in CONFIG.get('scriptKeys', {}).items():
        if not name.startswith('_'):
            keys.update(group)
    return keys


def page_url(lang, page):
    prefix = lang['path']
    return f"{SITE}/{prefix}" if page == 'index.html' else f"{SITE}/{prefix}{page}"


def head_block(lang, page):
    lines = [f'<link rel="canonical" href="{page_url(lang, page)}">']
    for l in LANGS:
        lines.append(f'<link rel="alternate" hreflang="{l["hreflang"]}" href="{page_url(l, page)}">')
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{page_url(next(l for l in LANGS if l["code"] == DEFAULT), page)}">')
    lines.append(f'<meta property="og:locale" content="{lang["ogLocale"]}">')
    lines += [f'<meta property="og:locale:alternate" content="{l["ogLocale"]}">' for l in LANGS if l is not lang]
    up = '../' if lang['path'] else ''
    lines.append(f'<link rel="stylesheet" href="{up}i18n.css?v=2">')
    if lang['code'] != DEFAULT:
        lines.append(f'<script src="{up}i18n/{lang["code"]}.js?v={catalog_version(lang)}"></script>')
    lines.append(f'<script src="{up}i18n.js?v=4"></script>')
    return '<!-- i18n:head (generated by tools/i18n_build.py) -->' + ''.join(lines) + '<!-- /i18n:head -->'


def switch_block(lang, page, strings):
    t = lambda s: strings.get(s, s)
    up = '../' if lang['path'] else ''
    items = []
    for l in LANGS:
        href = up + l['path'] + page
        cur = ' aria-current="true"' if l is lang else ''
        items.append(f'<li><a href="{href}" hreflang="{l["hreflang"]}" lang="{l["hreflang"]}" data-lang="{l["code"]}"{cur}>'
                     f'<span class="ls-name">{l["name"]}</span><span class="ls-code" aria-hidden="true">{l["code"].upper()}</span></a></li>')
    label = t('Language')
    return ('<!-- i18n:switch (generated by tools/i18n_build.py) -->'
            f'<details class="lang-switch" data-lang-switch translate="no"><summary aria-label="{label}: {lang["name"]}">'
            '<svg class="ls-globe" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.2"/><path d="M1.8 8h12.4M8 1.8c1.8 1.9 2.6 3.9 2.6 6.2S9.8 12.3 8 14.2C6.2 12.3 5.4 10.3 5.4 8S6.2 3.7 8 1.8"/></svg>'
            f'<span class="ls-cur">{lang["code"].upper()}</span></summary>'
            f'<ul class="ls-menu" role="list" aria-label="{label}">{"".join(items)}</ul></details>'
            '<!-- /i18n:switch -->')


BLOCK = lambda name: re.compile(r'<!-- i18n:' + name + r' .*?<!-- /i18n:' + name + r' -->', re.S)
_catalog_versions = {}


def catalog_version(lang):
    return _catalog_versions.get(lang['code'], '1')


def place_blocks(src, lang, page, strings):
    """Put the generated head/switch blocks into a page (replacing old ones, or at their first-time spots)."""
    head = head_block(lang, page)
    src = re.sub(r'\s*<link rel="canonical"[^>]*>', '', src) if not BLOCK('head').search(src) else src
    if BLOCK('head').search(src):
        src = BLOCK('head').sub(lambda m: head, src)
    else:
        src = src.replace('</title>', '</title>\n  ' + head, 1)
    sw = switch_block(lang, page, strings)
    if BLOCK('switch').search(src):
        src = BLOCK('switch').sub(lambda m: sw, src)
    else:
        m = re.search(r'<(span|a) class="download', src)
        if not m:
            raise SystemExit(f'{page}: no header download element to place the language switch before')
        src = src[:m.start()] + sw + src[m.start():]
    return src


def rewrite_urls(src, lang):
    if not lang['path']:
        return src
    up = '../'

    def fix(m):
        url = m.group(2)
        if not url or re.match(r'^(?:[a-z][a-z0-9+.-]*:|#|/|\.\./)', url):
            return m.group(0)
        path = re.split(r'[?#]', url, maxsplit=1)[0]
        if path in PAGES:                                   # a localized page exists next to this one
            return m.group(0)
        return f'{m.group(1)}{up}{url}"'
    return re.sub(r'(\s(?:href|src|poster)=")([^"]*)"', fix, src)


def localize_meta(src, lang, page):
    src = re.sub(r'<html[^>]*>', f'<html lang="{lang["hreflang"]}" dir="{lang["dir"]}"' + (' data-site-root="../"' if lang['path'] else '') + '>', src, count=1)
    src = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + page_url(lang, page) + m.group(2), src)
    # localized social card (tools/og-images.mjs renders one per language with the translated tagline)
    if (ROOT / 'assets' / 'og' / f'cliptika-og-{lang["code"]}.png').exists():
        src = src.replace('assets/og/cliptika-og-en.png', f'assets/og/cliptika-og-{lang["code"]}.png')
    return src


def translate_page(src, lang, strings, missing, invalid, page):
    tree = Tree(src)
    spans = []
    for s0, s1, raw, is_attr in [u + (False,) for u in units(tree)] + [u + (True,) for u in attr_units(tree)]:
        key = norm(raw)
        if key not in strings:
            missing.setdefault(key, page); continue
        value = strings[key]
        if tag_signature(value) != tag_signature(key):
            invalid.append((page, key, value)); continue
        spans.append((s0, s1, value.replace('"', '&quot;') if is_attr else value))
    spans.sort()
    out, pos = [], 0
    for s0, s1, v in spans:
        if s0 < pos:
            continue
        out.append(src[pos:s0]); out.append(v); pos = s1
    out.append(src[pos:])
    return ''.join(out)


def sitemap():
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    default = next(l for l in LANGS if l['code'] == DEFAULT)
    for page in PAGES:
        if page == 'terms.html' and not dist.terms_approved(RELEASE):   # draft Terms: not deployed, not listed
            continue
        for l in LANGS:
            lines.append(f'  <url><loc>{page_url(l, page)}</loc>')
            for a in LANGS:
                lines.append(f'    <xhtml:link rel="alternate" hreflang="{a["hreflang"]}" href="{page_url(a, page)}"/>')
            lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{page_url(default, page)}"/></url>')
    lines.append('</urlset>')
    return '\n'.join(lines) + '\n'


def load_catalog(code):
    p = I18N / f'{code}.json'
    return json.loads(p.read_text())['strings'] if p.exists() else {}


def build(check=False, missing_for=None):
    import hashlib
    outputs, problems = {}, []
    jskeys = js_keys()
    catalogs = {l['code']: load_catalog(l['code']) for l in LANGS if l['code'] != DEFAULT}
    for l in LANGS:
        if l['code'] in catalogs:
            js = {k: catalogs[l['code']][k] for k in sorted(jskeys) if k in catalogs[l['code']]}
            body = ('/* Generated by tools/i18n_build.py from i18n/' + l['code'] + '.json. Do not edit. */\n'
                    'window.CLIPTIKA_STRINGS = ' + json.dumps(js, ensure_ascii=False, indent=0) + ';\n')
            _catalog_versions[l['code']] = hashlib.sha1(body.encode()).hexdigest()[:8]
            outputs[I18N / f"{l['code']}.js"] = body
    default = next(l for l in LANGS if l['code'] == DEFAULT)
    report = {}
    for page in PAGES:
        en_src = dist.apply_blocks((ROOT / page).read_text(), RELEASE)
        en_out = apply_release(place_blocks(en_src, default, page, {}))
        outputs[ROOT / page] = en_out
        for l in LANGS:
            if l['code'] == DEFAULT:
                continue
            strings = catalogs[l['code']]
            missing, invalid = report.setdefault(l['code'], ({}, []))
            src = place_blocks(en_out, l, page, strings)
            src = translate_page(src, l, strings, missing, invalid, page)
            src = localize_meta(src, l, page)
            src = rewrite_urls(src, l)
            outputs[ROOT / l['path'] / page] = apply_release(src, strings, l['code'])
    outputs[ROOT / 'sitemap.xml'] = sitemap()
    problems += [f'distribution: {p}' for p in dist.validate(RELEASE) + dist.validate_history(RELEASE, dist.load_history())]
    for l in LANGS:   # every download/checkout state must be translated before the owner switches to it
        if l['code'] == DEFAULT:
            continue
        missing, invalid = report.setdefault(l['code'], ({}, []))
        for frag in dist.variants(RELEASE):
            translate_page(frag, l, catalogs[l['code']], missing, invalid, 'dist:states')
        for k in dist.required_keys():
            if k not in catalogs[l['code']]:
                missing.setdefault(k, 'dist:values')
        if 'Language' not in catalogs[l['code']]:   # the language menu's accessible label (switch_block)
            missing.setdefault('Language', 'switch')
    for code, (missing, invalid) in report.items():
        for k in sorted(jskeys):
            if k not in catalogs[code]:
                missing.setdefault(k, 'script')
            elif tag_signature(catalogs[code][k]) != tag_signature(k) or set(re.findall(r'\{\d\}', k)) != set(re.findall(r'\{\d\}', catalogs[code][k])):
                invalid.append(('script', k, catalogs[code][k]))
        for k, v in catalogs[code].items():   # named placeholders ({version}) must survive translation untouched
            if sorted(re.findall(r'\{\w*\}', k)) != sorted(re.findall(r'\{\w*\}', v)):
                invalid.append(('catalog', k, v))
        if missing:
            problems.append(f'{code}: {len(missing)} missing translations')
        for page, k, v in invalid:
            problems.append(f'{code}: markup/placeholder mismatch in {page}: {k!r} -> {v!r}')
    if missing_for:
        print(json.dumps({k: '' for k in report[missing_for][0]}, ensure_ascii=False, indent=1))
        return 0
    stale = [p for p, s in outputs.items() if not p.exists() or p.read_text() != s]
    if check:
        for p in stale:
            problems.append(f'stale generated file: {p.relative_to(ROOT)} (run python3 tools/i18n_build.py)')
        used = used_keys(outputs, jskeys)
        unused = {c: [k for k in cat if k not in used] for c, cat in catalogs.items()}
        for c, ks in unused.items():
            if ks:
                print(f'NOTE {c}: {len(ks)} catalog entries no longer used: {ks[:5]}…')
        for p in problems:
            print('FAIL', p)
        print('PASS i18n build is complete and current' if not problems else f'{len(problems)} problem(s)')
        return 1 if problems else 0
    for p in stale:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(outputs[p])
    for p in problems:
        print('WARN', p)
    print(f'wrote {len(stale)} file(s); {len(PAGES)} pages × {len(LANGS)} languages')
    return 1 if problems else 0


def used_keys(outputs, jskeys):
    used = set(jskeys) | dist.required_keys()
    for frag in dist.variants(RELEASE):
        tree = Tree(frag)
        used |= {norm(r) for _, _, r in units(tree) + attr_units(tree)}
    for page in PAGES:
        tree = Tree(outputs[ROOT / page])
        used |= {norm(r) for _, _, r in units(tree) + attr_units(tree)}
    return used


if __name__ == '__main__':
    args = sys.argv[1:]
    if args[:1] == ['--missing']:
        sys.exit(build(missing_for=args[1]))
    sys.exit(build(check='--check' in args))
