# 0.8.0 App Store screenshot kit

- `gen080.py` renders the frames (2880×1800, 10 per locale) from genuine captures. It uses the site's reviewed catalogs for every caption and pillar line. No frame references pricing; captures with upsell UI are listed in `REJECTED` and reported, never rendered.
- `make_fixtures.mjs` writes the per-locale sample data that the captures are taken with.
- Frames are rendered outside git, in `~/Documents/Cliptika-Launch-Prep/0.8.0-screenshots/`, as `frames/<lang>/NN.png` plus `frames/contact-sheet.png`.

```bash
python3 gen080.py --captures ~/Documents/Cliptika-Launch-Prep/0.8.0-screenshots/captures --out ~/Documents/Cliptika-Launch-Prep/0.8.0-screenshots/frames
```

A missing capture leaves its frame **pending**. No mock UI is ever drawn in its place.

## Capture request for Codex (VM, candidate C review build, per locale en/de/he/es/ru)

**Environment:** the C build (`qv-rc-0.8.0-c` = `c65bb71`).
- Light appearance.
- Plain wallpaper.
- Do Not Disturb on.
- App language set to the locale with `-AppleLanguages (xx)`. Hebrew runs in RTL.

**Sample data:** use `fixtures/<lang>/`. No personal data.

**Output:** window-only captures (`screencapture -o -l <windowID>`, with the shadow omitted; the kit adds its own). Save them as `captures/<lang>/<slot>.png` at backing scale 2×.

| Slot | Capture | How |
|---|---|---|
| 02 | Smart Paste over TextEdit, showing the Instant Chart card | Copy `chart.tsv`, press ⌥V |
| 03 | Expanded Editor, Instant Flow | Copy `flow.txt`, ⌥V, then Edit |
| 04 | Expanded Editor, Instant Chart, table editor with one cell selected | Copy `chart.tsv`, ⌥V, then Edit. Set the title from `chart-title.txt`. Use Bar, palette Accent (Free) |
| 06 | Lens inserting a Text Template | One of the 3 Free templates |
| 07 | Capture Stack Review with 3 screenshots | The Free limit is 3 |
| 01, 05, 08, 09 for **es/ru** | Menu bar window, Smart Paste Clean URL, Clipboard Library, Organize Folder preview | Same scenes as the 0.7.0 en/de/he raw captures in `0.7.0-screenshots/raw-captures` |
| 08 for **de** (required) | Clipboard Library | Replaces the 0.7.0 German capture, which still shows the English labels "All Time", "Newest First" and "Just now" |

Then rerun `gen080.py`. Frame 10 needs no capture.

The full request, which is authoritative, is . It covers 34 files, a manifest and provenance.
