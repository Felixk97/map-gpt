# 1.0 RC32 — Consolidated development candidate

This candidate merges all six RC31 patch payloads in their original sequence, including NativeFrame and NearbyIcons. It retains the native OpenFreeMap startup, inline MapHealth, verified frame handoff and independent 2D fallback. It does not claim a new live MapLibre test. The RC31 original release notes describe the superseded basic-first startup, not this candidate.

## New changes
- Remove duplicate native zoom controls while retaining the compass, label and explain the custom zoom controls, guard zoom and layout resizing before map readiness.
- Fix nearby Overpass bounding box to use MapLibre `lng`, not `lon`; validate location coordinates, accept valid zero coordinates, sort results by distance to the search centre, tolerate absent tags and invalid elements.
- Cancel obsolete nearby requests on new category selection, mode change or clear; ignore late snapshot and live responses. Timeout live requests after 25 seconds and handle offline/unavailable search explicitly.
- If a bundled category has no nearby results, use its live query where supported and connected. Local snapshot results retain their data-date label. No invented live providers for unsupported categories.
- Nearby results select the destination in the app without opening Waze, invalidate an old route, retain the selected coordinates and allow normal route calculation.
- Cache generation v121; cumulative installer supports RC18–RC32 and does not overwrite existing local map data or vendor files.
- Single automated QA entry point: `python3 scripts/test-consolidated.py --browser` (Node, Python, Playwright and Chromium required for all checks). The updated startup browser fixture tests the native-frame path rather than abandoned basic-first behavior.

## Verified in development environment
- 179/179 Node regression tests; 11 browser fixture scripts; four Python data/setup test scripts (including source bootstrap, local server and extraction fixtures); 8 inline script syntax checks plus JS syntax checks; public preflight 12 pages, 62 offline cache files, 186 references.
- Cumulative installation on copies of RC18 and RC31 preserves existing local data. No user device, browser storage, GitHub or Netlify changed.
- Transit stress simulation: 30 starts and 30 stops, all GPS subscriptions cleared; stale callbacks ignored. Driving, arrival, interface language, offline search/routing previews, offline map viewer and icon fixtures checked.

## Still to verify or implement
- Actual full homepage render on MacBook, real device offline reload, voice output and real GPS; use existing diagnostic and acceptance tooling. Online nearby provider accuracy and availability need live tests. The bundled MapLibre runtime and actual Malaysian PBF are not in this distribution.
- Full live offline turn-by-turn and moving reroute, complete mapped/verified lane or platform coverage, nationwide map-data hosting and verified nationwide offline toll data remain incomplete. Existing stationary offline route previews are not validated driving instructions.
- Netlify production deployment and actual field tests remain pending. Do not install individual RC31 patches on top of this candidate.

## Eventual one-shot acceptance
When ready to install, extract this candidate into a separate directory, stop the old preview, and run `bash Install-RC32.command --start --no-source-setup`. Keep the same browser profile and `http://127.0.0.1:8001`. Do not delete downloaded maps. Verify full homepage, nearby categories, route selection, existing Lumut map, 2D/3D switch, offline reload and connection recovery while stationary. Verify driving and transit guidance separately with safe field tests. No installation needed during continued development.
