#!/usr/bin/env python3
"""Summarize audit.json: issues per language that English (same page/width) does not have; heading line growth."""
import json, sys, re, collections
a = json.load(open(sys.argv[1]))
detail = '-v' in sys.argv
def norm(s): return re.sub(r'[:"].*$', '', s)
out = collections.defaultdict(lambda: collections.defaultdict(list))
for key, r in a.items():
    lang, page, w, scheme = key.split('|')
    en = a.get(f'en|{page}|{w}|{scheme}', {})
    for kind in ('clipped', 'escaped', 'overlap', 'orphans'):
        base = set(en.get(kind, [])) if lang != 'en' else set()
        basen = {norm(x) for x in base}
        for x in r[kind]:
            if lang != 'en' and norm(x) in basen: continue
            out[lang][kind].append(f'{page}@{w}{"" if scheme=="light" else "/"+scheme}: {x}')
    if lang != 'en' and en:
        eh = {re.sub(r' L\d+:.*', '', h) + '#' + str(i): int(re.search(r' L(\d+):', h).group(1)) for i, h in enumerate(en['headings'])}
        for i, h in enumerate(r['headings']):
            k = re.sub(r' L\d+:.*', '', h) + '#' + str(i); n = int(re.search(r' L(\d+):', h).group(1))
            if k in eh and n > eh[k]: out[lang]['more lines'].append(f'{page}@{w}: {h} (en L{eh[k]})')
    if r.get('errors'): out[lang]['errors'] += [f'{page}@{w}: {e}' for e in r['errors']]
for lang in out:
    print(f'=== {lang}')
    for kind, xs in out[lang].items():
        uniq = collections.Counter(re.sub(r'^[^:]+: ', '', x) for x in xs)
        print(f'  {kind}: {len(xs)} ({len(uniq)} distinct)')
        for x, c in uniq.most_common(None if detail else 40): print(f'     {c:3}× {x[:150]}')
