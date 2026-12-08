# RC132 — AMap passenger lines and active ride map

RC132 preserves the full MapLibre infrastructure display and introduces an optional passenger-only overlay on AMap. Existing routing, timetable, GPS validation, offline maps and compact controls are unchanged. No live AMap requests were made during development.

## Install and start

Stop the earlier server (Control+C). From the extracted RC132 directory:

```bash
bash Install-RC132.command --no-source-setup --no-vector
cd ~/MaraudersMap-RC18
python3 scripts/preview-grid.py --amap-test --amap-3d
```

If you have not installed the local vector engine, omit `--no-vector`. Enter rotated keys privately when prompted, confirm the usage terms, and use http://127.0.0.1:8001/index.html. For search, see AMAP_SETUP_RC131.md for optional area-code discovery and `--amap-search-city`. The ten routing / twenty search attempt limits are local test limits; map SDK usage is separate.

## Manual acceptance

1. Select public transport. With the network visible and **AMap passenger lines only** unchecked, the standard map retains its mapped infrastructure layers.
2. Check **AMap passenger lines only**. If mapped passenger shapes and station data are available and AMap is configured, the map should switch automatically to AMap. Station sequences alone never create invented tracks. Missing or invalid shapes, unsupported graphics, or an unavailable SDK must leave the standard map available. The local package does not include a prepared passenger-shape snapshot; network data needs to load from the existing prepared-data/GTFS/OSM pipeline.
3. Click a station and select **Station details**. Compare station name and coordinate against the standard view. Passenger-only view intentionally omits infrastructure tracks; it does not guarantee complete national rail coverage.
4. Plan a scheduled rail or bus journey, then start journey guidance while safely stationary. When the guide is in its ride phase and a valid preview is available, the AMap view is eligible. Walking, transfer and other phases use the standard map. Timetable, GPS reminders, arrival confirmation and station-access guidance retain their existing logic. No live vehicle tracking is introduced.
5. Turn off the passenger checkbox, disconnect Wi-Fi, or choose the standard provider. Confirm the fallback retains route details. Reconnect and confirm provider recovery as applicable. Test actual Malaysian coordinate alignment and route display before relying on it.

## Production configuration (not enabled by this release)

Netlify is unchanged. The existing server-side routing adapter uses `AMAP_API_KEY` and `AMAP_ROUTING_ENABLED=true`; hosted routing also requires its existing shared budget protection or an operator-confirmed hard provider quota. See RC125 and the deployment protection code in `netlify/lib/request-budget.js`. Do not expose the Web Service key in client-side JS or store it in public files. Production JS SDK security proxy and centralised search endpoints still require implementation/verification. The current local display setup intentionally uses private-session credentials. Do not deploy that credential mechanism publicly.

## Development validation

487 Node tests, 329 JavaScript syntax checks (including inline scripts), four focused Chromium simulations with mock SDK / providers. These are not live coverage or WebGL tests. Fresh install and upgrade are tested separately; no optional source or vector package downloads.
