# Marauder’s Map 1.0 RC73 — Terrain readability and expanded acceptance

## Changes
- Standard offline terrain has a continuous absolute-elevation colour ramp (lowland greens through warm highland tones), plus independently interpolated slope lighting. Colours indicate surface elevation, not actual vegetation or land use. The optional vector renderer uses the same ramp per triangle; actual MapLibre rendering is still unverified. Off-screen triangles are skipped when painting the Canvas map. Existing roads, contours, GPS and navigation projection are retained; standard mode is still the default.
- In Canvas terrain mode, imported contour paths wholly outside the sampled elevation extent are no longer dropped merely because generated contours are present elsewhere. Paths crossing that extent are conservatively suppressed when generated contours are available; missing interior cells are not interpolated or filled. This does not provide continuous terrain coverage where source data is absent.
- The extended audit (`scripts/test-extended.py`) records every selected test independently, rather than stopping at the first failure. It covers JS regressions, build/integrity, ten Python extraction and DEM fixtures, and 31 current browser simulation scripts. Screenshots from the current terrain and parking-option fixtures use a portable temporary output folder or `MARAUDERS_TEST_OUTPUT`. Old version-specific tests now recognise cache v162. The real acceptance runner explicitly reports absent elevation data instead of silently omitting it.

## Developer acceptance (no end-user installation required yet)
```
python3 scripts/test-extended.py --report extended-report.json
python3 scripts/test-full-acceptance.py --report acceptance-report.json
```
For real data, review the DEM licence and attribution instructions in RELEASE_RC72.md, then on an internet-connected developer computer:
```
python3 -m pip install rasterio numpy playwright beautifulsoup4
python3 -m playwright install chromium
python3 scripts/prepare-terrain-data.py --bbox 101.65 3.10 101.70 3.15 --output dem-staging --accept-license
python3 scripts/test-full-acceptance.py --setup --dem-dir dem-staging --report acceptance-report.json
```
The last command may download large PBF and runtime dependencies and prepare an isolated pilot. It does not publish nationwide maps or certify field navigation. Existing data and saved maps must be retained. No paid API, GitHub or Netlify deployment changes.

## Limits
Real Malaysian source and elevation files and Osmium are missing here; npm, Copernicus and Geofabrik hostnames could not resolve. Browser policy rejects localhost before the application loads. Actual service worker reload, MapLibre rendering, physical driving/GPS/voice, railway platform accuracy, photographic textures and landmark models, nationwide hosting, live terrain-aware navigation and moving automatic replacement remain unverified or incomplete. Do not infer them from fixture results. No nationwide detailed cells are bundled.
