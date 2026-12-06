# Cliptika 0.8.0 — App Store screenshot production plan

Status, 2026-12-04:
- **17 of 50 frames are rendered** in `~/Documents/Cliptika-Launch-Prep/0.8.0-screenshots/frames/` by `screenshot-kit/gen080.py`:
  - en/de/he frames 01, 05, 08 and 09, from the genuine 0.7.0 raw captures; the UI of these surfaces is unchanged in 0.8;
  - frame 10 in all five languages.
- **33 frames are pending genuine captures** from Codex's VM. The request is in `screenshot-kit/README.md`.
- Captions now come from the website's reviewed catalogs, so the listing matches the site. This replaces the draft caption table below, so the es/ru caption review is no longer needed. It is built on the frame table in `APP_STORE_METADATA_0.8.0.md`, under "Premium screenshot strategy".

## Pricing rule (2026-12-06)

No App Store frame or metadata field may reference pricing, including "Free forever", free uses, "Upgrade to Pro" or "Get Pro…", in any language. Captures showing such in-app UI are held back by `REJECTED` in `gen080.py` and recaptured (see `CAPTURE_REQUEST_2_FOR_CODEX.md` in Launch-Prep), never cropped.

## How frames are made (same method as the shipped 0.7.0 set)

- **Real app UI only.** UI comes from live captures of the frozen candidate C review build (`qv-rc-0.8.0-c`, CFBundleVersion 15.8.1, isolated bundle ID). Captions, wallpaper and chips are composited offline at 2880×1800 sRGB, 8-bit, with no alpha.
- **No staging seam.** The app has no screenshot-staging code path. An earlier draft mentioned `CliptikaScreenshotStaging`, which does not exist. None will be added for 0.8.0.
- **Captured in the Codex VM, not on the host.** No GUI or clipboard automation runs on the owner's Mac. Sample data is synthetic: a sales table, an order flow, tracking URLs, three test screenshots and a test folder. None of it is personal.
- **Each capture runs in its own locale.** The app is relaunched with `-AppleLanguages (xx)` for each of en, de, he, es and ru. Hebrew compositions mirror, while code, URLs and shortcuts stay LTR.
- **Frames 5–9:** re-capture localized where the 0.7.0 approach did, as in `Cliptika-0.7.0-Dev/docs/0.7.0/launch/SCREENSHOTS.md`. English-UI fallbacks are allowed only where 0.7.0 used them, and only if the UI is unchanged in 0.8.

## Captures needed (per locale)

| # | Capture | Setup |
|---|---|---|
| 1 | Menu bar window with history | Synthetic history of 8–10 mixed items |
| 2 | Smart Paste over a copied table, Instant Chart card | Copy a 6-row, 2-column sales table from Numbers or TextEdit. Free type is Bar, palette Accent |
| 3 | Expanded Editor with an order flow | Copy about 8 numbered steps containing one decision. ≤ 25 steps, so Free |
| 4 | Editor table editing plus the pasted result | Fix one value; then paste the image into Pages or TextEdit |
| 5 | Smart Paste Clean URL Before/After | Use a URL with utm_* and fbclid parameters |
| 6 | Lens inserting a Text Template | One of the 3 Free templates |
| 7 | Capture Stack Review with 3 shots | Use the Free limit of 3 |
| 8 | History browser with filters | Synthetic history |
| 9 | Organize Folder preview with Undo | Use a synthetic folder |
| 10 | Toolkit: the four pillars | Vector composition of the site's reviewed pillar lines. No pricing (0.7 review feedback, 2026-12-06): the Free/Pro comparison stays on the website |

## Captions

Sources and review status:
- Frame 1 uses the app's own catalog string, already reviewed in all five languages.
- The other en/de/he captions are drafts by Claude.
- **The es and ru captions are drafts. They need Codex editorial review before any frame is rendered**, under the same rule as the app catalog.

| # | en | de | he | es (needs review) | ru (needs review) |
|---|---|---|---|---|---|
| 1 | Make more of what you copy. | Machen Sie mehr aus dem, was Sie kopieren. | עושים יותר עם מה שמעתיקים. | Saca más partido a lo que copias. | Больше возможностей для того, что вы копируете. ¹ |
| 2 | Copy a table. Paste a chart. | Tabelle kopieren. Diagramm einsetzen. | מעתיקים טבלה. מדביקים תרשים. | Copia una tabla. Pega un gráfico. | Скопируйте таблицу. Вставьте диаграмму. |
| 3 | Steps become a flow. | Aus Schritten wird ein Ablauf. | שלבים הופכים לתרשים זרימה. | Los pasos se convierten en un flujo. | Шаги превращаются в схему. |
| 4 | Edit it. Then paste anywhere. | Bearbeiten. Dann überall einsetzen. | עורכים, ומדביקים בכל מקום. | Edítalo y pégalo donde quieras. | Отредактируйте и вставьте куда угодно. |
| 5 | Paste the link, not the tracking. | Den Link einsetzen, nicht das Tracking. | מדביקים את הקישור, בלי המעקב. | Pega el enlace, sin el rastreo. | Вставляйте ссылку без отслеживания. |
| 6 | Insert what you need, where you type. | Einfügen, was Sie brauchen – wo Sie tippen. | מוסיפים את מה שצריך, איפה שמקלידים. | Inserta lo que necesitas donde escribes. | Вставляйте нужное там, где печатаете. |
| 7 | Several screenshots, one paste. | Mehrere Bildschirmfotos, einmal einsetzen. | כמה צילומי מסך, הדבקה אחת. | Varias capturas, un solo pegado. | Несколько снимков — одна вставка. |
| 8 | Everything you copied, searchable. | Alles Kopierte, durchsuchbar. | כל מה שהעתקתם, זמין לחיפוש. | Todo lo que copiaste, con búsqueda. | Всё скопированное — с поиском. |
| 9 | See where your files will go. | Sehen, wohin Ihre Dateien kommen. | רואים לאן הקבצים יעברו. | Mira adónde irán tus archivos. | Посмотрите, куда попадут файлы. |
| 10 | Make more of what you copy. | Machen Sie mehr aus dem, was Sie kopieren. | יותר אפשרויות עם מה שהעתקתם. | Saca más partido a lo que copias. | Больше возможностей для всего, что вы копируете. |

¹ **Open consistency item for Codex.** In Russian, the app says «…для того, что вы копируете», while the website's meta text says «…для всего, что вы копируете». Both are reviewed. One wording should be chosen for all three surfaces (app, site and listing). If the app wording changes, candidate C must be rebuilt.

## Acceptance (same QA as 0.7.0)

- 50 exports in slot order: 10 frames × 5 locales, each 2880×1800, distinct, sRGB, no alpha.
- Captions are ≥ 64 pt with a contrast ratio ≥ 4.5:1. Pro is always shown by the word "Pro", never by color alone.
- Every claimed limit is checked against code at the frozen tag.
- Contact sheets cover each locale plus a combined overview.
- Nothing is uploaded to App Store Connect. Upload is the owner's step.
