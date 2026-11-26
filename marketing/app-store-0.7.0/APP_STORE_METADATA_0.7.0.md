# Cliptika 0.7.0 — App Store Connect metadata (en · de · he)

Status: **DRAFT for owner review. Nothing has been entered in App Store Connect.** 0.6.0 Build 22 (in review) is untouched.
Not deployed: the Pages workflow copies an explicit file list; `marketing/` is never published.

Sources reviewed first (not modified): `Cliptika_Claude_Redesign/APP_STORE_METADATA_0.6.0.md` (0.6.0 listing draft and
counting method), app repo `docs/0.7.0/RELEASE_MATERIALS.md` (0.7.0 What's New drafts, de draft, D-61 requirement),
`docs/0.7.0/DECISIONS.md` (D-45 Screenshot Model D, D-48 German, D-58 OCR languages, D-61 macOS 15, D-68 macOS 15.2),
`CLIPTIKA_0.6.0_LAUNCH_MASTER.md` (fields as actually set for 0.6.0: name "Cliptika", subtitle "Clipboard, Smarter on Mac",
privacy/support/marketing URLs), the 0.6.0 screenshot set `Cliptika_Claude_Redesign/01…10` (uploaded 2026-11-19).

## Apple limits (checked 2026-11-24, App Store Connect Help)

| Field | Limit | Notes |
|---|---|---|
| Name | 2–30 characters | per localization |
| Subtitle | ≤ 30 characters | per localization |
| Promotional text | ≤ 170 characters | changeable without a new version |
| Description | ≤ 4000 characters | |
| Keywords | ≤ 100 **bytes** | comma-separated; Hebrew letters and „ä ö ü ß“ are 2 bytes each in UTF-8 |
| What's New | ≤ 4000 characters | shown because 0.6.0 will be the first public version |
| Support / Marketing URL | full URL with protocol | |
| Mac screenshots | 16:10: 1280×800, 1440×900, 2560×1600 or 2880×1800; up to 10 per localization | no caption field: captions live inside the image |

Localizations: App Store Connect lists **German** (default for Germany, Austria, Switzerland) and **Hebrew** (Israel's
storefront defaults to English (U.K.) with Hebrew as an additional language). Add both as localizations of the app record.
Counts in brackets were measured by script (`count_metadata.py` next to this file); keywords are counted in UTF-8 bytes.

## Product facts the copy relies on (0.7.0, owner-approved)

- macOS 15.2 or later, Apple silicon and Intel (D-61 → D-68: macOS 15.0–15.1 refuse ⌥-only global shortcuts). Interface: English (default), Deutsch, עברית (D-48). Cliptika starts
  in English; the language is chosen in Settings › General › Language.
- Free forever: clipboard history (30 days or 500 MB), search, pins, 3 Collections × 25 items, Collection icons/colors,
  Smart Paste text/line/link/case actions, Fix Keyboard Layout, Fix Text Direction, Lens essentials, Selection and Full Screen
  screenshots (unlimited), Capture Stack up to 3 per Stack, Screenshot Import from one folder, 3 Text Templates,
  Organize Folder (unlimited previews, 3 runs that move files), Clipboard to File (TXT, Markdown, JSON, PNG, JPEG),
  Pick Color, Command Palette.
- Lifetime Pro, one-time purchase, no subscription, no time-limited trial: Extract Text, Translate, JSON and image actions
  (each with 3 free uses), custom history retention, unlimited pins and Collections, Capture Stack up to 10, more screenshot
  folders and import rules, unlimited Templates with formats, unlimited Organize Folder with rules, Clipboard to File
  CSV/HTML/TIFF and multiple clips, per-app Smart Paste order, Keep Mac Awake, Unix timestamp.
- **Extract Text (Apple Vision) does not recognize Hebrew** (D-58). Hebrew copy never implies Hebrew OCR.
- No prices anywhere (StoreKit shows the price), no release dates, no App Store URLs.

## URLs (all localizations)

| Field | Value | Note |
|---|---|---|
| Support URL | en `https://cliptika.app/support.html` · de `https://cliptika.app/de/support.html` · he `https://cliptika.app/he/support.html` | localized pages exist only after the 0.7.0 site is deployed; until then use the English URL for all three |
| Marketing URL | en `https://cliptika.app/` · de `https://cliptika.app/de/` · he `https://cliptika.app/he/` | same condition |
| Privacy Policy URL | `https://cliptika.app/privacy.html` (app-level, one value) | unchanged from 0.6.0 |

---

## English (U.S.) — primary

#### en · Name
```
Cliptika
```
Unchanged from 0.6.0. Renaming a live listing is not recommended for a point release.

#### en · Subtitle
```
Clipboard, Smarter on Mac
```
Unchanged from 0.6.0 (owner-verified). Alternative if you want a refresh: `Clipboard history & Smart Paste`.

#### en · Promotional text
```
New in 0.7: organize a messy folder with Undo, reusable text templates, screenshots straight to your clipboard, and Cliptika in German and Hebrew. Free forever.
```

#### en · Keywords
```
copy,paste,snippets,menubar,screenshot,ocr,json,url,templates,organize,folder,history,text,pin
```
Not repeated (already indexed from name/subtitle): cliptika, clipboard, smarter, mac.

#### en · Description
```
Copy once. Find it again. Paste it right.

Cliptika is a fast, native clipboard app that lives in your Mac's menu bar. It remembers what you copy, lets you fix text before you paste, and puts everyday actions one shortcut away. Everything stays on your Mac.

CLIPBOARD HISTORY
• Find what you copied earlier: search your history and filter by time, type and app.
• Pin what you reuse and keep related clips together in Collections, with icons and colors.
• Concealed items and common password patterns are skipped.

SMART PASTE (⌥V)
Copy anything, press ⌥V and see only the actions that fit, with a live preview:
• Clean URL removes tracking such as utm_ and fbclid. Markdown Link, URL Encode and more.
• Trim, sort and dedupe lines; change case and naming style.
• Fix Keyboard Layout for text typed on the wrong keyboard, and Fix Text Direction for mixed Hebrew and English.
• Suggestions for the app you're pasting into: Clean URL in chat, camelCase in your code editor.

CLIPTIKA LENS (⌥A)
Everyday actions where you work: insert the date, a UUID or a saved Text Template, copy a file's path, open Terminal in a folder.
• Organize Folder: sort a messy folder by type, month or year. Preview every move first; files are only moved, never replaced or deleted, and Undo puts everything back.
• Clipboard to File: save copied text, JSON or an image as a file.

SCREENSHOTS
• Selection and Full Screen screenshots go straight to your clipboard. Free and unlimited.
• Capture Stack collects several screenshots and copies them as one image or one by one.
• Screenshot Import brings the screenshots macOS saves (⌘⇧3, ⌘⇧4, ⌘⇧5) into your history.

FREE FOREVER, PRO FOR LIFE
Cliptika Free is a complete everyday tool with no time limit: history (30 days or 500 MB), pins, 3 Collections, Smart Paste text and link actions, Lens, both screenshot types, Capture Stacks of up to 3, 3 Text Templates and 3 Organize Folder runs.

Cliptika Pro is a one-time Lifetime purchase. No subscription. Pro adds Extract Text, Translate, JSON and image actions, custom history retention, unlimited pins, Collections and Templates, Capture Stacks of up to 10, unlimited Organize Folder with your own rules, and more screenshot folders. Try Extract Text, Translate, JSON and image actions 3 times each for free.

PRIVATE BY DESIGN
• No account, no analytics, no ads.
• Your clipboard history and screenshots are stored on your Mac.
• Permissions are optional and used only by the features that need them.

Available in English, German and Hebrew. Requires macOS 15.2 or later.
```

#### en · What's New in 0.7.0
```
Cliptika 0.7 brings new time-savers and two new languages:
• Screenshots straight to your clipboard: Selection and Full Screen are free and unlimited. Keep using ⌘⇧3/4/5? Screenshot Import brings those in too.
• Organize Folder: sort a folder by type or date with a full preview, safe moves and Undo.
• Clipboard to File: save copied text, JSON or an image as a file.
• Text Templates: reusable text with the date, a UUID or your clipboard filled in.
• Fix Text Direction: paste mixed Hebrew and English the way you wrote it, without touching code or links.
• Smart Paste suggestions for the app you're pasting into, plus new Collection icons and colors.
• Cliptika now speaks German and Hebrew.
```

---

## German (Deutsch) — `de-DE`

#### de · Name
```
Cliptika
```

#### de · Subtitle
```
Die smarte Zwischenablage
```
Alternative: `Verlauf & Smart Paste am Mac`.

#### de · Promotional text
```
Neu in 0.7: Ordner aufräumen, Textvorlagen und Bildschirmfotos direkt in die Zwischenablage – jetzt auch auf Deutsch. Kostenlos nutzbar, Pro als Einmalkauf.
```

#### de · Keywords
```
verlauf,einfügen,kopieren,bildschirmfoto,vorlagen,ordner,ocr,json,url,menüleiste,clipboard,text
```
Not repeated: cliptika, smarte, zwischenablage. "clipboard" kept for German users who search in English.

#### de · Description
```
Einmal kopieren. Wiederfinden. Richtig einfügen.

Cliptika sitzt in der Menüleiste Ihres Mac. Die App merkt sich, was Sie kopieren, zeigt beim Einfügen nur die passenden Aktionen und legt Alltagsaufgaben auf einen Kurzbefehl. Ihre Daten bleiben auf Ihrem Mac.

VERLAUF DER ZWISCHENABLAGE
• Früher Kopiertes wiederfinden: Verlauf durchsuchen und nach Zeit, Typ und App filtern.
• Wichtiges anheften und zusammengehörige Clips in Sammlungen ordnen, mit Symbolen und Farben.
• Als verborgen markierte Objekte und typische Zugangsdaten werden nicht gespeichert.

SMART PASTE (⌥V)
Etwas kopieren, ⌥V drücken und nur die passenden Aktionen sehen, mit Live-Vorschau:
• „URL bereinigen“ entfernt Tracking wie utm_ und fbclid. Dazu Markdown-Link, URL kodieren und mehr.
• Zeilen kürzen, sortieren und Duplikate entfernen; Schreibweise und Benennung ändern.
• „Tastaturlayout korrigieren“ für Text, der mit dem falschen Layout getippt wurde.
• Vorschläge passend zur Ziel-App: „URL bereinigen“ im Chat, camelCase im Code-Editor.

CLIPTIKA LENS (⌥A)
Alltagsaktionen dort, wo Sie arbeiten: Datum, UUID oder eine gesicherte Textvorlage einfügen, den Pfad einer Datei kopieren, Terminal in einem Ordner öffnen.
• Ordner aufräumen: einen unordentlichen Ordner nach Typ, Monat oder Jahr sortieren. Jede Verschiebung vorab sehen; Dateien werden nur verschoben, nie ersetzt oder gelöscht, und Widerrufen stellt alles wieder her.
• Zwischenablage als Datei: kopierten Text, JSON oder ein Bild als Datei sichern.

BILDSCHIRMFOTOS
• Auswahl- und Vollbild-Bildschirmfotos landen direkt in der Zwischenablage. Kostenlos und unbegrenzt.
• Capture Stack sammelt mehrere Bildschirmfotos und kopiert sie als ein Bild oder einzeln.
• Der Bildschirmfoto-Import übernimmt Bildschirmfotos, die macOS sichert (⌘⇧3, ⌘⇧4, ⌘⇧5), in Ihren Verlauf.

FREE UND LIFETIME PRO
Cliptika Free ist dauerhaft kostenlos und ohne Zeitlimit: Verlauf (30 Tage oder 500 MB), Angeheftetes, 3 Sammlungen, Smart-Paste-Aktionen für Text und Links, Lens, beide Bildschirmfoto-Arten, Capture Stacks mit bis zu 3 Bildern, 3 Textvorlagen und 3 Aufräumdurchläufe.

Cliptika Pro ist ein einmaliger Lifetime-Kauf. Kein Abo. Pro bietet zusätzlich Text extrahieren, Übersetzen, JSON- und Bildaktionen, eine eigene Aufbewahrungsdauer für den Verlauf, unbegrenzt Angeheftetes, Sammlungen und Vorlagen, Capture Stacks mit bis zu 10 Bildern, unbegrenztes Aufräumen mit eigenen Regeln und weitere Bildschirmfoto-Ordner. Text extrahieren, Übersetzen, JSON- und Bildaktionen können Sie je 3-mal kostenlos ausprobieren.

DATENSCHUTZ
• Kein Konto, keine Analyse, keine Werbung.
• Verlauf und Bildschirmfotos werden auf Ihrem Mac gespeichert.
• Berechtigungen sind optional und werden nur von den Funktionen genutzt, die sie brauchen.

Verfügbar auf Deutsch, Englisch und Hebräisch. Erfordert macOS 15.2 oder neuer.
```

#### de · What's New in 0.7.0
```
Cliptika 0.7 bringt neue Funktionen, die Zeit sparen, und zwei neue Sprachen:
• Bildschirmfotos direkt in die Zwischenablage: Auswahl und Vollbild sind kostenlos und unbegrenzt. Sie bleiben bei ⌘⇧3/4/5? Der Bildschirmfoto-Import holt auch diese in den Verlauf.
• Ordner aufräumen: nach Typ oder Datum sortieren, mit Vorschau, sicheren Verschiebungen und Widerrufen.
• Zwischenablage als Datei: kopierten Text, JSON oder ein Bild als Datei sichern.
• Textvorlagen: wiederverwendbarer Text mit Datum, UUID oder Inhalt der Zwischenablage.
• Textrichtung korrigieren: gemischten hebräischen und englischen Text so einfügen, wie er geschrieben wurde, ohne Code oder Links zu verändern.
• Smart-Paste-Vorschläge passend zur Ziel-App sowie neue Symbole und Farben für Sammlungen.
• Cliptika spricht jetzt Deutsch und Hebräisch.
```

---

## Hebrew (עברית)

#### he · Name
```
Cliptika
```

#### he · Subtitle
```
לוח העתקה חכם ל-⁠Mac
```
Alternative: `היסטוריית לוח והדבקה חכמה`.

#### he · Promotional text
```
חדש ב-⁠0.7: סידור תיקיות, תבניות טקסט, צילומי מסך ישר ללוח ותיקון כיוון לטקסט מעורב. ו-⁠Cliptika מדברת עכשיו עברית. חינם, עם Pro בתשלום חד-פעמי.
```

#### he · Keywords
```
העתקה,הדבקה,היסטוריה,צילום מסך,תבניות,קליפבורד,json,url
```
Hebrew letters count 2 bytes each: this list is measured against the 100-byte limit below.
Not repeated: cliptika, לוח, חכם, mac.

#### he · Description
```
מעתיקים פעם אחת. מוצאים שוב. מדביקים נכון.

Cliptika נמצאת בשורת התפריטים של ה-⁠Mac. היא זוכרת מה העתקתם, מאפשרת לתקן טקסט לפני ההדבקה ומביאה פעולות יומיומיות לקיצור מקשים אחד. הנתונים שלכם נשארים ב-⁠Mac.

היסטוריית הלוח
• מוצאים שוב מה שהעתקתם: חיפוש בהיסטוריה וסינון לפי זמן, סוג ואפליקציה.
• מצמידים את מה שחוזר, ומקבצים פריטים קשורים באוספים עם סמלים וצבעים.
• פריטים שמסומנים כמוסתרים וטקסט שנראה כמו פרטי התחברות לא נשמרים.

SMART PASTE ‏(‎⌥V)
מעתיקים כל דבר, לוחצים ‎⌥V ורואים רק את הפעולות שמתאימות, עם תצוגה מקדימה:
• ניקוי URL מסיר פרמטרי מעקב כמו utm_ ו-⁠fbclid. וגם קישור Markdown, קידוד URL ועוד.
• קיצוץ, מיון והסרת שורות כפולות; שינוי אותיות וסגנון שמות.
• תיקון פריסת מקלדת לטקסט שהוקלד בשפה הלא נכונה: "akuo nv bang" הופך ל"שלום מה נשמע".
• תיקון כיוון טקסט: הודעה בעברית שמתחילה במילה באנגלית מודבקת כמו שכתבתם, בלי לגעת בקוד או בקישורים.
• הצעות לפי האפליקציה שאליה מדביקים: ניקוי URL בצ׳אט, camelCase בעורך קוד.

CLIPTIKA LENS ‏(‎⌥A)
פעולות יומיומיות במקום שבו אתם עובדים: הוספת תאריך, UUID או תבנית טקסט שמורה, העתקת נתיב של קובץ, פתיחת Terminal בתיקייה.
• סידור תיקייה: ממיינים תיקייה עמוסה לפי סוג, חודש או שנה. רואים מראש כל העברה; קבצים רק מועברים, אף פעם לא מוחלפים או נמחקים, וביטול מחזיר הכול.
• מהלוח לקובץ: שומרים טקסט, JSON או תמונה שהעתקתם כקובץ.

צילומי מסך
• צילום אזור נבחר וצילום מסך מלא נכנסים ישר ללוח. בחינם וללא הגבלה.
• Capture Stack אוסף כמה צילומי מסך ומעתיק אותם כתמונה אחת או אחד אחד.
• ייבוא צילומי מסך מכניס להיסטוריה את צילומי המסך ש-⁠macOS שומר (‎⌘⇧3, ‎⌘⇧4, ‎⌘⇧5).

Free ו-⁠Pro לכל החיים
Cliptika Free חינמית ובלי הגבלת זמן: היסטוריה (30 יום או 500MB), פריטים מוצמדים, 3 אוספים, פעולות Smart Paste לטקסט ולקישורים, Lens, שני סוגי צילומי המסך, Capture Stacks של עד 3 תמונות, 3 תבניות טקסט ו-⁠3 סידורי תיקייה.

Cliptika Pro היא רכישה חד-פעמית לכל החיים. בלי מנוי. Pro מוסיפה חילוץ טקסט, תרגום, פעולות JSON ותמונות, משך שמירה מותאם להיסטוריה, פריטים מוצמדים, אוספים ותבניות ללא הגבלה, Capture Stacks של עד 10 תמונות, סידור תיקייה ללא הגבלה עם כללים משלכם ותיקיות צילומי מסך נוספות. אפשר לנסות חילוץ טקסט, תרגום ופעולות JSON ותמונות 3 פעמים כל אחת בחינם. חילוץ טקסט מזהה אנגלית, גרמנית ושפות רבות נוספות, אבל לא עברית.

פרטיות
• בלי חשבון, בלי אנליטיקה, בלי פרסומות.
• היסטוריית הלוח וצילומי המסך נשמרים ב-⁠Mac שלכם.
• ההרשאות אופציונליות ומשמשות רק את התכונות שצריכות אותן.

זמינה בעברית, באנגלית ובגרמנית. נדרש macOS 15.2 ומעלה.
```

#### he · What's New in 0.7.0
```
‏Cliptika 0.7 מביאה כלים חדשים שחוסכים זמן ושתי שפות חדשות:
• צילומי מסך ישר ללוח: צילום אזור נבחר וצילום מסך מלא בחינם וללא הגבלה. ממשיכים עם ‎⌘⇧3/4/5? ייבוא צילומי מסך מכניס גם אותם.
• סידור תיקייה: מסדרים תיקייה לפי סוג או תאריך, עם תצוגה מקדימה מלאה, העברה בטוחה וביטול.
• מהלוח לקובץ: שומרים טקסט, JSON או תמונה שהעתקתם כקובץ.
• תבניות טקסט: טקסט לשימוש חוזר עם תאריך, UUID או תוכן הלוח.
• תיקון כיוון טקסט: מדביקים טקסט מעורב בעברית ובאנגלית כמו שכתבתם, בלי לגעת בקוד או בקישורים.
• הצעות Smart Paste לפי האפליקציה שאליה מדביקים, וסמלים וצבעים חדשים לאוספים.
• ‏Cliptika מדברת עכשיו עברית וגרמנית.
```
The leading U+200F (RLM) keeps lines that start with "Cliptika" right-aligned in RTL readers. Invisible U+200E marks keep ⌘/⌥ shortcuts in reading order, and U+2060 keeps "ב-Mac" on one line. Paste the block as is.

---

## Screenshots

### Order recommendation (all localizations; 10 slots)

The uploaded 0.6.0 set (`Cliptika_Claude_Redesign`, uploaded order 01 02 03 04 05 06 08 09 10 07) leads with the menu bar.
For 0.7.0, keep the core story first, add the new value, close with pricing:

| # | Screen | Headline (en) | Source |
|---|---|---|---|
| 1 | Menu bar window | Copy once. Find it again. Paste it right. | 0.6.0 `01_Cliptika_Menu_Bar` (reuse) |
| 2 | Smart Paste | Fix it before you paste. | 0.6.0 `02` (reuse) |
| 3 | Clipboard Library | Copied it once? Find it in seconds. | 0.6.0 `03` (reuse) |
| 4 | **Organize Folder preview** | Messy folder? Organized in seconds. | **new capture needed** (RELEASE_MATERIALS shot 2) |
| 5 | Capture Stack | Three screenshots. One paste. | 0.6.0 `04` (reuse; Free 3 / Pro 10 still true) |
| 6 | Lens | Everyday actions. One shortcut away. | 0.6.0 `05` (reuse) |
| 7 | **Text Templates** | The text you keep typing, one shortcut away. | **new capture needed** (shot 4 or 5) |
| 8 | Clean URL | Paste clean links. Leave the tracking behind. | 0.6.0 `08` (reuse) |
| 9 | Collections | Keep what matters together. | 0.6.0 `06` (reuse; optionally re-capture with 0.7 icons) |
| 10 | Free and Lifetime Pro | Free forever. Pro for life. | 0.6.0 `07` (reuse: its claims hold for 0.7.0) |

Dropped from the 0.6.0 set: `09_Cliptika_Translate` and `10_Cliptika_JSON` (Pro detail; their "Requires macOS 15 or later"
line is now redundant, and the 10 slots are better spent on 0.7.0 features). Keep them if you prefer more Pro depth over
Templates/Organize. The headline/caption text of every reused image was checked for 0.7.0 accuracy (no Region Screenshot as Pro, no macOS 14.6). The app-UI crops inside them are 0.6.0 captures: look for any "Pro" badge on Selection/Region capture in 01 and 06 before reuse (Screenshot Model D made both screenshot types free).

### Captions per localization (headline inside the image)

| # | en | de | he |
|---|---|---|---|
| 1 | Copy once. Find it again. Paste it right. | Einmal kopieren. Wiederfinden. Richtig einfügen. | מעתיקים פעם אחת. מוצאים שוב. מדביקים נכון. |
| 2 | Fix it before you paste. | Korrigieren, bevor Sie einfügen. | מתקנים לפני שמדביקים. |
| 3 | Copied it once? Find it in seconds. | Einmal kopiert? In Sekunden gefunden. | העתקתם פעם? מוצאים תוך שניות. |
| 4 | Messy folder? Organized in seconds. | Chaos im Ordner? In Sekunden aufgeräumt. | תיקייה עמוסה? מסודרת בשניות. |
| 5 | Three screenshots. One paste. | Drei Bildschirmfotos. Einmal einfügen. | שלושה צילומי מסך. הדבקה אחת. |
| 6 | Everyday actions. One shortcut away. | Alltagsaktionen. Ein Kurzbefehl. | פעולות יומיומיות. קיצור אחד. |
| 7 | The text you keep typing, one shortcut away. | Was Sie ständig tippen, mit einem Kurzbefehl. | מה שאתם מקלידים שוב ושוב, בקיצור אחד. |
| 8 | Paste clean links. Leave the tracking behind. | Saubere Links einfügen. Ohne Tracking. | מדביקים קישורים נקיים. בלי מעקב. |
| 9 | Keep what matters together. | Was zusammengehört, bleibt zusammen. | מה שחשוב, נשאר יחד. |
| 10 | Free forever. Pro for life. | Dauerhaft kostenlos. Pro einmalig. | חינם לתמיד. Pro לכל החיים. |

Sub-lines and plan notes follow the same pattern (de: formal "Sie"; he: plural/impersonal). Plan notes: en "Included in
Cliptika Free" / de "In Cliptika Free enthalten" / he "כלול ב-Cliptika Free"; en "Free up to 3 · Pro up to 10" / de
"Free bis 3 · Pro bis 10" / he "Free עד 3 · Pro עד 10".

### Localization-specific screenshot plan

- **English:** reuse the 8 accurate 0.6.0 images; capture 2 new ones (Organize Folder preview, Text Templates) from the signed
  0.7.0 release build, sample data only, same 2880×1800 composition as `_build/generate.py`.
- **German:** the app UI inside the images must be German. Capture the same 10 screens from the release build with
  Settings › General › Language = Deutsch and German sample content (for example a "Besprechungsnotizen" template, a
  Downloads folder with German file names). Check that two-line German Quick Action labels look intentional before capture.
  Never put German captions on English UI.
- **Hebrew:** capture with Language = עברית. The app UI is right-to-left; compose headlines right-aligned. Do **not** mirror
  screenshots or illustrations. Keep shortcuts, file names, URLs and code left-to-right. Use Hebrew sample content
  (a Hebrew chat for Fix Text Direction, a mixed Hebrew/English Downloads folder). **Do not show Extract Text on Hebrew text**:
  Vision does not recognize Hebrew; if OCR appears, use English or German text in the sample.
- **Interim option (no new captures):** if the localized sets are not ready at submission, leave de/he screenshots empty and
  App Store shows the primary-language (English) images. The localized text metadata can still ship.
- Per CLAUDE.md/owner rule, no new screenshots were captured for this draft; capturing needs explicit owner approval.

## App Review notes (0.7.0 additions, English only)

Append to the 0.6.0 notes: "0.7.0 adds German and Hebrew interface languages (Settings › General › Language; Cliptika
relaunches once). New: Organize Folder (Lens ⌥A on a folder in Finder; works only inside a folder the user selects; preview
first; never deletes; Undo), Clipboard to File, Text Templates, Screenshot Import (opt-in, reads only a folder the user
selects). No new permissions, no network use, no change to the In-App Purchase. Requires macOS 15.2."

## Owner checks before entry

- Subtitle choice per language (current proposals above; en unchanged from 0.6.0).
- Support/Marketing URLs: use the localized `/de/` and `/he/` URLs only once the 0.7.0 website is live.
- Confirm every What's New bullet against the final 0.7.0 build.
