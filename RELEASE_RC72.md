# Marauder’s Map 1.0 RC72 — Real elevation preparation and live terrain reference

## Implemented
- `scripts/prepare-terrain-data.py` plans public Copernicus GLO-30 GeoTIFF acquisitions for a developer-selected rectangle. It bounds the tile count, requires explicit license acceptance for download, validates expected CRS/geographic bounds and raster dimensions, caches validated inputs with local SHA-256 digests, retains source attribution and a provenance manifest, and stages conversion in a new directory. Missing samples stay null. A tile missing from the source fails preparation; no fabricated sea or elevation data. The 30 m source is a digital surface model (DSM), not a bare-earth terrain model; the current publisher samples at its existing grid resolution (default ~109 m with 511 intervals). SHA-256 digests protect local cached bytes, not an independently authenticated upstream checksum. Source revisions and overlapping cells still need review. No paid Google API.
- Combined terrain preview displays the current GPS position and approximate accuracy only for a fix no older than ten seconds, with accuracy 25 m or better, over valid sampled elevation. GPS height is inferred from the surface, not measured altitude. This is a reference preview; the ordinary navigation map remains the primary guidance surface. Standard mode remains the default. No automatic moving rerouting was enabled.
- The isolated acceptance runner accepts `--dem-dir` and checks for attributed elevation samples in the published pilot, alongside roads/buildings. CI configuration adds the GeoTIFF fixture checks. No workflow was uploaded or run on GitHub.

## Developer commands (not required for end users)
Review https://registry.opendata.aws/copernicus-dem/ and the applicable source licence linked by the plan. The source is Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

```
python3 scripts/prepare-terrain-data.py --bbox 101.65 3.10 101.70 3.15 --plan-only
python3 -m pip install rasterio numpy
# After reviewing the license, using a new staging directory:
python3 scripts/prepare-terrain-data.py --bbox 101.65 3.10 101.70 3.15 --output dem-staging --accept-license
python3 scripts/test-full-acceptance.py --setup --dem-dir dem-staging --report acceptance-report.json
```

The last command prepares missing MapLibre and PBF dependencies, runs an isolated Malaysian pilot and browser acceptance, and does not publish data to hosting. Keep existing map downloads. Expand coverage only after the pilot passes. Some requested degree tiles may be unavailable; preparation fails without promoting a partial output. No large download or deployment was performed in this environment.

## Validation
302 Node regression tests passed; three GeoTIFF fixture scripts passed; desktop and mobile Canvas map simulations passed with synthetic geographic data and no network requests; public preflight 12 pages, 66 cached resources and 197 references. Actual MapLibre and Copernicus endpoints cannot resolve in this environment; Osmium and actual PBF are absent. The real-origin browser test is blocked before page load by browser policy. The package contains no published nationwide detailed map cells. Licensed photographic textures, glTF landmarks, full live terrain navigation, moving automatic route replacement, real device GPS/speech and nationwide hosting are still pending. Existing background calculation remains experimental. No GitHub/Netlify changes.
