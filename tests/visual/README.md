# Visual QA (headless, no GUI)

Renders every page in English, Deutsch and עברית in headless Google Chrome over the DevTools protocol and measures what a
reader would see. Nothing is deployed from here.

```
python3 tools/serve-local.py 4873          # in another terminal
cd tests/visual
OUT=/tmp/l10n SCHEMES=light,dark SHOTS=1 SCRATCH=/tmp/l10n node --experimental-websocket cdp.mjs audit.mjs
python3 summ.py /tmp/l10n/audit.json       # issues German/Hebrew have that English (same page, width, scheme) does not
OUT=/tmp/l10n SEC="he:index:1280,de:lens:390:dark" SCRATCH=/tmp/l10n node --experimental-websocket cdp.mjs sec.mjs   # one PNG per section
```

`audit.mjs` checks 8 pages × 6 widths (375, 390, 768, 1024, 1280, 1440) × light/dark for: ellipsized or clipped text,
text escaping its box or a clipping ancestor, overlapping text, headings that wrap to more lines than English, and
one-word last lines. Line-count and overlap findings include known noise (icon/text baselines, rows hidden inside the
cropped phone demo), so review the per-section screenshots before acting on them. Numbers alone are not acceptance:
look at the screenshots.
