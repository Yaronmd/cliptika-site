# Cliptika 0.8.0: App Store Connect metadata (en · de · he · es · ru)

Status: **DRAFT for owner review. Nothing has been entered in App Store Connect.** The submitted 0.7.0 (Build 24) is untouched.

- **Not deployed:** the Pages workflow copies an explicit file list, and `marketing/` is never published.
- **Counting:** `python3 count_metadata.py` measures every field below against Apple's limits. Keywords are counted in UTF-8 bytes, everything else in characters.

## Product facts this copy relies on (verified in code, `docs/0.8.0/RELEASE_FOUNDATION.md`, app commit `qv-m7` line)

- **Positioning (owner-approved):**
  - Cliptika, Productivity Toolkit for Mac.
  - Headline: "Make more of what you copy."
  - Supporting line: "Capture, organize, transform and create with powerful everyday tools, right on your Mac."
  - Pillars: Capture, Organize, Transform, Create.
- **Requirements:**
  - macOS 15.2 or later;
  - Apple silicon and Intel (universal binary verified, minos 15.2; Intel runtime is not yet qualified on hardware, see the release report);
  - interface languages en, he, de, es, ru.
- **Quick Visuals:**
  - **Instant Chart:** Free gets bar, line and donut, the Accent and Graphite palettes, and up to 1,000 rows. Pro adds horizontal, area and stacked, Vivid and Mono, and up to 50,000 rows.
  - **Instant Flow:** Free up to 25 steps, Pro up to 200.
  - **Delivery:** Copy, Paste and PNG are Free; PDF and SVG are Pro.
  - **Entry points:** Smart Paste, Lens, the Command Palette and the Menu Bar.
  - Everything runs on device, with no usage quotas.
- **Pro:** one non-consumable purchase, Cliptika Pro Lifetime. No subscription, no automatic trial. Extract Text, Translate, JSON and image actions each have 3 free uses.
- **Extract Text:** Apple Vision does not recognize Hebrew (D-58), so the Hebrew copy never implies Hebrew OCR.
- **What the copy never includes:** prices (StoreKit shows them), release dates, App Store URLs, or features outside 0.8.0 (no Compare Anything, no iCloud Sync).

## URLs

| Field | Value |
|---|---|
| Support URL | `https://cliptika.app/support.html`, plus the localized `/de/`, `/he/`, `/es/`, `/ru/` versions once the 0.8 site is deployed (English until then) |
| Marketing URL | `https://cliptika.app/`, plus the localized folders under the same condition |
| Privacy Policy URL | `https://cliptika.app/privacy.html` (one value for the app; unchanged) |

## Localizations to add in App Store Connect

- **Existing:** English (U.S.), German and Hebrew.
- **New:** Spanish (Spain) `es-ES` and Russian `ru`. Spanish (Mexico) can reuse the es-ES text.
- **Release condition:** ship the es/ru localizations only together with an app build whose es/ru interface strings have passed native review (owner decision 2026-12-03). The listing copy below needs the same review.

---

## English (U.S.), primary

#### en · Name
```
Cliptika
```

#### en · Subtitle
```
Productivity Toolkit for Mac
```
The approved product category. 0.7's "Clipboard, Smarter on Mac" described only the clipboard.

#### en · Promotional text
```
New in 0.8: Quick Visuals. Copy a table and get a chart, copy a list of steps and get a flow diagram, then paste it anywhere. Now in Spanish and Russian too.
```

#### en · Keywords
```
clipboard,history,paste,chart,flowchart,diagram,screenshot,ocr,json,snippets,menubar,organize,copy
```
Not repeated: cliptika, productivity, toolkit, mac (already indexed from name and subtitle).

#### en · Description
```
Make more of what you copy.

Cliptika is a productivity toolkit that lives in your Mac's menu bar. Capture, organize, transform and create with powerful everyday tools, right on your Mac. No account, and everything stays on your Mac.

CAPTURE
• Clipboard history: find anything you copied with search and filters for time, type and app.
• Selection and Full Screen screenshots go straight to your clipboard. Free and unlimited.
• Capture Stack collects several screenshots and copies them as one image or one by one.
• Screenshot Import brings the screenshots macOS saves into your history.

ORGANIZE
• Pin what you reuse and keep related clips together in Collections, with icons and colors.
• Organize Folder sorts a messy folder by type or date. Preview every move first; files are only moved, never replaced or deleted, and Undo puts everything back.
• Clipboard to File saves copied text, JSON or an image as a file.

TRANSFORM
Copy anything and press ⌥V. Smart Paste shows only the actions that fit, with a live preview:
• Clean URL removes tracking. Trim, sort and dedupe lines; change case and naming style.
• Fix Keyboard Layout for text typed on the wrong keyboard, and Fix Text Direction for mixed Hebrew and English.
• Format JSON, translate, resize and convert images.
Cliptika Lens (⌥A) puts everyday actions where you work: insert the date, a UUID or a saved Text Template, copy a file's path, open Terminal in a folder.

CREATE: QUICK VISUALS
• Instant Chart: copy a table from a spreadsheet, a web page or a note, and get a chart. Choose bar, line or donut, edit values in the table, pick colors.
• Instant Flow: copy numbered steps, lines with arrows or a simple Mermaid flowchart, and get a clean flow diagram.
• Paste the image straight into the app you came from, copy it, or save it as PNG. Your clipboard is put back afterwards.
• Open it from Smart Paste, Lens, the Command Palette or the Menu Bar. VoiceOver reads charts and flows.

FREE FOREVER, PRO FOR LIFE
Cliptika Free is a complete everyday toolkit with no time limit: history (30 days or 500 MB), pins, 3 Collections, Smart Paste text and link actions, Lens, both screenshot types, Capture Stacks of up to 3, 3 Text Templates, 3 Organize Folder runs, and Quick Visuals charts and flows saved as PNG.

Cliptika Pro is a one-time Lifetime purchase. No subscription. Pro adds Extract Text, Translate, JSON and image actions, custom history retention, unlimited pins, Collections and Templates, Capture Stacks of up to 10, unlimited Organize Folder with your own rules, and the full Quick Visuals: horizontal, area and stacked charts, more palettes, tables of up to 50,000 rows, flows of up to 200 steps, and PDF and SVG export. Try Extract Text, Translate, JSON and image actions 3 times each for free.

PRIVATE BY DESIGN
• No account, no analytics, no ads.
• Your clipboard history, screenshots and visuals are made and stored on your Mac.
• Permissions are optional and used only by the features that need them.

Available in English, Hebrew, German, Spanish and Russian. Requires macOS 15.2 or later.
```

#### en · What's New in 0.8.0
```
Cliptika 0.8 brings Quick Visuals:
• Instant Chart: copy a table and get a bar, line or donut chart. Edit the data in place and pick colors.
• Instant Flow: copy a list of steps or a few lines with arrows and get a clean flow diagram.
• Find both in Smart Paste (⌥V) and Lens (⌥A) when what you copied fits, or in the Command Palette and the Menu Bar.
• Paste the image into the app you came from, copy it, or save it as PNG. Pro adds more chart types and palettes, larger tables and flows, and PDF and SVG export.
• VoiceOver reads each chart's values and each flow's steps.
• Cliptika now speaks Spanish and Russian.
```

---

## German (Deutsch), `de-DE`

#### de · Name
```
Cliptika
```

#### de · Subtitle
```
Produktivitäts-Tools für Mac
```

#### de · Promotional text
```
Neu in 0.8: Quick Visuals. Tabelle kopieren, Diagramm erhalten; Schritte kopieren, Ablaufdiagramm erhalten – und überall einsetzen. Jetzt auch auf Spanisch und Russisch.
```

#### de · Keywords
```
zwischenablage,verlauf,einfügen,diagramm,flussdiagramm,bildschirmfoto,ocr,json,vorlagen,ordner
```
Not repeated: cliptika, produktivität, tools, mac.

#### de · Description
```
Machen Sie mehr aus dem, was Sie kopieren.

Cliptika ist eine Sammlung von Produktivitäts-Tools in der Menüleiste Ihres Mac. Erfassen, organisieren, bearbeiten und erstellen Sie mit leistungsstarken Werkzeugen für jeden Tag – direkt auf Ihrem Mac. Ohne Account, und alles bleibt auf Ihrem Mac.

ERFASSEN
• Verlauf der Zwischenablage: Finden Sie alles, was Sie kopiert haben, mit Suche und Filtern nach Zeit, Typ und App.
• Bildschirmfotos von einem Bereich oder dem ganzen Bildschirm landen direkt in der Zwischenablage. Kostenlos und unbegrenzt.
• Capture Stack sammelt mehrere Bildschirmfotos und kopiert sie als ein Bild oder einzeln.
• Der Bildschirmfoto-Import holt die Bildschirmfotos, die macOS sichert, in Ihren Verlauf.

ORGANISIEREN
• Heften Sie Wiederverwendetes an und halten Sie Zusammengehöriges in Sammlungen, mit Symbolen und Farben.
• „Ordner organisieren“ sortiert einen unordentlichen Ordner nach Typ oder Datum. Sie sehen jede Verschiebung vorab; Dateien werden nur verschoben, nie ersetzt oder gelöscht, und „Widerrufen“ stellt alles wieder her.
• „Zwischenablage als Datei“ sichert kopierten Text, JSON oder ein Bild als Datei.

BEARBEITEN
Kopieren Sie etwas und drücken Sie ⌥V. Smart Paste zeigt nur passende Aktionen, mit Live-Vorschau:
• URL bereinigen entfernt Tracking. Zeilen kürzen, sortieren und Duplikate entfernen; Groß-/Kleinschreibung und Schreibweise ändern.
• Tastaturlayout korrigieren für Text, der mit dem falschen Layout getippt wurde, und Textrichtung korrigieren für gemischtes Hebräisch und Englisch.
• JSON formatieren, übersetzen, Bilder skalieren und umwandeln.
Cliptika Lens (⌥A) bringt Alltagsaktionen dorthin, wo Sie arbeiten: Datum, UUID oder eine Textvorlage einfügen, den Pfad einer Datei kopieren, Terminal in einem Ordner öffnen.

ERSTELLEN: QUICK VISUALS
• Instant Chart: Kopieren Sie eine Tabelle aus einer Tabellenkalkulation, einer Webseite oder einer Notiz und erhalten Sie ein Diagramm. Balken, Linie oder Ring, Werte in der Tabelle bearbeiten, Farben wählen.
• Instant Flow: Kopieren Sie nummerierte Schritte, Zeilen mit Pfeilen oder ein einfaches Mermaid-Flussdiagramm und erhalten Sie ein klares Ablaufdiagramm.
• Setzen Sie das Bild direkt in die App ein, aus der Sie kamen, kopieren Sie es oder sichern Sie es als PNG. Ihre Zwischenablage wird danach wiederhergestellt.
• Aus Smart Paste, Lens, der Befehlspalette oder der Menüleiste. VoiceOver liest Diagramme und Abläufe vor.

FÜR IMMER KOSTENLOS, PRO EIN LEBEN LANG
Cliptika Free ist ein vollständiges Werkzeug für jeden Tag, ohne Zeitlimit: Verlauf (30 Tage oder 500 MB), Angeheftetes, 3 Sammlungen, Smart-Paste-Aktionen für Text und Links, Lens, beide Bildschirmfoto-Arten, Capture Stacks mit bis zu 3 Bildern, 3 Textvorlagen, 3 Durchläufe von „Ordner organisieren“ sowie Diagramme und Abläufe von Quick Visuals als PNG.

Cliptika Pro ist ein einmaliger Lifetime-Kauf. Kein Abo. Pro ergänzt Text extrahieren, Übersetzen, JSON- und Bildaktionen, eigene Aufbewahrung des Verlaufs, unbegrenzt Angeheftetes, Sammlungen und Vorlagen, Capture Stacks mit bis zu 10 Bildern, unbegrenztes „Ordner organisieren“ mit eigenen Regeln und Quick Visuals komplett: horizontale, Flächen- und gestapelte Diagramme, weitere Paletten, Tabellen mit bis zu 50.000 Zeilen, Abläufe mit bis zu 200 Schritten sowie PDF- und SVG-Export. Text extrahieren, Übersetzen, JSON- und Bildaktionen können Sie je 3-mal kostenlos ausprobieren.

PRIVAT VON GRUND AUF
• Kein Account, keine Analyse, keine Werbung.
• Verlauf, Bildschirmfotos und Grafiken entstehen und bleiben auf Ihrem Mac.
• Berechtigungen sind optional und werden nur von den Funktionen genutzt, die sie brauchen.

Verfügbar auf Deutsch, Englisch, Hebräisch, Spanisch und Russisch. Erfordert macOS 15.2 oder neuer.
```

#### de · What's New in 0.8.0
```
Cliptika 0.8 bringt Quick Visuals:
• Instant Chart: Tabelle kopieren und ein Balken-, Linien- oder Ringdiagramm erhalten. Daten direkt bearbeiten und Farben wählen.
• Instant Flow: Eine Liste von Schritten oder ein paar Zeilen mit Pfeilen kopieren und ein klares Ablaufdiagramm erhalten.
• Beides erscheint in Smart Paste (⌥V) und Lens (⌥A), wenn das Kopierte passt, und in der Befehlspalette und der Menüleiste.
• Bild in die App einsetzen, aus der Sie kamen, kopieren oder als PNG sichern. Pro ergänzt weitere Diagrammtypen und Paletten, größere Tabellen und Abläufe sowie PDF- und SVG-Export.
• VoiceOver liest die Werte jedes Diagramms und die Schritte jedes Ablaufs vor.
• Cliptika gibt es jetzt auch auf Spanisch und Russisch.
```

---

## Hebrew (עברית), `he`

#### he · Name
```
Cliptika
```

#### he · Subtitle
```
ערכת כלי עבודה ל-Mac
```

#### he · Promotional text
```
חדש ב-0.8: ‏Quick Visuals. מעתיקים טבלה ומקבלים תרשים, מעתיקים רשימת שלבים ומקבלים תרשים זרימה, ומדביקים בכל מקום. עכשיו גם בספרדית וברוסית.
```

#### he · Keywords
```
לוח,היסטוריה,הדבקה,תרשים,זרימה,צילום,json,תבניות,clipboard
```
Not repeated: cliptika, ערכת, כלי, עבודה, mac. "clipboard" kept for Hebrew users who search in English. No "ocr": Extract Text does not read Hebrew (D-58).

#### he · Description
```
עושים יותר עם מה שמעתיקים.

Cliptika היא ערכת כלי עבודה שיושבת בשורת התפריטים של ה-Mac. לוכדים, מארגנים, מעבדים ויוצרים עם כלים חזקים לכל יום, ישירות ב-Mac. בלי חשבון, והכול נשאר ב-Mac שלכם.

לכידה
• היסטוריית הלוח: מוצאים כל מה שהעתקתם, עם חיפוש ומסננים לפי זמן, סוג ויישום.
• צילומי מסך של בחירה ושל מסך מלא נכנסים ישירות ללוח. בחינם ובלי הגבלה.
• Capture Stack אוסף כמה צילומי מסך ומעתיק אותם כתמונה אחת או אחד אחד.
• ייבוא צילומי מסך מכניס להיסטוריה את צילומי המסך ש-macOS שומרת.

ארגון
• מצמידים את מה שחוזרים אליו ומקבצים פריטים קשורים באוספים, עם סמלים וצבעים.
• „ארגון תיקייה” ממיין תיקייה עמוסה לפי סוג או תאריך. רואים כל העברה מראש; קבצים רק מועברים, אף פעם לא מוחלפים או נמחקים, ו„ביטול” מחזיר הכול.
• „לוח לקובץ” שומר טקסט, JSON או תמונה שהועתקו כקובץ.

עיבוד
מעתיקים משהו ולוחצים ⌥V. ‏Smart Paste מציג רק את הפעולות שמתאימות, עם תצוגה מקדימה חיה:
• ניקוי כתובת מסיר מעקב. קיצוץ, מיון והסרת כפילויות בשורות; שינוי אותיות וסגנון שמות.
• תיקון פריסת מקלדת לטקסט שהוקלד בפריסה הלא נכונה, ותיקון כיוון טקסט לעברית ואנגלית מעורבות.
• עיצוב JSON, תרגום, שינוי גודל והמרה של תמונות.
‏Cliptika Lens ‏(⌥A) מביא פעולות יומיומיות למקום שבו עובדים: הוספת תאריך, UUID או תבנית טקסט, העתקת נתיב של קובץ, פתיחת Terminal בתיקייה.

יצירה: QUICK VISUALS
• Instant Chart: מעתיקים טבלה מגיליון, מדף אינטרנט או מפתק ומקבלים תרשים. עמודות, קו או טבעת, עריכת ערכים בטבלה ובחירת צבעים.
• Instant Flow: מעתיקים שלבים ממוספרים, שורות עם חצים או תרשים זרימה פשוט של Mermaid, ומקבלים תרשים זרימה נקי. שלבים בעברית נקראים מימין לשמאל.
• מדביקים את התמונה ישירות ביישום שממנו הגעתם, מעתיקים או שומרים כ-PNG. הלוח שלכם חוזר למצבו אחר כך.
• זמין מ-Smart Paste, מ-Lens, מלוח הפקודות ומשורת התפריטים. ‏VoiceOver מקריא תרשימים ותרשימי זרימה.

חינם לתמיד, Pro לכל החיים
‏Cliptika Free הוא ערכת כלים מלאה לכל יום, בלי הגבלת זמן: היסטוריה (30 ימים או 500MB), הצמדות, 3 אוספים, פעולות Smart Paste לטקסט ולקישורים, Lens, שני סוגי צילומי המסך, Capture Stack של עד 3 צילומים, 3 תבניות טקסט, 3 הפעלות של „ארגון תיקייה”, ותרשימים ותרשימי זרימה של Quick Visuals כ-PNG.

‏Cliptika Pro הוא רכישה חד־פעמית לכל החיים. בלי מינוי. ‏Pro מוסיף תרגום, פעולות JSON ותמונות, שמירת היסטוריה מותאמת, הצמדות, אוספים ותבניות ללא הגבלה, Capture Stack של עד 10 צילומים, „ארגון תיקייה” ללא הגבלה עם כללים משלכם, ואת Quick Visuals במלואו: תרשימים אופקיים, שטח ומוערמים, פלטות נוספות, טבלאות של עד 50,000 שורות, תרשימי זרימה של עד 200 שלבים, וייצוא ל-PDF ול-SVG. אפשר לנסות תרגום, פעולות JSON ותמונות 3 פעמים כל אחת בחינם.

פרטיות מהיסוד
• בלי חשבון, בלי אנליטיקה, בלי פרסומות.
• ההיסטוריה, צילומי המסך והתרשימים נוצרים ונשמרים ב-Mac שלכם.
• ההרשאות אופציונליות, ומשמשות רק את התכונות שזקוקות להן.

זמין בעברית, באנגלית, בגרמנית, בספרדית וברוסית. דורש macOS 15.2 ומעלה.
```

#### he · What's New in 0.8.0
```
‏Cliptika 0.8 מביא את Quick Visuals:
• Instant Chart: מעתיקים טבלה ומקבלים תרשים עמודות, קו או טבעת. עורכים את הנתונים במקום ובוחרים צבעים.
• Instant Flow: מעתיקים רשימת שלבים או כמה שורות עם חצים ומקבלים תרשים זרימה נקי.
• שניהם מופיעים ב-Smart Paste ‏(⌥V) וב-Lens ‏(⌥A) כשמה שהעתקתם מתאים, וגם בלוח הפקודות ובשורת התפריטים.
• מדביקים את התמונה ביישום שממנו הגעתם, מעתיקים או שומרים כ-PNG. ‏Pro מוסיף סוגי תרשימים ופלטות, טבלאות ותרשימי זרימה גדולים יותר, וייצוא ל-PDF ול-SVG.
• ‏VoiceOver מקריא את הערכים של כל תרשים ואת השלבים של כל תרשים זרימה.
• ‏Cliptika מדברת עכשיו גם ספרדית ורוסית.
```

---

## Spanish (Spain), `es-ES` (new localization)

#### es · Name
```
Cliptika
```

#### es · Subtitle
```
Herramientas de productividad
```

#### es · Promotional text
```
Novedad en 0.8: Quick Visuals. Crea gráficos con tablas copiadas y diagramas de flujo con listas de pasos. Pega el resultado como imagen. Ahora en español.
```

#### es · Keywords
```
portapapeles,historial,pegar,gráfico,diagrama,flujo,captura,ocr,json,plantillas,carpeta,mac
```
Not repeated: cliptika, herramientas, productividad.

#### es · Description
```
Saca más partido a lo que copias.

Cliptika es un conjunto de herramientas de productividad en la barra de menús de tu Mac. Captura, organiza, transforma y crea con herramientas para el día a día. Todo funciona en tu Mac y no hace falta una cuenta.

CAPTURAR
• Historial del portapapeles: encuentra elementos guardados con la búsqueda y filtros por fecha, tipo y app.
• Las capturas de una selección o de la pantalla completa van directamente al portapapeles. Gratis e ilimitadas.
• Capture Stack reúne varias capturas y las copia como una sola imagen o una a una.
• La importación de capturas lleva a tu historial las capturas que guarda macOS.

ORGANIZAR
• Fija lo que reutilizas y agrupa lo relacionado en colecciones, con iconos y colores.
• Organizar carpeta ordena una carpeta desordenada por tipo o fecha. Ves cada movimiento antes; los archivos solo se mueven, nunca se reemplazan ni se borran, y Deshacer lo devuelve todo a su sitio.
• Portapapeles a archivo guarda como archivo el texto, el JSON o la imagen que copiaste.

TRANSFORMAR
Copia algo y pulsa ⌥V. Smart Paste muestra solo las acciones que encajan, con vista previa en directo:
• Limpiar URL elimina el rastreo. Recorta, ordena y quita líneas duplicadas; cambia mayúsculas y estilo de nombres.
• Corregir distribución del teclado para texto escrito con el teclado equivocado, y Corregir dirección del texto para hebreo e inglés mezclados.
• Formatea JSON, traduce, redimensiona y convierte imágenes.
Cliptika Lens (⌥A) lleva las acciones de cada día a donde trabajas: inserta la fecha, un UUID o una plantilla de texto, copia la ruta de un archivo, abre Terminal en una carpeta.

CREAR: QUICK VISUALS
• Instant Chart: copia una tabla de una hoja de cálculo, una página web o una nota y obtén un gráfico. Barras, líneas o anillo, edita los valores en la tabla y elige los colores.
• Instant Flow: copia pasos numerados, líneas con flechas o un diagrama de flujo sencillo de Mermaid, y obtén un diagrama de flujo limpio.
• Pega la imagen directamente en la app de la que venías, cópiala o guárdala como PNG. Al pegar, Cliptika restaura el portapapeles si no has copiado nada nuevo.
• Ábrelo desde Smart Paste, Lens, la paleta de comandos o la barra de menús. VoiceOver anuncia los datos de los gráficos y los pasos de los diagramas de flujo.

GRATIS PARA SIEMPRE, PRO DE POR VIDA
Cliptika Free es un conjunto completo para el día a día, sin límite de tiempo: historial (30 días o 500 MB), elementos fijados, 3 colecciones, acciones de Smart Paste para texto y enlaces, Lens, los dos tipos de captura, Capture Stack de hasta 3 capturas, 3 plantillas de texto, 3 ejecuciones de Organizar carpeta, y gráficos y flujos de Quick Visuals guardados como PNG.

Cliptika Pro es una compra única de por vida. Sin suscripción. Pro añade Extraer texto, Traducir, acciones de JSON e imagen, conservación del historial a tu medida, elementos fijados, colecciones y plantillas ilimitados, Capture Stack de hasta 10 capturas, Organizar carpeta ilimitado con tus propias reglas, y Quick Visuals completo: gráficos de barras horizontales, de área y apilados, más paletas, tablas de hasta 50 000 filas, diagramas de flujo de hasta 200 pasos y exportación a PDF y SVG. Prueba Extraer texto, Traducir y las acciones de JSON e imagen 3 veces cada una gratis.

PRIVADO DESDE EL DISEÑO
• Sin cuenta, sin analítica, sin anuncios.
• Tu historial y tus capturas se guardan en tu Mac. Los gráficos se generan en el dispositivo y puedes guardarlos cuando quieras.
• Los permisos son opcionales y solo los usan las funciones que los necesitan.

Disponible en español, inglés, hebreo, alemán y ruso. Requiere macOS 15.2 o posterior.
```

#### es · What's New in 0.8.0
```
Cliptika 0.8 trae Quick Visuals:
• Instant Chart: copia una tabla y obtén un gráfico de barras, líneas o anillo. Edita los datos en la tabla y elige los colores.
• Instant Flow: copia una lista de pasos o unas líneas con flechas y obtén un diagrama de flujo limpio.
• Aparecen en Smart Paste (⌥V) y Lens (⌥A) cuando el contenido es compatible, y también en la paleta de comandos y la barra de menús.
• Pega la imagen en la app de la que venías, cópiala o guárdala como PNG. Pro añade más tipos de gráfico y paletas, tablas y diagramas de flujo más grandes, y exportación a PDF y SVG.
• VoiceOver lee los valores de cada gráfico y los pasos de cada flujo.
• Cliptika ya está disponible en español y ruso.
```

---

## Russian (Русский), `ru` (new localization)

#### ru · Name
```
Cliptika
```

#### ru · Subtitle
```
Инструменты для работы на Mac
```

#### ru · Promotional text
```
Новое в 0.8: Quick Visuals. Создавайте диаграммы из таблиц и блок-схемы из списков шагов. Вставляйте результат как изображение. Теперь и на русском.
```

#### ru · Keywords
```
буфер,история,вставка,диаграмма,схема,скриншот,ocr,json
```
Not repeated: cliptika, инструменты, работы, mac. Cyrillic letters are 2 bytes each in UTF-8, so the list is short; "схема" also matches блок-схема searches by prefix.

#### ru · Description
```
Делайте больше с тем, что копируете.

Cliptika — набор инструментов для продуктивной работы в строке меню вашего Mac. Собирайте, упорядочивайте, преобразуйте и создавайте с помощью мощных инструментов на каждый день — прямо на Mac. Всё остаётся на Mac. Учётная запись не нужна.

СОБИРАТЬ
• История буфера обмена: находите сохранённые записи с помощью поиска и фильтров по времени, типу и приложению.
• Снимки выделенной области и всего экрана сразу попадают в буфер обмена. Бесплатно и без ограничений.
• Capture Stack собирает несколько снимков и копирует их одним изображением или по одному.
• Импорт снимков экрана добавляет в историю снимки, которые сохраняет macOS.

УПОРЯДОЧИВАТЬ
• Закрепляйте то, что используете часто, и храните связанные фрагменты в коллекциях со значками и цветами.
• «Упорядочить папку» сортирует папку по типу или дате. Вы заранее видите каждое перемещение; файлы только перемещаются, никогда не заменяются и не удаляются, а «Отменить» возвращает всё на место.
• «Буфер обмена в файл» сохраняет скопированный текст, JSON или изображение в файл.

ПРЕОБРАЗОВЫВАТЬ
Скопируйте что угодно и нажмите ⌥V. Smart Paste показывает только подходящие действия с живым предпросмотром:
• «Очистить URL» убирает отслеживание. Обрезка, сортировка и удаление повторов в строках; смена регистра и стиля имён.
• «Исправить раскладку» для текста, набранного не в той раскладке, и «Исправить направление текста» для смешанного иврита и английского.
• Форматирование JSON, перевод, изменение размера и формата изображений.
Cliptika Lens (⌥A) приносит повседневные действия туда, где вы работаете: вставить дату, UUID или текстовый шаблон, скопировать путь к файлу, открыть Терминал в папке.

СОЗДАВАТЬ: QUICK VISUALS
• Instant Chart: скопируйте таблицу из электронной таблицы, веб-страницы или заметки — получите диаграмму. Столбцы, линии или кольцо, правка значений в таблице, выбор цветов.
• Instant Flow: скопируйте пронумерованные шаги, строки со стрелками или простую блок-схему Mermaid — получите аккуратную блок-схему.
• Вставьте изображение прямо в приложение, из которого пришли, скопируйте его или сохраните как PNG. После вставки Cliptika восстанавливает буфер обмена, если вы не скопировали ничего нового.
• Открывается из Smart Paste, Lens, палитры команд и строки меню. VoiceOver зачитывает диаграммы и блок-схемы.

БЕСПЛАТНАЯ ВЕРСИЯ И БЕССРОЧНЫЙ PRO
Cliptika Free — полноценный набор на каждый день без ограничения по времени: история (30 дней или 500 МБ), закрепления, 3 коллекции, действия Smart Paste для текста и ссылок, Lens, оба вида снимков, Capture Stack до 3 снимков, 3 текстовых шаблона, 3 запуска «Упорядочить папку», а также диаграммы и блок-схемы Quick Visuals в формате PNG.

Разовая покупка открывает бессрочный доступ к Cliptika Pro. Подписка не нужна. Pro добавляет «Извлечь текст», «Перевести», действия с JSON и изображениями, собственный срок хранения истории, неограниченные закрепления, коллекции и шаблоны, Capture Stack до 10 снимков, неограниченное «Упорядочить папку» с собственными правилами и полный Quick Visuals: линейчатые, областные и диаграммы с накоплением, дополнительные палитры, таблицы до 50 000 строк, блок-схемы до 200 шагов и экспорт в PDF и SVG. «Извлечь текст», «Перевести», действия с JSON и изображениями можно бесплатно попробовать по 3 раза.

КОНФИДЕНЦИАЛЬНОСТЬ ПО УМОЛЧАНИЮ
• Без учётной записи, аналитики и рекламы.
• История и снимки экрана хранятся на Mac. Диаграммы создаются на устройстве. Вы сами решаете, когда их сохранить.
• Разрешения необязательны и используются только функциями, которым они нужны.

Доступна на русском, английском, иврите, немецком и испанском. Требуется macOS 15.2 или новее.
```

#### ru · What's New in 0.8.0
```
В Cliptika 0.8 появился Quick Visuals:
• Instant Chart: скопируйте таблицу — получите столбчатую, линейную или кольцевую диаграмму. Редактируйте данные в таблице и выбирайте цвета.
• Instant Flow: скопируйте список шагов или несколько строк со стрелками — получите аккуратную блок-схему.
• Оба появляются в Smart Paste (⌥V) и Lens (⌥A), если содержимое подходит для диаграммы или схемы, а также в палитре команд и строке меню.
• Вставьте изображение в приложение, из которого пришли, скопируйте его или сохраните как PNG. Pro добавляет другие типы диаграмм и палитры, большие таблицы и блок-схемы, а также экспорт в PDF и SVG.
• VoiceOver зачитывает значения каждой диаграммы и шаги каждой блок-схемы.
• Cliptika теперь доступна на испанском и русском.
```

---

## Premium screenshot strategy (Mac, 2880×1800, 16:10, up to 10 per localization)

Principle: **one pillar per frame, the product doing real work, one claim per frame.**
- Captions live inside the image, because App Store Connect has no caption field. A caption is at most 6 words in English.
- **Locale rendering:** frames are rendered per locale from the app's own localized UI, never from a pasted English screenshot. In Hebrew the composition mirrors, but code, URLs and shortcuts stay LTR.
- **Visual direction:** it extends the 0.7.0 premium set (`0.7.0-premium-screenshots-final/`):
  - the same wallpaper family and type scale;
  - the same window shadow and accent `#5856D6`;
  - each pillar gets the accent tint the website uses (Capture blue, Organize green, Transform indigo, Create orange) as a thin rule above the caption.

| # | Pillar | Caption (en) | Scene | Honesty notes |
|---|---|---|---|---|
| 1 | Hero | Make more of what you copy. | Menu bar window over a calm desktop, with four pillar chips under the caption | The same headline as the website |
| 2 | Create | Copy a table. Paste a chart. | Smart Paste on a copied sales table, with the Instant Chart card showing a bar chart; the Numbers source window behind | Free chart type and palette (Bar, Accent) |
| 3 | Create | Steps become a flow. | The Expanded Editor with an order flow, a decision and labeled branches | ≤ 25 steps, so it is Free |
| 4 | Create | Edit it. Then paste anywhere. | The editor's table editor with a value being fixed and the chart updating; then the pasted image in Keynote/Pages | Paste goes into the previous app; no "AI" wording |
| 5 | Transform | Paste the link, not the tracking. | Smart Paste: Clean URL Before/After | As 0.7 |
| 6 | Transform | Insert what you need, where you type. | Lens with a Text Template being inserted | Templates: 3 Free |
| 7 | Capture | Several screenshots, one paste. | Capture Stack Review with 3 shots | Free 3 / Pro 10 |
| 8 | Capture | Everything you copied, searchable. | History browser with filters | 30 days or 500 MB on Free |
| 9 | Organize | See where your files will go. | Organize Folder preview with Undo | 3 Free runs |
| 10 | Free & Pro | Free forever. Pro, paid once. | The Free/Pro comparison from the Pro page, including the Quick Visuals rows | No price in the image (StoreKit shows it) |

**Production:** see `SCREENSHOT_PRODUCTION_0.8.0.md`.
- All app UI comes from real captures of the frozen candidate C review build, taken in the Codex VM in each locale and composited offline. This is the same method used for 0.7.0.
- There is no screenshot-staging seam, and none will be added.
- No live clipboard or GUI automation runs on the host.
- The es and ru captions are rendered only after Codex review.
- **Accessibility:** each caption is ≥ 64 pt at 2880×1800 with a contrast ratio of at least 4.5:1, and no information is conveyed by color alone (Pro badges carry the word "Pro").
