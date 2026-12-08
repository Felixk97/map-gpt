# Marauder’s Map Malaysia — 1.0 RC105

## Nearby search reliability
- Bundled and cached categories render immediately once available, instead of waiting for unrelated online categories. Online requests remain combined by category; per-category retry remains available. No live results are fabricated during failures.
- The optional bundled-place load is bounded to 1.8 seconds; each online endpoint has an 11-second deadline including response parsing. Cancelling a search stops waiting even if the fetch ignores abort and suppresses late UI results. Two configured endpoints are tried sequentially; both may still fail.
- Search cache keys distinguish exact map centre, radius, limit and bundled/online source. Positive online cache results are identified as cached offline; empty online results do not imply offline coverage. All writes enforce a 50-entry session cache bound.
- Search this map area re-runs selected categories around the current map centre without requiring individual reselection. Clear selections cancels pending work. Status distinguishes categories requiring retry.
- Legacy cache assertions use the release metadata instead of enumerating every version. Cache generation v194, internal build 196. No provider, GitHub or Netlify changes. True 3D, terrain and Amap remain deferred.

## Verification
- 400/400 Node regression tests, including six new nearby-search tests.
- Three focused Chromium simulations: progressive search/refresh/cancellation, existing combined search/retry, and regional map download/resume/deletion. These are simulated providers; actual live Overpass response speed and device/field behavior not verified.
- Public staging and preflight passed (12 pages, 69 shell files, 214 references).

## Installation
Extract separately and run `bash Install-RC105.command --no-source-setup --no-vector --start`. Use the same target folder and preview origin/port as previous releases to retain downloaded map data. Real service-worker cache reload, MapLibre and Malaysian station guidance still require device testing.
