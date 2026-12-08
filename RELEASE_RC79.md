# RC79 — Consolidated RC78 feedback

## Implemented
- Saved regional map ID, camera centre, zoom/span, rotation, tilt and map mode stored locally; catalogue starts from downloaded data, reopens the prior regional view after reload, and clears restoration on explicit close. No stored region deletion or migration.
- Explore opens with one search field. Selecting a result focuses the online map and enables Directions. Enter triggers a fresh query when suggestions are not ready; stale suggestion rows are cleared on input.
- Continuous mobile journey-sheet resizing via pointer drag; compact settings and saved journeys navigation.
- Single visible custom area download action in the map picker; coordinate and dimensions retained internally. Simplified saved map actions.
- Offline search groups road segments by normalized street name, and highlights matched geometry. A/B markers and centre crosshair are shown while planning; search can position the crosshair. Existing route calculation unchanged.
- Local material texture import and separate terrain preview removed from normal viewer UI; standard terrain shading and building extrusions can be combined. Optional illustrative 6 m height for unknown buildings, disabled by default; does not modify saved geographic data.
- Optional installed MapLibre runtime automatically attempted in the standard offline view; compatible Canvas fallback retained, including for route endpoint planning. No bundled WebGL runtime. Standalone vector URL retained for compatibility and diagnostics, not exposed in normal map settings.
- Searchable rail origin/destination and airport fare selectors; compact station platform/direction cards. Existing static reference limitations remain.
- Local grid publisher uses attributed elevation grids in `data-source/terrain-dem` if available. Existing downloads are not silently updated. Real terrain requires elevation input and a regenerated map.

## Tests executed
321 JavaScript regression tests passed (updated release assertions and replaced the obsolete texture-UI assertion with removal check). New RC79 desktop/mobile synthetic map/rail UI checks passed. Mock persisted storage restoration after simulated reload passed, including reloaded saved map content and 3D mode. Online/offline fallback simulation passed. Embedded JavaScript syntax and public preflight passed (12 pages, 66 cached resources, 195 references). Fresh installation and RC78 upgrade passed; an existing local data sentinel was preserved. Three local preview tests passed. Actual browser acceptance was attempted but Chromium refused localhost before app load (ERR_BLOCKED_BY_ADMINISTRATOR).

## Outstanding / not verified
Real MacBook refresh and live search provider, actual MapLibre/WebGL rendering and automatic engine handoff, true elevation-aligned 3D navigation, local Malaysian elevation data, nationwide coverage and moving route recovery. Full direct endpoint tapping, grouped railway interchanges, station cards integrated into the online map and automatically integrated airport fare display are not completed. No actual road or station test. This is a development release, not a navigation safety certification. GitHub and Netlify untouched.

## MacBook
Stop the old server, extract RC79 separately, then run `bash Install-RC79.command --no-source-setup --start` in the extracted directory. This optionally attempts the pinned local MapLibre install; add `--no-vector` only if you need to skip that download. Keep the same browser and address (127.0.0.1:8001). Prepare the offline viewer online before disconnecting. Do not clear site data. Terrain data preparation is a separate step: use `scripts/prepare-terrain-data.py` after reviewing its license, with output `data-source/terrain-dem`, then prepare new map cells / update your saved area. The install does not download elevation data automatically.
