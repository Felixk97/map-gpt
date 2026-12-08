# Marauder’s Map 1.0 RC10 — Regional offline package infrastructure

RC9's live Overpass downloader is retained without increasing its request limits. RC10 adds a separate manager under Settings > Offline & saved maps > Regional map packages. It prepares the existing service worker first, then opens the manager. Each published package consists of immutable JSON sections, with a declared byte size, SHA-256 hash, map detail and source date. Sections are fetched sequentially from static same-origin paths, checked for completeness and parsed by the existing bounded map normalizer before being saved in a separate IndexedDB database. Paused or failed transfers retain completed sections and resume at the next missing section. Storage estimation is checked before downloading when the browser supports it; persistent storage is requested but not guaranteed. Existing neighbourhood maps remain unchanged. No bulk download from public tile servers and no repeated automatic Overpass requests.

Regional sections can be opened one at a time for offline map viewing, local street/place search, GPS and saved-route overlay. Regional routing is deliberately disabled: source extracts, cross-section connectivity, full turn restrictions and route quality have not been validated. Existing RC9 neighbourhood local path previews remain available. The package schema allows up to 2,000 sections and 1.5 GB raw JSON per package; each section has existing per-profile size, geometry and 8 MB limits. These are software caps, not a guarantee of device storage or map coverage. Browser storage can be removed or evicted. No actual KL, Klang Valley, Penang, Selangor or nationwide packages are included; DNS/network access to the external data source failed in this environment. The public catalog is intentionally empty until valid real data is generated.

## Generate actual packages on a computer with internet access

1. Download the current Malaysia/Singapore/Brunei OSM PBF extract from https://download.geofabrik.de/asia/malaysia-singapore-brunei/ . Keep the date of that source snapshot. Retain OpenStreetMap attribution and comply with ODbL redistribution terms. The extract is not bundled in this release.
2. Install `osmium-tool` (e.g. `brew install osmium-tool` on macOS with Homebrew), Python 3 and Node.js. The external osmium command was not run in this development environment; the local XML conversion and build logic were tested using synthetic fixtures.
3. Choose a bounding box and detail. These are rectangular coverage areas, not official region boundaries. Example pilot rectangle only (not the whole of Klang Valley):

```sh
python3 scripts/extract-region.py ~/Downloads/malaysia-singapore-brunei-latest.osm.pbf \
  --bbox 101.60 3.00 101.80 3.20 --id kl-pilot --name 'KL pilot area' \
  --source-date YYYY-MM-DD --detail streets --size 4000 --output /tmp/kl-pilot
node scripts/build-region-pack.js /tmp/kl-pilot/plan.json
node scripts/stage-public.js
node scripts/verify-public.js
```

Replace the date with the actual dataset date. Large PBF extractions can be slow and memory/disk intensive; the current generator runs per section. If a dense section exceeds normalization or byte limits, rerun with smaller section size. It omits sections with no mapped roads. It does not guarantee coverage of all streets or all areas inside a bounding box. The publisher validates the complete supplied plan before replacing the catalog; previous immutable chunks are retained for existing downloads. Keep regional datasets out of GitHub if they exceed repository limits; large-scale hosting may need dedicated static/object storage and budget review. Current browser manager expects same-origin resources. No hosting change is made by these commands.

## MacBook local preview

Stop existing server (Ctrl+C), extract RC10, then:

```sh
cd ~/Downloads/marauders_map_1.0_RC10_netlify
node scripts/stage-public.js
python3 -m http.server 8001 --bind 127.0.0.1 --directory dist
```

Open http://127.0.0.1:8001/index.html online first. Keep the same port to retain prior browser storage. Open Regional map packages; the empty-catalog message is expected until real data is generated. For current live downloads use Download offline map and choose RC9's detail profile.

## Verification

102/102 Node tests, including four regional core tests and one direct entry test; existing V69 offline-area browser simulation and new regional browser simulation passed (mock storage/provider; SHA-256 checked separately in Node); local OSM XML converter fixture passed. Public preflight: 11 entries, 47 offline resources, 141 references. Cache v98. Earlier version/cache-specific test fixtures updated to current metadata and resource count; no tests removed. No live OSM package generation, actual browser offline reload, production CDN speed, nationwide routing, Android/iOS compilation or hosted validation. No GitHub or Netlify changes.
