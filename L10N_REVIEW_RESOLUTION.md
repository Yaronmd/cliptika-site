# Website localization review: resolution (2026-12-08)

Applies `CLIPTIKA_WEBSITE_LOCALIZATION_CORRECTIONS.csv` (160 rows) and resolves `CLIPTIKA_WEBSITE_VERIFICATION_FLAGS.csv` (19 topics).
Each row was matched by String ID, Key, language and exact current text. Evidence comes from the frozen RC-D2 source (`Cliptika-0.8.0-Direct` at `a3a33fa`), read only.

## Summary

- Accepted as proposed: **111**
- Accepted with a small adjustment: **8** (markup, bidi marks, grammar or app label kept)
- Rejected: **16** (they would change quoted app labels; forwarded to the app team)
- Superseded by an evidence-based fix: **1**
- Pending owner/legal approval (LEGAL REVIEW, not applied): **20**
- Forwarded to the app team (signed release notes): **4**
- Also: 43 site labels that quote app commands were aligned with the app's own translations, and 37 English strings were rewritten from verification evidence, with translations updated in all four languages.

## Verification flags

| Topic | IDs | Evidence (RC-D2) | Resolution |
|---|---|---|---|
| Clipboard restoration | HM-0068, RH-0011 | `PasteRestoreLedger.swift` (D-79): restores only if the pasteboard still holds Cliptika's temporary write. | **Fixed.** EN/de/he now say the clipboard is restored unless you've copied something new; es/ru already said so. HM-0068 (Quick Visuals free tier) makes no restore claim. |
| Lens scope | FD-0036, FD-0208, SE-0007 (+ FD-0041/43/45/47, NV-0016, RH-0013, RH-0034/35) | Selected text via `kAXSelectedTextAttribute` (`DirectSelectedText`) with clipboard fallback; folder context from Finder and `com.apple.Terminal` only. | **Fixed.** "any text field" → "a text field"; the Lens meta description now names selected text, files and the current folder "in supported apps". The others were already accurate (FD-0047 states the clipboard fallback, RH-0013 names Finder/Terminal). |
| Privacy scope | FD-0103, LG-0020 | Organize uses `NSOpenPanel` + security-scoped bookmarks; Direct is not sandboxed. | **Fixed.** "Cliptika can't see anything else" → "Organize Folder works only inside it". LG-0020 accurate. |
| Organize / undo | FD-0082, FD-0095, FD-0104, FD-0168, FD-0169, FD-0301, FD-0308, FD-0435, FD-0470, SL-0025 | `FolderOrganizerExecutor.swift` (D-14): journal first, `RENAME_EXCL` (never overwrite or delete), files changed since the preview are skipped, cancel/crash rolls back at launch, Undo covers the last run; an original name taken again stays put and is reported. | **Fixed.** "Undo anytime/always/every file" → "Undo the last run" / "Undo available" / "puts the files back… without overwriting anything"; crash recovery and the changed-file skip described. FD-0308 accurate; FD-0435 kept (demo outcome, matches the app's HUD "Every file is back where it was."). |
| Free quota | PR-0028, PR-0045, SL-0023, FD-0016 | `CliptikaComplimentaryUse.swift`: `allowancePerFamily = 3`; families extractText, translate, json (shared), imageActions (shared), organizeFolder; only successful commits count. | **Fixed.** Added "each" in EN/he/es (de/ru already said it). SL-0023 and FD-0016 accurate. |
| Free limits | PR-0008, PR-0032, SL-0023 (+ PR-0014/23/41) | `CliptikaCapabilities.FreeLimits`: 20 pins, 3 collections × 25 items, 3 templates; Capture Stack 3 free / 10 Pro. | **Fixed.** Free column and support answer now state up to 20 Pins and 3 Collections (25 items each). Pro rows (unlimited) accurate. |
| OCR language support | PR-0021, SL-0023 | `HaloTextExtractor`: Vision does not recognize Hebrew (D-58). | **Fixed.** PR-0021 now discloses it in all five languages (previously Hebrew only); SL-0023 already did. |
| Sensitive content | SL-0026, LG-0010, LG-0018, LG-0023 | `ClipboardToFile` refuses concealed content; `TextTemplateEngine` never inserts concealed/sensitive content; detection is pattern-based. | **Fixed.** "Sensitive items such as passwords are never saved" → content marked as concealed (as password managers do); privacy now says detection is pattern-based and can miss text; LG-0023 names concealed or sensitive. LG-0018 accurate. |
| Downgrade / coexistence | PR-0056, DL-0041, SL-0010 | No backward data migration exists. | **Fixed.** Release History now says an older version may not read newer data, so back up first. DL-0041/SL-0010 accurate. |
| Sparkle | DL-0013, DL-0039, SL-0018, RH-0015, RH-0037, LG-0030 | `CliptikaUpdater.swift` + Info.plist: `SUScheduledCheckInterval` 86400; Sparkle asks once (second launch) whether to check automatically; `SUAutomaticallyUpdate` unset (asks before installing); signed feed; no system profiling. | **Fixed.** Every "checks about once a day" claim is now conditional on allowing automatic checks (Cliptika asks once). RH-0037 (signed note) already says so. The offline license-check sentence is a different mechanism and is unchanged. |
| Privacy and analytics | LG-0029, LG-0037 (+ LG-0002/06/27/41) | `CliptikaPolarLicensing.swift` `activate()` also sends `label` = the Mac's name (`Host.current().localizedName`, ≤80 chars) and `meta {app, version}`; validation sends key, organization/activation id and the salted device hash. No other network calls. | **Fixed; needs owner review.** "Nothing else is sent" was false: the policy now lists the Mac's name and Cliptika version on activation. LG-0037 drops "anonymous" (keeps "periodically rotating identifier"). LG-0002/06/27/41 accurate. |
| Notarization | DL-0058, RH-0029 | Developer ID signing + notarization (RC-D2 notarized). | **Fixed.** "Signed with a Developer ID certificate and notarized by Apple"; RH-0029 corrected in all languages (he grammar adjusted). |
| Release history | RH-0025, RH-0027, SE-0025 | Withdrawn versions are hidden by `public_releases()`. | **Fixed.** "Every (public) version" → "versions available for download". |
| UI label alignment | FD-0019, FD-0214, FD-0245, FD-0354, FD-0424, FD-0425, FD-0434, FD-0339, FD-0199, FD-0230 | App `Localizable.xcstrings` at a3a33fa. | **Resolved.** Changes that would contradict the app's labels were rejected and forwarded (below); FD-0339 accepted ("Preview Again" is not an app label); FD-0199 accepted (uses the app labels). 43 further site labels aligned to the app's own wording (listed below). |
| Examples | HM-0007, FD-0209, FD-0350, FD-0357, FD-0446, FD-0452, FD-0454 | — | **Resolved.** Code, filenames and brand names kept; sample captions accepted; FD-0357 keeps its two line breaks. |
| Slogan and social images | SE-0003, SE-0026, SE-0001, HM-0002, DL-0051, DL-0002, SE-0002 | — | **Resolved.** Hebrew tagline "כלי עבודה חכמים למק" kept; ru tagline updated in the title and image alt; OG images regenerated. |
| Inactive video player | ER-0008…ER-0025 | No page has `data-vplayer`. | **Resolved.** Marked "not shown" in the workbook; not counted as missing. Localize before enabling. |
| Terms and refunds | PR-0048, LG-0056/57/59/60/62/70/73/75, SE-0019 | — | **Blocked: owner/legal.** Terms remain draft; no wording applied. |
| Legal identity | NV-0020, LG-0052 | Cannot be verified from code. | **Blocked: owner/legal.** |

## Rejected corrections

| ID | Lang | Proposed | Reason |
|---|---|---|---|
| FD-0055 | German | <strong>Zuletzt kopiert.</strong> Ihre zuletzt kopierten Texte, direkt am Cursor. | Quotes the app command; the app says "Letzte Zwischenablage". Forwarded to the app team. |
| FD-0055 | Spanish | <strong>Copias recientes.</strong> Inserta en el cursor los últimos textos que has copiado. | Quotes the app command; the app says "Portapapeles reciente". Forwarded to the app team. |
| FD-0055 | Russian | <strong>Недавно скопированное.</strong> Вставляйте недавно скопированный текст прямо в позицию курсора. | Quotes the app command; the app says "Недавнее в буфере обмена". Forwarded to the app team. |
| FD-0354 | German | Zuletzt kopiert | Demo label mirrors the app command "Letzte Zwischenablage". Forwarded to the app team. |
| FD-0354 | Spanish | Copias recientes | Demo label mirrors the app command "Portapapeles reciente". Forwarded to the app team. |
| FD-0354 | Russian | Недавно скопированное | Demo label mirrors the app command "Недавнее в буфере обмена". Forwarded to the app team. |
| FD-0074 | Hebrew | <strong>כמה אוספי צילומים שרוצים,</strong> בכל אחד עד 3 צילומי מסך. | The app calls it "Stack" in Hebrew; the site keeps the app term. |
| FD-0019 | Hebrew | <strong>שורות.</strong> הסרת רווחים מיותרים, הסרת רווחים בקצות שורות, מיון שורות, הסרת שורות כפולות והדבקה כטקסט. | Lists app commands; the app uses קיצוץ / קיצוץ שורות. Forwarded to the app team. |
| FD-0019 | German | <strong>Zeilen.</strong> Leerzeichen entfernen, Leerzeichen an Zeilenrändern entfernen, Zeilen sortieren, Ohne Duplikate und Als reinen Text. | Lists app commands; the app uses Kürzen / Zeilen kürzen. Forwarded to the app team. |
| FD-0424 | Hebrew | הסרת רווחים בקצוות | Demo label mirrors the app command קיצוץ. Forwarded to the app team. |
| FD-0424 | German | Leerzeichen entfernen | Demo label mirrors the app command Kürzen. Forwarded to the app team. |
| FD-0425 | Hebrew | הסרת רווחים בקצות שורות | Demo label mirrors the app command קיצוץ שורות. Forwarded to the app team. |
| FD-0425 | German | Leerzeichen an Zeilenrändern entfernen | Demo label mirrors the app command Zeilen kürzen. Forwarded to the app team. |
| FD-0230 | Hebrew | ייצוא התמונה האחרונה… | Demo label mirrors the app command ייצוא האחרונה…. Forwarded to the app team. |
| FD-0230 | German | Neuestes Bild exportieren … | Demo label mirrors the app command Neuestes exportieren …. Forwarded to the app team. |
| FD-0230 | Spanish | Exportar la última imagen… | Demo label mirrors the app command Exportar la más reciente…. Forwarded to the app team. |

## Accepted with adjustment / superseded

| ID | Lang | Final | Reason |
|---|---|---|---|
| FD-0357 | Hebrew | משימות לקראת השחרור⏎⏎ | Accepted; kept the two line breaks the demo needs. |
| FD-0364 | Hebrew | הפעלה חוזרת | Accepted the change; used the app's own label for Replay. |
| FD-0374 | Hebrew | ההכנסות עלו מ-{0} ב{1} ל-{2} ב{3}, בעוד שהעלויות עלו בקצב איטי יותר. | Accepted; kept "ב{1}" (month names attach directly) and the site's hyphen + word joiner. |
| FD-0476 | Hebrew | {0} פריטים נשארים במקומם: תיקייה, קובץ מוסתר והורדה שעדיין מתבצעת | Accepted without the added final period (the English has none). |
| DL-0013 | Hebrew | — | Replaced by the evidence-based update wording (Sparkle consent). |
| DL-0016 | Hebrew | <strong>פותחים את קובץ ההתקנה.</strong> פותחים את קובץ ה-DMG של Cliptika מתיקיית ההורדות. | Accepted; added the word joiner used before Latin words. |
| SL-0004 | Hebrew | Cliptika מופצת ישירות מ-cliptika.app כקובץ התקנה (.dmg). פותחים אותו, גוררים את Cliptika לתיקיית היישומים ופותחים את Cliptika משם. אם macOS שואל אם לפתוח אפליקציה שהורדה מהאינטרנט, בוחרים "פתח". הוראות צעד אחר צעד, דרישות מערכת ותשובות לשאלות נפוצות נמצאות ב<a href="download.html">דף ההורדה</a>. | Accepted; "קובץ" is masculine, so "פותחים אותו". |
| RH-0029 | Hebrew | כל הורדה כאן היא אותו קובץ התקנה חתום, שעבר את בדיקת האבטחה של Apple (Notarization), כפי שפורסם לאותה גרסה. | Accepted; fixed gender agreement and used the same notarization wording as the download page. |
| SE-0005 | Hebrew | Smart Paste ב-Cliptika למק: לוחצים ‎⌥V, בודקים את התוצאה בתצוגה המקדימה ובוחרים מה להדביק. מנקים קישורים, מסדרים רשימות ומשנים אותיות גדולות וקטנות. | Accepted; restored the bidi mark before ⌥V and the word joiner. |

## Pending owner/legal approval (not applied)

Some of these rows propose wording for paragraphs whose English was corrected above (LG-0010, LG-0029, LG-0030). Legal review should start from the current text.

| ID | Lang | Proposed |
|---|---|---|
| PR-0054 | Spanish | Pago seguro con Polar, nuestro revendedor y vendedor responsable de la transacción (merchant of record). Pro amplía la app gratuita. |
| PR-0055 | Spanish | Pago seguro con Polar, nuestro revendedor y vendedor responsable de la transacción (merchant of record). |
| SL-0012 | Spanish | Cliptika es gratis para siempre. Pro de por vida es una compra única opcional para hasta 2 Mac, sin suscripción. Polar (polar.sh) la vende como nuestro revended… |
| LG-0059 | Spanish | Pro de por vida la vende Polar (polar.sh), nuestro revendedor y vendedor responsable de la transacción (merchant of record). Polar procesa tu pago, cobra el IVA… |
| LG-0027 | Spanish | Cliptika Pro se vende a través de Polar (polar.sh), que actúa como vendedor responsable de la transacción (merchant of record) y procesa tu pago según su propia… |
| LG-0010 | Hebrew | פריטים שאפליקציות מסמנות כמוסתרים וטקסט התואם לדפוסים מסוימים של פרטי התחברות אינם נשמרים. טקסט אחר שנראה רגיש עשוי להישמר מקומית ומוסתר ברשימה. |
| LG-0012 | Hebrew | Cliptika Free שומרת היסטוריה של עד 30 יום או 500 MB, לפי המגבלה שמגיעים אליה קודם, ומסירה פריטים ישנים יותר באופן אוטומטי. פריטים מוצמדים ופריטים שנשמרו באוספים… |
| LG-0027 | Hebrew | Cliptika Pro נמכר דרך Polar (polar.sh), שמשמשת כמוכרת הרשמית (Merchant of Record) ומעבדת את התשלום לפי מדיניות הפרטיות שלה. אנחנו לא מקבלים את פרטי הכרטיס שלכם.… |
| LG-0029 | Hebrew | כשמפעילים את Cliptika Pro, ובערך פעם ביום כשה-Mac מחובר לאינטרנט, Cliptika שולחת ל-Polar את מפתח הרישיון וערך גיבוב (hash) של מזהה החומרה, בתוספת salt של ה-M… |
| LG-0030 | Hebrew | Cliptika משתמשת ב-Sparkle, רכיב קוד פתוח לעדכוני תוכנה. בערך פעם ביום, וכשבוחרים בדיקת עדכונים…, היא מורידה את ערוץ העדכונים מ-cliptika.app. Cliptika לא שולחת… |
| LG-0041 | German | Wenn Sie im Sprachmenü der Website eine Sprache wählen, merkt sich die Website diese Auswahl im lokalen Speicher Ihres Browsers, damit die Website bei Ihrem näc… |
| LG-0052 | Hebrew | Cliptika מפותחת על ידי YBMG Studio, המופעל על ידי ירון מרדכי. יצירת קשר: <a href="mailto:support@cliptika.app">support@cliptika.app</a>. |
| LG-0060 | Hebrew | המחיר מוצג לפני התשלום. מבצע השקה עשוי להציע מחיר נמוך יותר לזמן מוגבל; המחיר ותאריך הסיום שלו מוצגים באתר שלנו ובדף התשלום. אם המחיר ישתנה בהמשך, רישיון ה-Pro… |
| LG-0062 | Hebrew | אם רישיון Pro לכל החיים אינו מתאים לכם, כתבו ל-<a href="mailto:support@cliptika.app">support@cliptika.app</a> תוך 30 יום מהרכישה, מכתובת הדוא״ל ששימשה בתשלום א… |
| LG-0070 | Hebrew | Cliptika יכולה לבדוק אם יש עדכונים ולהתקין אותם באישורך. עדכונים עשויים להוסיף, לשנות או להסיר תכונות. ייתכן שנפסיק לפתח את Cliptika; העותק המותקן אצלך ימשיך לע… |
| LG-0073 | Hebrew | Cliptika מסופקת "כפי שהיא" (AS IS). ככל שהדין מאפשר, איננו נותנים אחריות מעבר לנדרש בחוק, ואיננו אחראים לנזקים עקיפים או תוצאתיים או לאובדן נתונים. שמרו גיבוי ש… |
| SE-0018 | German | Nutzungsbedingungen von Cliptika |
| SE-0019 | Russian | Условия использования Cliptika для macOS и покупки бессрочной лицензии Pro, включая возврат средств в течение 30 дней. |
| LG-0004 | Spanish | <strong>En tu Mac.</strong> Tu historial del portapapeles, los elementos fijados, las colecciones, las capturas, las pilas de capturas de Capture Stack y los aj… |
| LG-0018 | Spanish | Las capturas (de un área y de pantalla completa) y las pilas de capturas de Capture Stack se hacen con la herramienta de captura de macOS y se quedan en tu Mac.… |

## Forwarded to the app team

RH-0033, RH-0034, RH-0035 (de, formal register) and RH-0036 (he) are signed release notes. See `APP_TEAM_REQUESTS.md` (E2, E3).

## Site labels aligned to the app

| Lang | English | Was | Now (app) |
|---|---|---|---|
| de | Insert Date | Datum einfügen | Datum einsetzen |
| de | Insert Date & Time | Datum & Uhrzeit einfügen | Datum & Uhrzeit einsetzen |
| de | Insert Time | Uhrzeit einfügen | Uhrzeit einsetzen |
| de | Paste | Einfügen | Einsetzen |
| de | Paste Combined | Kombiniert einfügen | Kombiniert einsetzen |
| de | Paste Latest | Neuestes einfügen | Neuestes einsetzen |
| de | Paste Separately | Einzeln einfügen | Einzeln einsetzen |
| de | Pasted | Eingefügt | Eingesetzt |
| de | Quick Insert | Schnell einfügen | Schnelleingabe |
| de | URL Decode | URL dekodieren | URL decodieren |
| de | URL Encode | URL kodieren | URL codieren |
| de | Hidden files | Versteckte Dateien | Unsichtbare Dateien |
| de | Copied File | Kopierte Datei | Datei kopiert |
| de | Replay | Nochmal | Erneut abspielen |
| de | The folder is back the way it was. | Der Ordner ist wieder so, wie er war. | Der Ordner ist wieder wie vorher. |
| de | These files stay as they are. | Diese Dateien bleiben, wie sie sind. | Diese Dateien bleiben unverändert. |
| he | Accent | הדגשה | צבע הדגשה |
| he | Copied File | קובץ שהועתק | קובץ הועתק |
| he | Paste Latest | הדבקת הפריט האחרון | הדבקת האחרונה |
| he | Messages | Messages | הודעות |
| he | The folder is back the way it was. | התיקייה חזרה להיות כמו שהייתה. | התיקייה חזרה למצבה הקודם. |
| es | Auto Detect | Detectar automáticamente | Detección automática |
| es | Files to organize | Archivos por organizar | Archivos que se van a organizar |
| es | No preview for this action | No hay vista previa para esta acción | Esta acción no tiene vista previa |
| es | Paste Latest | Pegar el último elemento | Pegar el más reciente |
| es | Raw HTTP | Raw HTTP | HTTP sin procesar |
| es | Pause | Pausa | Pausar |
| es | Stays where it is | Queda donde está | Se queda donde está |
| es | The folder is back the way it was. | La carpeta ha vuelto a quedar como estaba. | Se ha restaurado el estado anterior de la carpeta. |
| es | These files stay as they are. | Estos archivos se quedan como están. | Estos archivos se conservan tal como están. |
| ru | Choose Images… | Выберите изображения… | Выбрать изображения… |
| ru | Custom Rules… | Свои правила… | Пользовательские правила… |
| ru | Export Latest… | Экспортировать последний… | Экспортировать последнее изображение… |
| ru | Generate GET | Создать GET-запрос | Создать GET |
| ru | Pause | Пауза | Приостановить |
| ru | Resume | Продолжить | Возобновить |
| ru | Review & Edit… | Проверить и изменить… | Просмотр и редактирование… |
| ru | Selection | Область | Выбранная область |
| ru | Sort into folders by | Сортировать в папки по | Распределять по папкам по признаку |
| ru | Still downloading | Ещё загружается | Загрузка продолжается |
| ru | Suggested | Рекомендуется | Предлагается |
| ru | The folder is back the way it was. | Папка вернулась в прежнее состояние. | Папка возвращена в прежнее состояние. |
| ru | These files stay as they are. | Эти файлы остаются как есть. | Эти файлы остаются без изменений. |

## Accepted as proposed

DL-0002 he, DL-0002 ru, DL-0003 he, DL-0021 he, DL-0037 he, DL-0047 ru, DL-0051 he, DL-0051 ru, DL-0058 de, DL-0058 en, DL-0058 es, DL-0058 he, DL-0058 ru, DL-0061 he, ER-0003 he, ER-0003 ru, FD-0002 es, FD-0002 he, FD-0002 ru, FD-0008 he, FD-0009 ru, FD-0017 he, FD-0037 he, FD-0038 ru, FD-0049 es, FD-0049 he, FD-0049 ru, FD-0053 he, FD-0055 he, FD-0062 he, FD-0068 he, FD-0072 he, FD-0073 he, FD-0076 es, FD-0076 ru, FD-0078 he, FD-0083 he, FD-0097 he, FD-0100 ru, FD-0106 es, FD-0106 ru, FD-0109 he, FD-0110 ru, FD-0115 he, FD-0116 de, FD-0116 es, FD-0116 he, FD-0116 ru, FD-0118 he, FD-0199 de, FD-0199 he, FD-0209 ru, FD-0227 he, FD-0227 ru, FD-0245 he, FD-0301 en, FD-0301 he, FD-0301 ru, FD-0314 de, FD-0339 de, FD-0339 he, FD-0339 ru, FD-0361 he, FD-0362 he, FD-0363 he, FD-0364 ru, FD-0389 de, FD-0404 he, FD-0426 he, FD-0442 he, HM-0002 he, HM-0002 ru, HM-0003 he, HM-0021 he, HM-0023 he, HM-0025 he, HM-0028 he, HM-0030 he, HM-0041 he, HM-0047 he, HM-0057 es, HM-0059 es, HM-0068 de, NV-0024 he, NV-0033 he, PR-0010 es, PR-0021 he, PR-0025 de, PR-0026 he, PR-0027 de, PR-0044 de, PR-0047 he, PR-0053 es, PR-0053 he, PR-0053 ru, RH-0029 de, RH-0029 ru, SE-0001 ru, SE-0002 he, SE-0002 ru, SE-0003 ru, SE-0005 es, SE-0007 de, SE-0007 en, SE-0007 es, SE-0007 he, SE-0007 ru, SE-0026 ru, SL-0017 he, SL-0025 es, SL-0041 es
