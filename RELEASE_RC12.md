# Marauder’s Map 1.0 RC12 — Custom offline area selection

## Changes
- Download offline map opens a visual custom selector (0.5–100 km square); coordinate and numeric width entry work without the online preview. Select a name, location and coverage, check available map sections and estimated storage/network bytes, then download. No live Overpass requests in custom package mode.
- Combine intersecting sections from published packages and downloaded local packages. The percentage describes union of available rectangular section footprints, not an assurance of road data completeness. If coverage is incomplete, users must explicitly opt in to download only the available sections. Areas with no coverage cannot be downloaded by this mode. Whole sections are downloaded; some may extend outside the selection. Package limits: 2,000 sections / 1.5 GB, subject to browser quota. Reuse already stored valid section bytes, verify SHA-256, pause/resume, and open as one styled regional map. Custom packages are independently stored, so there may be duplicate bytes in device storage; deletion does not remove original regions. The previous live neighborhood downloader remains available for small unpublished areas.
- Existing package and IndexedDB formats retained. Existing 52-section KL pilot is reusable without regenerating or downloading it again. The full ZIP does not include the user's locally generated KL dataset. Published coverage outside the KL pilot requires a publisher to generate and host it first. The MapLibre dependency could not be fetched (DNS failure), so offline display continues to use the RC11 Canvas engine. No full offline routing, MapLibre parity, automatic online/offline switch or nationwide data claimed.

## Upgrade without losing downloaded data
Stop the local Python server. Run `bash ~/Downloads/update_to_rc12.sh` (optionally pass the existing RC10 or RC11 application directory as the first argument). It validates the installed version, backs up and updates source files, stages and verifies the public directory, and does not modify data/ or browser storage. Keep the same browser profile, origin and port. Restart with `python3 -m http.server 8001 --bind 127.0.0.1 --directory "$HOME/Downloads/marauders_map_1.0_RC10_netlify/dist"`. Refresh the home page; click Prepare offline viewer only to refresh cached files; then Download offline map.

## Publisher tool (optional; end users do not run this)
Generate additional published sections from the existing local Malaysia/Singapore/Brunei PBF. It reuses completed sections, subdivides dense sections, validates against the actual application limits, stages the public files and retains existing catalog entries with other IDs. Example (100 km main-road package, not full street coverage):

```
cd ~/Downloads/marauders_map_1.0_RC10_netlify
python3 scripts/generate-custom-region.py --center 3.139 101.6869 --width-km 100 --id central-main-roads --name 'Central region main roads' --detail regional --plan-only
# Remove --plan-only to generate actual data. Use --source /path/to/source.osm.pbf if needed.
```

Use `--detail streets` for residential streets and footways (no buildings; considerably larger), or `--detail detail` for buildings (may exceed package limits; smaller areas recommended). For larger coverage, publish separate regional packages with distinct IDs. Actual extraction depends on installed Osmium and the local dataset. Only the planning and syntax checks for this new generalized generator have run here; real data generation has not been exercised. Package files are local until separately hosted. Do not expose private source files or raw PBF in the public directory.

## Verification
108/108 Node tests; 3 Chromium browser simulations (custom download, earlier package manager, neighboring sections); public preflight 11 entries, 50 offline cache files, 144 references, cache v100. No live MapLibre or real-data custom download, physical offline reload or GitHub/Netlify deployment validated in this environment.
