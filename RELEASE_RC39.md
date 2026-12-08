# 1.0 RC39 — Main-map integration checkpoint

Cumulative development release, no Amap access required. No immediate installation is required.

- Open a downloaded map directly from the homepage's Smart journey tools / Offline reference section. The viewer uses the current map centre where covered, and the existing area chooser otherwise.
- Explicitly opened downloaded maps remain open when online services recover. Closing an explicitly opened view returns to the unchanged online map if ready; no page reload or route reset is required.
- Automatic fallback is deferred during active guidance rather than covering the navigation UI with a reference-only map. It resumes after guidance stops, unless a subsequent online-ready event cancels the deferred fallback.
- An outdated saved-map library response cannot replace a newer request's list. A navigation session starting during the library read also prevents the reference viewer from taking over.
- Current-route overlay refresh no longer overrides a user's saved route, preview, or None selection. Removing the current route clears its selected overlay safely.
- Cache generation v128; cumulative installer supports RC18–RC39. Existing downloaded areas, source data, local MapLibre and map hosting configuration are preserved by the installer.

Validation: 208/208 Node regression tests; browser saved-map integration (automatic fallback, manual opening, connection recovery, explicit route choice, deferred fallback, cleanup) and GPS fixture passed; deployment preflight verified 12 pages, 62 cache files and 186 references. The browser fixtures use synthetic road data and GPS readings. Full MapLibre integration into the homepage's offline mode, actual offline live turn-by-turn guidance for newly generated routes, rerouting while driving, complete railway data and indoor positioning, real toll fares, nationwide public hosting, device validation and production deployment remain outstanding. Amap, GitHub and Netlify unchanged.
