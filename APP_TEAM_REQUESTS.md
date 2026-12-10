# App-team items, reconciled with the frozen candidate (RC-D2)

**Reconciled on 2026-12-08.** The evidence is read-only:
- `git show`/`git grep` at `a3a33fa` in `Cliptika-0.8.0-Direct`, which is RC-D2, 0.8.0 build 27;
- the exported bundle `~/Documents/Cliptika-0.8.0-ReviewBuilds/Direct-RC-D2-a3a33fa/export/Cliptika.app`.

Nothing in the app repository or the candidate was changed. If a later candidate replaces RC-D2, re-run the checks in the
last section.

| # | Website claim | Verdict | Evidence in RC-D2 | Website action |
|---|---|---|---|---|
| A1 | "The optional Finder extension adds Cliptika actions to Finder." (Privacy) | **Confirmed** | `Contents/PlugIns/CliptikaFinderExtension.appex` is embedded, with `NSExtensionPointIdentifier` = `com.apple.FinderSync`. Onboarding checks `FIFinderSyncController.isExtensionEnabled`. | none |
| A2 | Deactivate This Mac frees the Mac at Polar (Privacy, Support, Terms) | **Confirmed, needs internet** | `CliptikaPolarLicensing.swift`: `deactivateThisMac()` → `POST v1/customer-portal/license-keys/deactivate`. Only if Polar confirms is the local record removed and the Mac returns to Free. If offline it fails and the licence stays on this Mac (check "deactivate offline → licence kept on this Mac"). | Support now says it needs an internet connection |
| A3 | Lens reads the selection once when opened; never password fields; never stored (Privacy) | **Confirmed** | `LensContextResolver.resolve()` → `DirectSelectedText.read(pid)`, called from `LensWindowController.show()` (Lens invoked). It also runs when the user grants Finder access inside the open Lens. `AXSecureTextField` (role or subrole) returns nil. The text lives only in the Lens session context. | none |
| B1 | Price in the app | **Mismatch after day 30** | `CliptikaPolarConfig.displayPrice = "$14.99"` feeds the Lifetime card on the Pro page (line 373). The app's Buy button opens the same Polar checkout link as the website. | Owner/app decision below |
| B2 | A discounted purchase needs no app change | **Confirmed** | The licence key comes from the Polar product benefit, whatever the price paid. The app validates keys, never prices. The discount is preset on the checkout link, so in-app purchases get it too. | none |
| C1 | When Polar can't be reached | **Partly as drafted** | Offline, timeouts, 429 and 5xx never remove Pro (DL-5, "offline access indefinitely"). Only an *authoritative* Polar answer removes it: revoked, disabled, expired, activation gone, or 404 unknown key. So Pro keeps working for as long as the key stays valid at Polar. It would stop if the Polar organisation or key were deleted while the app can still reach Polar. | Terms clause reworded to match (still pending owner approval) |
| C2 | Refunds | **Confirmed, with a delay** | Refund with "revoke benefits" → the next successful validation (every 24 h, retry after 6 h) returns "no longer active" → Pro is removed. A refunded customer who stays offline keeps Pro until they are next online (accepted limitation in the source). | Terms refund paragraph says "at its next online license check (about once a day)" |
| C3 | Up to 2 Macs | **App side confirmed; Polar setting unverified** | The app relies on Polar's 403 "activation limit already reached" (DL-3: 2 Macs) and shows "This license is already active on 2 Macs…". The limit itself is the Polar benefit's setting. | Owner checks the Polar benefit `limit_activations = 2` (OWNER_SETUP.md) |
| D1–D3 | Release pipeline | **Confirmed** | `website-release.json` for RC-D2 has build 27, the DMG `…/v0.8.0/Cliptika-0.8.0.dmg`, and `releaseDate` 2026-12-08, which is the prepare date. The website passes `--date <launch day>`. | none |

## Localization note for 0.8.1 (not blocking)

- **E1 Hebrew "לוח" alone.** About 88 Hebrew app strings call the clipboard "לוח" (e.g. "כל הלוח", "היסטוריית הלוח",
  "הגדרות ‹ לוח"). The website now always says "לוח ההעתקה", except where it quotes an exact app label. Suggest the app
  adopt "לוח ההעתקה" in 0.8.1 so the site's quoted labels can follow.
- **E2 Signed 0.8.0 release notes (RH-0033 to RH-0036).** The reviewer proposes, for the next notes: de, use the formal
  "Sie" form throughout ("Verwandeln Sie…", "Arbeiten Sie…"; RH-0033/34/35); he RH-0036 "רכישה אחת, עד שני מחשבי Mac,
  ושימוש גם ללא חיבור לאינטרנט." The signed 0.8.0 notes stay as they are.
- **E3 App labels the reviewer would rename.** The website keeps quoting the app's labels exactly, so these wait for the app:
  - Trim: de "Kürzen" / "Zeilen kürzen", he "קיצוץ" / "קיצוץ שורות". The reviewer suggests de "Leerzeichen entfernen" and he
    "הסרת רווחים", which describe whitespace trimming better.
  - Recent Clipboard: de "Letzte Zwischenablage", es "Portapapeles reciente", ru "Недавнее в буфере обмена". The reviewer
    suggests wording closer to "recent clipboard items".
  - Export Latest…: he "ייצוא האחרונה…", de "Neuestes exportieren …", es "Exportar la más reciente…". The reviewer
    suggests naming the object (the latest image).
  - Stack (he): the app keeps the English "Stack". The reviewer suggests a Hebrew term.
  See `L10N_REVIEW_RESOLUTION.md` → Rejected corrections for the exact proposals. When the app changes, the website
  catalogs follow in the same release.

## B1 (the in-app price): resolved in RC-D3

RC-D3 (`5c55658`, build 28) sets `displayPrice = ""`: the app states no amount and its Pro page says the current
price is shown at checkout. Nothing below needs a decision any more; it is kept as the record of the RC-D2 finding.


During the 30-day offer, the app's "$14.99" matches the checkout. From day 31, checkout charges $19.99 but RC-D2 still
shows $14.99. The checkout page shows the real price before payment, but the mismatch is misleading.

The website cannot fix this, and RC-D2 is frozen. Options:
1. **Recommended: ship 0.8.1 before the offer ends.** Show no fixed price in the app (for example "Buy Lifetime Pro", where
   the price is shown at checkout), or show $19.99. Sparkle delivers it to Direct users. The website's Release History and
   feed take it through `release_import.py` as usual.
2. Launch with a candidate that already has this change instead of RC-D2. This needs a new candidate and QA.
3. Accept the mismatch for users who never update, and say in Terms or Support that the checkout price applies. This is
   not recommended.

## Re-check commands (read-only) for a newer candidate

```bash
cd ~/Documents/Cliptika-0.8.0-Direct; R=<candidate commit>
git grep -n "displayPrice\|revalidationInterval" $R -- Halo/Halo/Entitlements/Direct/CliptikaPolarLicensing.swift
git grep -n "DirectSelectedText.read" $R -- '*.swift'
ls <ReviewBuilds>/<candidate>/export/Cliptika.app/Contents/PlugIns/
```
