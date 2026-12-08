# Marauder’s Map 1.0 RC74 — Fine elevation grids and terrain continuity

- Optional local DEM preparation at 1022 or 2044 intervals per half degree (about 54 m or 27 m spacing near the equator, versus about 109 m at 511). This is sample spacing, not a guarantee of source accuracy. Copernicus GLO-30 is a surface model, not a bare-earth model; nearest-pixel sampling does not create additional information. The default remains 511 intervals. Fine grids are split into 512 × 512 subgrids with shared boundary samples; no new on-device format is required. Legacy single-block grids remain readable. Do not mix old and new resolution files in the same block; use a new staging folder.
- Publisher indexes the grid files, reads only those intersecting each fine publishing cell and clips samples to that area before existing section subdivision. Source revision changes when DEM files change. This is developer-side infrastructure, not actual nationwide publication. Higher resolution increases storage, publishing time and rendering load substantially. Close zoom may be required; full-area limits remain in force.
- Terrain lighting is averaged across matching source, location and height at tile boundaries. Conflicting coincident heights from the same source suppress affected cells rather than creating misleading slopes. Dense terrain has a bounded viewport fallback in standard and optional vector terrain modes. 3D reference relief shares the absolute elevation palette and gradient fill. No alteration to road/GPS coordinates or active routing. Terrain and 3D remain optional.

## Real data workflow (developer only)
Review licence and attribution requirements from RC72. Example for a small KL pilot on a connected machine:
```
python3 scripts/prepare-terrain-data.py --bbox 101.65 3.10 101.70 3.15 --intervals 2044 --output dem-fine-staging --accept-license
python3 scripts/test-full-acceptance.py --setup --dem-dir dem-fine-staging --report acceptance-report.json
```
This may fetch large source files and requires Rasterio, NumPy, Osmium, Node and Chromium. No paid Google Maps API. Actual end-to-end publishing, MapLibre rendering and real-origin storage/reload remain blocked or unverified in this environment; real nationwide map data is not supplied. Landmark models and real textures remain outstanding, and live terrain navigation and moving automatic rerouting are not certified. Existing downloads require a new published revision to acquire finer terrain. GitHub and Netlify unchanged.
