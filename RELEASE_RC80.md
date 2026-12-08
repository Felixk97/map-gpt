# RC80 — Compact navigation and saved route access

## Changes
- Searchable, filterable saved driving/walking route cards with a schematic drawn from the saved route's actual geometry. Opening a card retains the existing saved-route navigation and parking tools. Rail saved journeys remain accessible through the rail link; not merged into the same data library.
- Saved routes and Parking shortcuts on both downloaded map entry points; online blue P shortcut opens existing nearby parking or current driving route facilities. A regional route preview can explicitly be saved for parking planning, subject to GPS stopped and saved-route library checks. Parking and route library still use the separate saved navigation page behind these shortcuts.
- Compact driving action buttons, shorter offline recovery wording, no duplicate/self-label navigation tooltip, shorter settings rows and labels, consistent checkbox and select sizing; technical offline map diagnostics grouped under Map information.
- Removed manual transit service exclusions from the normal online results. Schematic rail network overlays no longer displayed; verified/mapped shapes and station markers retained, as well as journey walking links. Missing track shapes therefore leave gaps rather than drawing fictional alignments.
- Intro plays once per tab session, with manual replay still available. Saved regional map manager normalizes stale entry query/hash parameters when opening a map; main-map fallback additionally persists active downloaded area and camera locally, and preserves the checkpoint on pagehide. Explicit close clears the checkpoint.
- Vector 3D requests zoom >=16, where extrusions are visible. Optional illustrative 6 m heights for missing building heights in vector mode, matching Canvas intent; no edits to stored map data. Compact vector controls. Actual map rendering still depends on source geometry and locally available MapLibre. Terrain requires real elevation coverage; not fabricated.

## Verification
324/324 JS regression checks, including three new RC80 checks. Five selected browser simulation scripts passed: saved-route cards, RC79 UI, RC79 simulated reload, online/offline fallback, linked driving/walking routes. Embedded script syntax, public build (12 pages, 66 cache resources, 199 references), fresh install and RC79 upgrade passed. Existing data-source sentinel preserved. Real-origin offline test attempted; browser returned ERR_BLOCKED_BY_ADMINISTRATOR before app loaded. No live provider, physical navigation, actual MapLibre, or real terrain acceptance test passed in this environment.

## Remaining
Full map-first integration of saved route detail and rail libraries; complete consistent controls on legacy pages; real elevation data preparation/update, true terrain-aligned 3D navigation, actual building appearance in Seputeh, real-device reload and automatic map restore, actual live search/provider tests, and field navigation validation. GitHub and Netlify unchanged. Do not clear browser data. Use same local origin.

## Install
Stop local server, extract separately, run `bash Install-RC80.command --no-source-setup --start`. Add `--no-vector` only if skipping optional MapLibre install. Use existing address http://127.0.0.1:8001/index.html.
