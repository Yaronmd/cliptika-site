# Requests to the Cliptika app team (from the website, 2026-12-08)

The website was prepared without changing the app repositories. The website states the items below. Please confirm each
one against the **final Direct build** (RC-D2 or later), or tell us what to change.

Answer per item:
- **Yes** — the website keeps the text as is; or
- **No / different** — give the correct behaviour; the website updates its text in all five languages before launch.

Until all three privacy claims (A1–A3) are confirmed, `release.json` `direct.verified.privacyPolicy` stays `false`, and the
deploy gate blocks the direct launch.

## Privacy claims (privacy.html, all five languages)

| # | Website text (English) | Question for the app team | Evidence seen so far |
|---|---|---|---|
| A1 | "The optional Finder extension adds Cliptika actions to Finder." (Privacy › Permissions) | Does the Finder extension ship and work in the **Direct** build, i.e. Developer ID with no App Store sandbox? If it does not ship, we remove the sentence. | Not verified in the Direct build. |
| A2 | "Deactivate This Mac" frees that Mac's activation with Polar (Privacy › License checks; Support › Move to another Mac; Terms › Your license). | Does choosing **Deactivate This Mac** call Polar to release the activation, so the seat becomes available at once? Or does it only clear the key locally, so the customer must free the Mac in the Polar portal? | The menu label exists in `Localizable.xcstrings`; the network behaviour has not been verified. |
| A3 | "When you open Lens, Cliptika also uses [Accessibility] to read the text selected in the app you're using, once, so Lens can offer actions on it; it never reads password fields and doesn't store that text." | Is the selected text read **only** when the user invokes Lens (⌥A or the menu)? Is it never read from secure text fields, and never persisted or logged? | `Cliptika-0.8.0-Direct/Halo/Halo/Context/DirectSelectedText.swift` doc comment says exactly this. Please confirm for the shipped code path. |

## Pricing (launch offer)

**B1 — the hardcoded price in the app.**
- `Cliptika-0.8.0-Direct/Halo/Halo/Entitlements/Direct/CliptikaPolarLicensing.swift:47` has `static let displayPrice = "$14.99"`.
- The owner's pricing is:
  - $19.99 regular;
  - $14.99 launch offer for the first 30 days after the public launch.
- After day 30 the app would still show $14.99, while the website and Polar checkout show $19.99.

Please choose one option:
- (a) Show no price in the app, for example "Get Lifetime Pro" opening the website or the checkout. This is the simplest
  option and is never stale.
- (b) Show "$19.99", and leave the offer to the website and checkout.
- (c) Ship a build before day 30 that changes it.

The website team recommends (a).

**B2 — the offer timing.**
- The launch offer is a time-limited Polar discount on the same Lifetime Pro product. It needs no app change.
- Please confirm that the app needs no new product ID and no special handling for discounted purchases. The license key
  should be identical.

## Licensing behaviour the Terms draft relies on

**C1 — when Polar cannot be reached.**
- The draft Terms say: "We may stop developing Cliptika; the copy you have installed keeps working, and Lifetime Pro stays
  active on Macs where it is activated."
- Support says: "Pro keeps working without an internet connection."
- What does the app do when the daily license check fails, whether for a few days or permanently (for example, if the Polar
  account ends)? Is there a grace period? Does Pro ever turn off on its own?
- The clause stays marked as pending until you answer.

**C2 — refunds.**
- The draft refund policy says a refund "stops the license key working on all Macs". Polar revokes the license key when a
  refund is issued with "revoke benefits", which is preselected for one-time purchases.
- When does an already-activated Mac notice? At the next daily check? Is Pro then disabled?

**C3 — activation limit.**
- Lifetime Pro is "up to 2 Macs at a time" (Support, Download FAQ, Terms).
- Please confirm that the Polar license key's activation limit is 2 in the final product configuration.

## Release pipeline (already in LAUNCH_READINESS.md §4)

- **D1**: `website-release.json.releaseDate` is the prepare date. The website passes the publication date with `--date`.
- **D2**: Build numbers must increase with every release. The website importer now refuses a stage whose build is not
  above every imported build, because Sparkle would never offer it.
- **D3**: Keep these file names:
  - `Cliptika-X.Y.Z.dmg`, under `/releases/download/vX.Y.Z/`;
  - `Cliptika-X.Y.Z.html` and `Cliptika-X.Y.Z.<lang>.html` for the notes.
