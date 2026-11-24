#!/usr/bin/env python3
"""Measure every field in APP_STORE_METADATA_0.7.0.md against Apple's limits (characters; keywords in UTF-8 bytes)."""
import re, sys
from pathlib import Path
LIMITS = {'Name': 30, 'Subtitle': 30, 'Promotional text': 170, 'Keywords': 100, 'Description': 4000, "What's New in 0.7.0": 4000}
doc = Path(__file__).with_name('APP_STORE_METADATA_0.7.0.md').read_text()
fail = 0
for lang, field, body in re.findall(r'^#### (\w\w) · ([^\n]+)\n```\n(.*?)\n```', doc, re.S | re.M):
    limit = LIMITS[field]
    n = len(body.encode('utf-8')) if field == 'Keywords' else len(body)
    unit = 'bytes' if field == 'Keywords' else 'chars'
    extra = ''
    if field == 'Keywords':
        words = body.split(',')
        extra = ' spaces-after-comma!' if any(w != w.strip() for w in words) else ''
    ok = n <= limit and (field != 'Name' or n >= 2) and not extra
    fail += not ok
    print(f"{'OK ' if ok else 'BAD'} {lang} {field:20} {n:5} / {limit} {unit}{extra}")
sys.exit(1 if fail else 0)
