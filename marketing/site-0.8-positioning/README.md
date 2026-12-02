# Cliptika 0.8 positioning draft

The product positioning and headline are approved. The local website is a positioning draft. Visual direction and final marketing refinement are deferred to Claude closer to the 0.8 release.

## Approved positioning

**Product category**

Productivity Toolkit for Mac

**Primary headline**

Make more of what you copy.

**Supporting headline**

Capture, organize, transform and create with powerful everyday tools, right on your Mac.

**Product pillars**

- Capture
- Organize
- Transform
- Create

The clipboard is the foundation. Cliptika helps people work with text, images, files and data in the apps they already use.

## Local draft

This branch starts from the committed 0.7 website baseline. Run `python3 tools/serve-local.py 4888` from this worktree to review the English, German and Hebrew homepages at `http://localhost:4888/`, `/de/` and `/he/`.

The homepage introduces the Productivity Toolkit for Mac positioning. The existing 0.7 release page, compatibility statement, and Free and Pro details still describe that release. Quick Visuals is marked as in development. Compare Anything is marked as planned, with its scope under review. Both are described in the roadmap, outside the demos and plan lists.

## Spanish and Russian

The Spanish (`es.json`) and Russian (`ru.json`) draft catalogs cover the new homepage positioning, metadata and roadmap copy. The files use the existing catalog format. They can be merged into full catalogs once the rest of the site and demo strings are translated and the app’s localized feature names are confirmed. Before enabling either locale, review the full catalogs with native speakers and check the generated pages on desktop and mobile. Locale registration, language navigation, search indexing and Pages packaging remain limited to English, German and Hebrew in this preview.
