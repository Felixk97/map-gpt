# Marauder’s Map 1.0 RC13 — User-selected offline grid

## What changed
- Download an independently sized rectangle (0.5–100 km width and height), from a visual preview or coordinate inputs. No preset city is required. The application calculates which fixed 0.05° grid cells intersect the rectangle and looks up only the corresponding half-degree index blocks. Available legacy sections can still be used, including the previously generated KL pilot. Empty, unpublished and failed cell lookups do not count as actual map coverage. A partial download requires explicit user consent. Whole cells may extend beyond the selected boundary.
- Newly downloaded section bytes are stored by SHA-256 in IndexedDB, with transactional references shared between packages. Overlap reuses verified bytes without duplicate payloads; deleting one selection preserves bytes referenced by another. Legacy raw records remain readable and may still occupy their original storage. Size estimates are approximate; browser metadata overhead and legacy copies may increase real usage. Existing package formats, pause/resume and regional search are retained.
- A developer-only fixed-grid publisher builds independent street-map cells from the local Malaysia/Singapore/Brunei OSM PBF. It uses batched coarse extracts, finer cell extraction, dense-section subdivision, per-section validation and immutable revisioned file paths. Completed cells are tracked so the process can resume; one publisher at a time. It is not a preset-city publisher. No synthetic fixture data is shipped as live data.
- The default nationwide planning envelopes include both Peninsular Malaysia and East Malaysia and some ocean/neighbouring territory (54,000 candidate grid cells; not an official national boundary). This is **not** 54,000 generated cells. The nationwide real source data is not included. Actual publication and hosting remain required. The publisher requires Osmium and Node.js on the developer's computer and has not run against real PBF data in this environment. Existing legacy KL data stays available.
- The data format is existing OSM JSON street geometry in grid sections, not MapLibre MVT or PMTiles. Offline rendering still uses the RC11 Canvas renderer. Buildings/parks/water expansion, true professional offline vector tiles, unified online/offline map engine and full offline routing remain pending. No GitHub or Netlify changes.

## Update an existing installation
Stop the local Python server; run `bash ~/Downloads/update_to_rc13.sh` (optionally pass the existing RC10–RC12 application directory as an argument). The updater backs up source, preserves data/ and browser storage, stages and verifies dist. Restart on the existing port, for example:

```
cd ~/Downloads/marauders_map_1.0_RC10_netlify
python3 -m http.server 8001 --bind 127.0.0.1 --directory dist
```

Refresh and prepare the offline viewer again. Keep the same browser profile and origin. Settings → Offline & saved maps → Download offline map. Choose any rectangle, check coverage and size, and download available data. Existing regional downloads remain visible.

## Developer-only data publishing (not an end-user action)

```
python3 scripts/publish-map-grid.py --nationwide --plan-only
```

The plan is read-only. For a limited first actual pilot, choose an arbitrary bounding box (west south east north), and optionally use `--max-cells` to cap the work. Example: `python3 scripts/publish-map-grid.py --bbox 100.30 5.40 100.40 5.45 --max-cells 4`. This is just a validation example, not an end-user preset. For nationwide generation use `--nationwide` without `--plan-only`; allow sufficient time/storage and test smaller extraction first. If the source is not in the default Downloads path, use `--source /path/to/existing.osm.pbf`. This script does not download the source. It writes `data/grid/b*.json` and `data/regions/grid-*` directories; old data is retained. Run `node scripts/stage-public.js && node scripts/verify-public.js` after generation for local preview. Do not commit the raw PBF or `.grid-build` working directory to GitHub. Large national datasets may need a separate static object/CDN host rather than Netlify. For a separate host, upload the grid index and matching immutable payload directories at the same relative `data/` paths, allow HTTPS CORS for the app origin and set `GRID_BASE_URL` in `assets/grid-source.js` to the host directory. Keep old revision files while old saved packages can be resumed. OSM attribution/ODbL applies.

## Tests
New grid planner and publisher unit tests use synthetic map features with actual SHA-256 checks. Browser test uses simulated provider and IndexedDB. The earlier RC12 browser simulation also passes. Real Osmium extraction, browser service-worker reload, actual nationwide coverage, real-device storage quota/performance and live network download are still unverified.
