# Cliptika website: owner and legal review

> **HISTORICAL (2026-12-08).** Superseded on 2026-12-13 by `LEGAL_FINAL_PROPOSAL.md`: refund is now 14 days, D2–D9 are
> decided and applied, and only the January business identity fields remain. Do not use the open items below.

Prepared 2026-12-08 on branch `claude/site-0.8`. Website content is final as of commit `a02cf5d`. The only change in the
following commit is this document and the status note.
This document is not legal advice. Its purpose is to let the owner, or a lawyer, approve or edit the customer-facing
legal wording in one sitting.

**What is already done (do not repeat):** Polar product/benefit configuration, the activation limit, licensing and
refund-revocation behaviour were verified in earlier passes (`APP_TEAM_REQUESTS.md` C1–C3, `OWNER_SETUP.md`). Nothing in
this document asks for those tests again. The only Polar item left is reading Polar's Buyer Terms (§7, Q1).

**How approval works:** the Terms page stays a draft until `release.json` › `legal.termsApproved` is `true`. Until then
it is `noindex`, outside the sitemap and footer, removed from the deployed site, and checkout cannot be enabled. After
approval, delete the draft banner, the "Draft for owner review" line and every `data-pending` marker in `terms.html`,
then set `termsApproved: true` (`LAUNCH_READINESS.md` §3). The build refuses an approved page that still has markers.

Contents
1. Decisions at a glance
2. Terms of Service: full proposed text (English and Hebrew)
3. Refund policy
4. Definition of Lifetime Pro
5. Corrected Polar privacy disclosure
6. The 20 pending legal wording proposals, reconciled
7. Business identity fields
8. Open consumer-law and Polar policy questions
9. Regression evidence preserved

---

## 1. Decisions at a glance

| # | Decision | Draft position | Where |
|---|---|---|---|
| D1 | Seller identity: legal name, form, address, registration/VAT numbers | Not filled in; must be supplied | §7 |
| D2 | Governing law and courts | Placeholder sentence; must be supplied | §2 "Governing law" |
| D3 | Refund policy: 30 days, no reason, full refund via Polar, key revoked | Proposed as written | §3 |
| D4 | Meaning of "Lifetime" | No renewal fee, works with the versions released for as long as Cliptika is offered | §4 |
| D5 | End of development: installed copy keeps working; Pro stays active while the key is valid with Polar | Proposed; matches the app's behaviour | §2 "Updates and changes" |
| D6 | Warranty and liability wording | Proposed as written; lawyer review recommended | §2 |
| D7 | Polar privacy disclosure now names the Mac's name and app version sent at activation | Corrected to match the app; approve, or ask the app team to stop sending the Mac name | §5 |
| D8 | 20 translation proposals for legal text | Recommendation per row | §6 |
| D9 | Hebrew form of address in Terms (singular "לך/שלך" vs plural "כתבו/לכם") | Currently mixed; pick one | §2 note |

---

## 2. Terms of Service: full proposed text

This is the text on `terms.html` today. Hebrew uses the current site text **with the pending Hebrew proposals from §6
applied** (LG-0052, LG-0060, LG-0062, LG-0070, LG-0073), so you can approve it as it would go live. Items in
**[brackets]** are the open decisions.

### English

> **Cliptika Terms of Service**
> *Applies to Cliptika for macOS, Lifetime Pro and this website · Effective **[date]***
>
> These terms apply when you download or use Cliptika for macOS, buy Cliptika Lifetime Pro, or use this website. By
> using Cliptika you agree to them. They do not limit rights you have under the consumer protection laws of your country.
>
> **Who we are**
> Cliptika is made by YBMG Studio, operated by Yaron Mordechai. **[D1: legal name, form, address, registration/VAT
> number, if they must be shown.]** Contact: support@cliptika.app.
>
> **Your license**
> Cliptika is licensed, not sold. We give you a personal, non-exclusive, non-transferable license to install and use
> Cliptika on Macs you own or control.
> - Cliptika Free is free of charge, with no time limit and no account.
> - Lifetime Pro is a one-time purchase with no subscription. It unlocks the Pro features on up to 2 Macs at a time. To
>   move it to another Mac, choose Deactivate This Mac in Cliptika Pro or free a Mac in the customer portal.
> - Lifetime means you pay once and never pay a renewal fee. Your license works with the versions of Cliptika we release
>   for as long as we offer Cliptika. **[D4]**
>
> **Buying Lifetime Pro**
> Lifetime Pro is sold by Polar (polar.sh), our reseller and merchant of record. Polar processes your payment, charges
> any sales tax or VAT, sends your receipt and license key, and provides the customer portal. Polar's own terms also
> apply to your purchase.
>
> The price is shown before you pay. A launch offer may give a lower price for a limited time; its price and end date
> are shown on our website and at checkout. If the price changes later, your Lifetime Pro license stays valid and you
> never pay the difference.
>
> **30-day refund policy** **[D3]**
> If Lifetime Pro isn't right for you, email support@cliptika.app within 30 days of your purchase, from the email
> address you used at checkout or with your order number. You don't need to give a reason. We refund the full price
> through Polar to your original payment method, and the license key is revoked: Pro turns off on each Mac at its next
> online license check (about once a day). How long the refund takes to appear depends on your bank or card provider.
>
> This refund policy is in addition to any rights you have by law.
>
> **Fair use**
> - Do not share, publish or resell your license key, or use one key on more Macs than it allows.
> - Do not remove or bypass Cliptika's license checks, or redistribute modified copies of the app.
> - Use Cliptika lawfully, and only with content you have the right to copy, capture or process.
>
> If a license key is shared or obtained by fraud, we may deactivate it.
>
> **Updates and changes** **[D5]**
> Cliptika can check for updates and install them with your permission. Updates may add, change or remove features. We
> may stop developing Cliptika; the copy you have installed keeps working. Pro never turns off because your Mac is
> offline, and it stays active for as long as your license key remains valid with Polar.
>
> **Privacy**
> Our Privacy Policy explains what Cliptika and this website process.
>
> **Warranty and liability** **[D6]**
> Cliptika is provided "as is". To the extent the law allows, we give no warranties beyond those the law requires, and
> we are not liable for indirect or consequential losses, or for loss of data. Keep backups of anything important.
> Nothing in these terms limits liability that cannot be limited by law.
>
> **Governing law** **[D2]**
> *Current placeholder:* "The governing law and courts will be stated here before these terms take effect."
> *To be replaced with, for example:* "These terms are governed by the laws of **[country]**. Disputes go to the courts
> of **[city/country]**, without removing any right you have to bring a claim in your own country."
>
> **Changes to these terms**
> If these terms change, the new version will be posted here with a new date. Changes do not take away a Lifetime Pro
> license you have already bought.
>
> **Contact**
> Questions: support@cliptika.app

### Hebrew (עברית)

> **תנאי השימוש של Cliptika**
> *חל על Cliptika ל-macOS, על Pro לכל החיים ועל אתר זה · בתוקף מ-**[תאריך]***
>
> התנאים האלה חלים כשמורידים את Cliptika ל-macOS או משתמשים בה, רוכשים את Cliptika Pro לכל החיים או משתמשים באתר זה.
> השימוש ב-Cliptika מהווה הסכמה להם. הם אינם מגבילים זכויות שיש לך לפי דיני הגנת הצרכן במדינה שלך.
>
> **מי אנחנו**
> Cliptika מפותחת על ידי YBMG Studio, המופעל על ידי ירון מרדכי. **[D1]** יצירת קשר: support@cliptika.app.
>
> **הרישיון שלך**
> Cliptika ניתנת ברישיון ולא נמכרת. אנחנו מעניקים לך רישיון אישי, לא בלעדי ולא ניתן להעברה להתקין את Cliptika
> ולהשתמש בה במחשבי Mac שבבעלותך או בשליטתך.
> - Cliptika Free ניתנת בחינם, ללא הגבלת זמן וללא חשבון.
> - Pro לכל החיים היא רכישה חד-פעמית ללא מנוי. היא פותחת את תכונות ה-Pro בעד 2 מחשבי Mac בו-זמנית. כדי להעביר אותה
>   ל-Mac אחר, בוחרים ביטול ההפעלה ב-Mac הזה ב-Cliptika Pro או משחררים Mac בפורטל הלקוחות.
> - לכל החיים פירושו שמשלמים פעם אחת ואף פעם לא משלמים דמי חידוש. הרישיון שלך עובד עם גרסאות Cliptika שאנחנו
>   משחררים, כל עוד אנחנו מציעים את Cliptika. **[D4]**
>
> **רכישת Pro לכל החיים**
> Pro לכל החיים נמכרת על ידי Polar (polar.sh), המשווק שלנו והגורם המוכר הרשמי (Merchant of Record). Polar מעבדת את
> התשלום, גובה מע״מ או מס מכירה אם חל, שולחת את הקבלה ואת מפתח הרישיון ומספקת את פורטל הלקוחות. גם התנאים של Polar
> חלים על הרכישה שלך.
>
> המחיר מוצג לפני התשלום. מבצע השקה עשוי להציע מחיר נמוך יותר לזמן מוגבל; המחיר ותאריך הסיום שלו מוצגים באתר שלנו
> ובדף התשלום. אם המחיר ישתנה בהמשך, רישיון ה-Pro לכל החיים שלך יישאר בתוקף ולא תידרשו לשלם את ההפרש.
>
> **מדיניות החזר כספי ל-30 יום** **[D3]**
> אם רישיון Pro לכל החיים אינו מתאים לכם, כתבו ל-support@cliptika.app תוך 30 יום מהרכישה, מכתובת הדוא״ל ששימשה
> בתשלום או עם מספר ההזמנה. אין צורך לנמק. נחזיר את מלוא המחיר דרך Polar לאמצעי התשלום המקורי, ומפתח הרישיון יבוטל:
> Pro תיכבה בכל Mac בבדיקת הרישיון המקוונת הבאה (בערך פעם ביום). משך הזמן עד שההחזר מופיע תלוי בבנק או בחברת האשראי.
>
> מדיניות ההחזר הזו באה בנוסף לכל זכות שיש לך לפי חוק.
>
> **שימוש הוגן**
> - אין לשתף, לפרסם או למכור מחדש את מפתח הרישיון, או להשתמש במפתח אחד ביותר מחשבי Mac ממה שהוא מתיר.
> - אין להסיר או לעקוף את בדיקות הרישיון של Cliptika, או להפיץ עותקים משונים של האפליקציה.
> - יש להשתמש ב-Cliptika כחוק, ורק עם תוכן שיש לך זכות להעתיק, לצלם או לעבד.
>
> אם מפתח רישיון שותף או הושג במרמה, אנחנו רשאים לבטל את הפעלתו.
>
> **עדכונים ושינויים** **[D5]**
> Cliptika יכולה לבדוק אם יש עדכונים ולהתקין אותם באישורך. עדכונים עשויים להוסיף, לשנות או להסיר תכונות. ייתכן
> שנפסיק לפתח את Cliptika; העותק המותקן אצלך ימשיך לעבוד. תכונות Pro לא יושבתו עקב היעדר חיבור לאינטרנט, ויישארו
> פעילות כל עוד מפתח הרישיון שלך תקף ב-Polar.
>
> **פרטיות**
> מדיניות הפרטיות שלנו מסבירה אילו נתונים Cliptika ואתר זה מעבדים.
>
> **אחריות וחבות** **[D6]**
> Cliptika מסופקת "כפי שהיא" (AS IS). ככל שהדין מאפשר, איננו נותנים אחריות מעבר לנדרש בחוק, ואיננו אחראים לנזקים
> עקיפים או תוצאתיים או לאובדן נתונים. שמרו גיבוי של כל דבר חשוב. דבר בתנאים אלה אינו מגביל אחריות שהחוק אינו מאפשר
> להגביל.
>
> **הדין החל** **[D2]**
> *נוסח זמני:* "הדין החל ובתי המשפט המוסמכים יפורטו כאן לפני שהתנאים ייכנסו לתוקף."
> *להחלפה, לדוגמה:* "על תנאים אלה חלים דיני **[מדינה]**, וסמכות השיפוט נתונה לבתי המשפט ב**[עיר/מדינה]**, בלי לגרוע
> מכל זכות שיש לך להגיש תביעה במדינה שלך."
>
> **שינויים בתנאים**
> אם התנאים ישתנו, הגרסה החדשה תפורסם כאן עם תאריך חדש. שינויים אינם שוללים רישיון Pro לכל החיים שכבר רכשת.
>
> **יצירת קשר**
> שאלות: support@cliptika.app

**D9: Hebrew form of address.** The Hebrew Terms mix singular address ("לך", "שלך", "רכשת", "באישורך") with plural
("כתבו", "שמרו", and now "לכם", "תידרשו"). The rest of the Hebrew site uses the plural. Recommendation: plural
throughout, on approval. It is a mechanical change (for example "שלך" → "שלכם", "רכשת" → "רכשתם"). It was not made in
this pass because no further wording changes were requested.

---

## 3. Refund policy (decision D3)

The proposed wording is the "30-day refund policy" section in §2, in both languages. In short:

| Element | Proposed |
|---|---|
| Window | 30 days from purchase |
| Reason required | No |
| How to ask | Email support@cliptika.app from the checkout email, or with the order number |
| Amount | Full price, through Polar, to the original payment method |
| Effect on license | Key revoked; Pro turns off on each Mac at its next online license check (about once a day) |
| Relation to statutory rights | "In addition to any rights you have by law" |

Facts already confirmed (no re-test needed):
- Polar refunds are issued from Sales › Orders › Refund order. "Revoke benefits" is preselected for one-time
  purchases, which revokes the key. The app then turns Pro off at the next validation (C2).
- Polar does not return the payment fee on a refund, so each refund costs that fee.
- Polar may refund on its own within 10 days, or to prevent a chargeback. A 30-day policy is more generous, so there is
  no conflict.

Also shown on the website once approved: the Support page's refund line, and the footer and sitemap link to Terms. All
three are hidden while the Terms are a draft.

---

## 4. Definition of Lifetime Pro (decision D4)

**English:** "Lifetime means you pay once and never pay a renewal fee. Your license works with the versions of Cliptika
we release for as long as we offer Cliptika."

**Hebrew:** "לכל החיים פירושו שמשלמים פעם אחת ואף פעם לא משלמים דמי חידוש. הרישיון שלך עובד עם גרסאות Cliptika
שאנחנו משחררים, כל עוד אנחנו מציעים את Cliptika."

Related promises in the same Terms:
- Up to 2 Macs at a time, movable.
- A later price change does not affect a bought license.
- Changes to the Terms do not take away a bought license.
- If development stops, the installed copy keeps working. Pro stays active while the key is valid with Polar (D5).

What it deliberately does **not** promise: every future paid product or separate edition (for example an App Store
edition), or that Polar's service runs forever. Decision: approve as written, or state a minimum period instead.

---

## 5. Corrected Polar privacy disclosure (decision D7)

The earlier text said "Nothing else is sent". The RC-D2 source shows that activation also sends the Mac's name
(`Host.current().localizedName`, up to 80 characters) and `{app: "Cliptika Direct", version}`. Validation sends the key,
the organization and activation IDs, and the salted hardware hash. The app makes no other network calls besides update
checks. The website now says this, in all five languages (commit `a02cf5d`, privacy page › License checks).

**English (live text):**
> When you activate Cliptika Pro, Cliptika sends Polar your license key, a salted hash of your Mac's hardware
> identifier, your Mac's name (so you can recognize it in the customer portal) and the Cliptika version. About once a day
> when your Mac is online, it sends the license key and the same hash again. Polar uses them to confirm the license and
> to count the Macs it is active on (up to 2). No clipboard content, files, usage data or the hardware identifier itself
> is sent. Pro keeps working offline. If you deactivate a Mac, Cliptika tells Polar so the license can be used on another
> Mac. The customer portal, where you can find your key and manage your Macs, is run by Polar.

**Hebrew (proposed: the live text with the reviewer's LG-0029 phrasing for the hash applied; the only change is "ערך גיבוב (hash) של מזהה החומרה של ה-Mac בתוספת salt" in place of "גיבוב (hash) עם מלח של מזהה החומרה של ה-Mac"):**
> כשמפעילים את Cliptika Pro, Cliptika שולחת ל-Polar את מפתח הרישיון, ערך גיבוב (hash) של מזהה החומרה של ה-Mac
> בתוספת salt, את שם ה-Mac (כדי שתזהו אותו בפורטל הלקוחות) ואת גרסת Cliptika. בערך פעם ביום, כשה-Mac מחובר לאינטרנט,
> היא שולחת שוב את מפתח הרישיון ואת אותו ערך גיבוב. Polar משתמשת בהם כדי לאשר את הרישיון ולספור את מחשבי ה-Mac שבהם
> הוא פעיל (עד 2). לא נשלחים תוכן מלוח ההעתקה, קבצים, נתוני שימוש או מזהה החומרה עצמו. Pro ממשיך לעבוד גם בלי חיבור
> לאינטרנט. כשמבטלים את ההפעלה ב-Mac, Cliptika מודיעה על כך ל-Polar כדי שאפשר יהיה להשתמש ברישיון ב-Mac אחר. פורטל
> הלקוחות, שבו אפשר למצוא את המפתח ולנהל את מחשבי ה-Mac, מופעל על ידי Polar.

Decision D7:
1. **Approve** the disclosure as written. Recommended: it matches the frozen app exactly.
2. **Or** ask the app team to send a generic label in 0.8.1 (for example "Mac" + model) instead of the Mac's name.
   Default Mac names often contain the owner's first name. The disclosure would then change again with that release.
   RC-D3 (`5c55658`, the current candidate) sends the same payload (re-checked 2026-12-10), so for 0.8.0 the disclosure
   must stay as above.

---

## 6. The 20 pending legal wording proposals, reconciled

"Still applies" means the current site text is the same as when the reviewer wrote the proposal. For LG-0010, LG-0029
and LG-0030, the English was corrected in `a02cf5d` (verification flags). Those proposals are re-based onto the current
text and shown as reconciled wording. Recommendation: **approve all 20 as reconciled below.** They are register and
terminology fixes that do not change meaning. The exception is the Spanish "merchant of record" rendering (Q5), which
should match Polar's own Spanish wording if Polar has one.

### Spanish: "merchant of record" (5 rows, one decision)

PR-0054, PR-0055, SL-0012, LG-0059 currently say **"comerciante registrado (merchant of record)"**; LG-0027 says
**"vendedor registrado (merchant of record)"**. The proposal for all five is **"vendedor responsable de la transacción
(merchant of record)"**. Still applies to all five. Recommendation: approve. It removes the misleading "registered
trader" reading and unifies the five strings.

| ID | Proposed (full) |
|---|---|
| PR-0054 | Pago seguro con Polar, nuestro revendedor y vendedor responsable de la transacción (merchant of record). Pro amplía la app gratuita. |
| PR-0055 | Pago seguro con Polar, nuestro revendedor y vendedor responsable de la transacción (merchant of record). |
| SL-0012 | Cliptika es gratis para siempre. Pro de por vida es una compra única opcional para hasta 2 Mac, sin suscripción. Polar (polar.sh) la vende como nuestro revendedor y vendedor responsable de la transacción (merchant of record), y te envía por correo el recibo y la clave de licencia. |
| LG-0059 | Pro de por vida la vende Polar (polar.sh), nuestro revendedor y vendedor responsable de la transacción (merchant of record). Polar procesa tu pago, cobra el IVA o impuesto sobre ventas que corresponda, te envía el recibo y la clave de licencia y ofrece el portal de clientes. Las condiciones de Polar también se aplican a tu compra. |
| LG-0027 (es) | Cliptika Pro se vende a través de Polar (polar.sh), que actúa como vendedor responsable de la transacción (merchant of record) y procesa tu pago según su propia política de privacidad. No recibimos los datos de tu tarjeta. Polar nos comparte la información que necesitamos para tu licencia y el soporte, como tu nombre, correo electrónico, país y datos del pedido. |

### Spanish: Capture Stack (2 rows)

| ID | Change | Status | Recommendation |
|---|---|---|---|
| LG-0004 | "las Capture Stacks" → "las pilas de capturas de Capture Stack" | Still applies | Approve |
| LG-0018 | "las Capture Stacks" → "las pilas de capturas de Capture Stack" | Still applies | Approve |

### German (2 rows)

| ID | Current | Proposed | Recommendation |
|---|---|---|---|
| LG-0041 | …damit Ihr nächster Besuch in derselben Sprache öffnet. | …damit die Website bei Ihrem nächsten Besuch in derselben Sprache angezeigt wird. | Approve |
| SE-0018 (page title) | Cliptika Nutzungsbedingungen | Nutzungsbedingungen von Cliptika | Approve |

### Russian (1 row)

| ID | Current | Proposed | Recommendation |
|---|---|---|---|
| SE-0019 (meta description) | …покупки бессрочной Pro… | …покупки бессрочной лицензии Pro… | Approve (matches the site's "бессрочная лицензия Pro" elsewhere) |

### Hebrew (10 rows)

| ID | Section | Current → proposed | Status |
|---|---|---|---|
| LG-0010 | Privacy › What Cliptika stores | See reconciled text below | **Re-based** (a sentence on pattern-based detection was added in `a02cf5d`) |
| LG-0012 | Privacy › History | "עד 30 יום או 500MB של היסטוריה, המוקדם מביניהם" → "היסטוריה של עד 30 יום או 500 MB, לפי המגבלה שמגיעים אליה קודם" | Still applies |
| LG-0027 (he) | Privacy › Purchases | "כמוכרת הרשומה" → "כמוכרת הרשמית" | Still applies |
| LG-0029 | Privacy › License checks | Hash phrasing only; see §5 | **Re-based** (the old text claimed nothing else is sent, which was false) |
| LG-0030 | Privacy › Updates | "מסגרת קוד פתוח" → "רכיב קוד פתוח" | **Re-based** (automatic checks are now conditional on consent) |
| LG-0052 | Terms › Who we are | "בהפעלת ירון מרדכי" → "המופעל על ידי ירון מרדכי" | Still applies; depends on D1 |
| LG-0060 | Terms › Buying | "ולא תשלם/י את ההפרש" → "ולא תידרשו לשלם את ההפרש" | Still applies |
| LG-0062 | Terms › Refunds | "אם Pro לכל החיים לא מתאימה לך" → "אם רישיון Pro לכל החיים אינו מתאים לכם" | Still applies |
| LG-0070 | Terms › Updates | "Pro לעולם לא תיכבה בגלל שה-Mac לא מחובר לאינטרנט, והיא תישאר פעילה" → "תכונות Pro לא יושבתו עקב היעדר חיבור לאינטרנט, ויישארו פעילות" | Still applies |
| LG-0073 | Terms › Liability | "במידה שהחוק מתיר" → "ככל שהדין מאפשר" | Still applies |

Reconciled Hebrew for the three re-based rows:

**LG-0010:**
> פריטים שאפליקציות מסמנות כמוסתרים וטקסט התואם לדפוסים מסוימים של פרטי התחברות אינם נשמרים. טקסט אחר שנראה רגיש
> עשוי להישמר מקומית ומוסתר ברשימה. הזיהוי מבוסס על דפוסים, ולכן ייתכן שטקסט רגיש מסוים לא יזוהה.

(English, live: "Clipboard items that apps mark as concealed, and text matching selected credential patterns, are
skipped. Other sensitive-looking text may be saved locally and is masked in the list. Detection is pattern-based, so
some sensitive text may not be recognized.")

**LG-0029:** see §5.

**LG-0030:**
> Cliptika משתמשת ב-Sparkle, רכיב קוד פתוח לעדכוני תוכנה. אם מאשרים בדיקה אוטומטית (Cliptika שואלת פעם אחת), היא
> מורידה את ערוץ העדכונים מ-cliptika.app בערך פעם ביום, וגם בכל פעם שבוחרים בדיקת עדכונים…. Cliptika לא שולחת
> פרופיל מערכת עם הבדיקות האלה. עדכון מורד מ-GitHub, שבו מתפרסמות הגרסאות של Cliptika, ומותקן רק אחרי שמאשרים, אלא
> אם מפעילים התקנה אוטומטית בהגדרות ‹ כללי. שם אפשר גם לכבות את הבדיקה האוטומטית. כמו בכל אתר, השרתים שעונים לבקשות
> האלה רואים את כתובת ה-IP.

(English, live: "Cliptika uses Sparkle, an open-source software update framework. If you allow automatic checks
(Cliptika asks once), it downloads the update feed from cliptika.app about once a day, and whenever you choose Check for
Updates…. …")

**To apply after approval:** each row is one value in `i18n/<lang>.json`, keyed by the English. Then run
`python3 tools/i18n_build.py`, `python3 tools/l10n_export.py` and the suites. The Hebrew Terms in §2 already show these
proposals applied.

---

## 7. Business identity fields (decision D1)

The site states only "YBMG Studio, operated by Yaron Mordechai" (Terms › Who we are; footer "© Yaron Mordechai / YBMG
Studio"; the homepage structured data names YBMG Studio as publisher). Nothing below was inferred. Each field needs
the owner's answer.

| Field | Needed for | Current | Owner to confirm |
|---|---|---|---|
| Legal name of the seller behind "YBMG Studio" | Terms, privacy (who is responsible), footer | Not stated | ☐ |
| Legal form (e.g. sole proprietor / registered business / company) | Terms | Not stated | ☐ |
| Whether "YBMG Studio" is a registered trade name, and its exact spelling | Terms, footer, structured data | "YBMG Studio" | ☐ |
| Business address (postal; a P.O. box is acceptable where the law allows) | Terms; some consumer laws require it | Not stated | ☐ |
| Registration number (company or business ID), if one must be shown | Terms | Not stated | ☐ |
| VAT / tax number, if one must be shown (Polar collects VAT as merchant of record) | Terms | Not stated | ☐ |
| Country of establishment | Governing law (D2), privacy | Not stated | ☐ |
| Governing law and courts | Terms (D2) | Placeholder | ☐ |
| Who is responsible for personal data (controller) for the website and support email | Privacy policy | Not named; "Contact" section only | ☐ |
| Support / legal contact address | Terms, privacy | support@cliptika.app | ☐ confirm |
| Name shown to buyers in Polar's checkout and receipts | Consistency with the Terms | Polar organization setting | ☐ confirm it matches the Terms |
| Effective date of the Terms | Terms heading | Not set | ☐ set at approval |

---

## 8. Open consumer-law and Polar policy questions

These are questions for the owner, Polar or a lawyer. None of them blocks the website build, but they do block approval
of the Terms.

| # | Question | Why it matters | Who answers |
|---|---|---|---|
| Q1 | How do Polar's Buyer Terms apply the EU/UK 14-day withdrawal right to digital content? Does checkout collect the "immediate performance / loss of withdrawal" consent? | Polar is the seller to the consumer. Our 30-day no-reason refund exceeds 14 days, but the wording should not contradict Polar's. | Read Polar's Buyer Terms; ask Polar support if unclear |
| Q2 | Israeli Consumer Protection Law on cancelling distance transactions (if the business is in Israel, or sells to Israeli consumers): is a cancellation fee, a specific notice or an address required? | Our policy is a full refund within 30 days, so it is likely more generous. A required disclosure (for example the business address) may still apply. | Lawyer |
| Q3 | Is "provided as is" / exclusion of indirect losses enforceable as written for consumers in the main markets (EU, UK, Israel, US)? | The current text already says it doesn't limit liability the law doesn't allow limiting. A lawyer may prefer market-specific wording. | Lawyer |
| Q4 | Governing law and courts: owner's country with a consumer carve-out, or no clause? | EU/UK consumers keep their home-country protections regardless. | Owner + lawyer |
| Q5 | Polar's own Spanish (and other) translations of "merchant of record" | §6 Spanish rows should match Polar's wording if it exists | Owner (check Polar's localized checkout) |
| Q6 | Privacy: name a controller, legal bases (GDPR) and the right to complain to a regulator? | The policy explains data flows but does not name a controller or legal bases. EU/UK visitors and buyers may require them. | Lawyer |
| Q7 | Mac name sent at activation (D7) | Personal data in some cases; disclosed now; optional app change in 0.8.1 | Owner |
| Q8 | Does "Lifetime" (D4) need a minimum period, or does "for as long as we offer Cliptika" suffice? | Some regulators scrutinize "lifetime" claims | Owner + lawyer |
| Q9 | Fraud and chargeback: "we may deactivate" a shared or fraudulent key. Is this consistent with Polar's dispute process? | Avoid promising something Polar controls | Owner (Polar docs) |

Already settled, not to be re-opened: Polar's 10-day refund right (compatible with our policy); Polar's §9.2 reseller
disclosure (done on checkout fine print, Support and Terms); §9.5 material terms and refund disclosure (Terms and
pricing cards); payment fees not refunded to the merchant (accepted cost).

---

## 9. Regression evidence preserved

Website content is final as of `a02cf5d`, "Resolve the independent localization review in one pass". The results below
were recorded on that tree. The following commit adds only this document and status notes, so they still hold.

| Check | Result |
|---|---|
| `python3 tools/i18n_build.py --check` | PASS (60 pages: 12 × 5 languages) |
| `release_check.py`, `check_analytics.py` | PASS |
| `distribution_test.py`, `release_flow_test.py`, `verify_published_test.py`, `seo_test.py`, `launch_sequence_test.py` | OK |
| `node tests/i18n.test.js` / `organize` / `screenshot-model` / `text-direction` / `analytics-loader` | 23 / 31 / 13 / 32 / PASS |
| `node tests/lang-switch.test.mjs` | 148 checks passed |
| `node tests/umami-delivery.test.mjs` | 7 checks passed |
| `node tests/launch-qa.test.mjs` (mobile/tablet/desktop, RTL, overflow, coming-soon and launch states) | 3,725 checks passed |
| `python3 tools/l10n_export.py` | 949 strings, 0 missing, 0 mismatches |

Not run: `tests/safari_qa.py` (needs the owner's Safari setting) and real-browser checks on the deployed site (nothing
is deployed).
