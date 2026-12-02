# Cliptika 0.8 website review

This branch starts from the committed 0.7 website baseline. Run `python3 tools/serve-local.py 4888` from this worktree to review the English, German and Hebrew homepages at `http://localhost:4888/`, `/de/` and `/he/`.

The homepage introduces the Productivity Toolkit for Mac positioning. The existing 0.7 release page, compatibility statement, and Free and Pro details still describe that release. Quick Visuals is marked as in development. Compare Anything is marked as planned, with its scope under review. Both are described in the roadmap, outside the demos and plan lists.

## Spanish and Russian

The Spanish (`es.json`) and Russian (`ru.json`) draft catalogs cover the new homepage positioning, metadata and roadmap copy. The files use the existing catalog format. They can be merged into full catalogs once the rest of the site and demo strings are translated and the app’s localized feature names are confirmed. Before enabling either locale, review the full catalogs with native speakers and check the generated pages on desktop and mobile. Locale registration, language navigation, search indexing and Pages packaging remain limited to English, German and Hebrew in this preview.
