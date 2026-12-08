# RC130 — AMap search, private MacBook test

RC130 retains RC129's Explore, 3D driving and eligible route previews. AMap search is explicitly opt-in on the private loopback server only. Netlify search deployment is not configured in this release.

## Before testing
1. Rotate any previously exposed credentials. Confirm overseas authorisation for keyword search, autocomplete and geocoding, as well as driving and map display. Check quotas/charges.
2. Obtain the **verified nine-digit Malaysian country or relevant area adcode** from AMap's official overseas administrative code list or support. Do not infer it from the ISO country number. See the code-list links in the official [autocomplete guide](https://mapsplatform.opnavi.com/api/web-service/guide/autocomplete) and [geocoding guide](https://mapsplatform.opnavi.com/api/web-service/guide/georegeo). The code determines search scope; use a verified country-level code for nationwide searches if offered.
3. Extract the package; stop the prior server safely using Control+C. From the extracted directory run:

```bash
bash Install-RC130.command --no-source-setup --no-vector
cd ~/MaraudersMap-RC18
```

If the local MapLibre engine is not already installed, omit `--no-vector` during installation.

## Start private server

```bash
printf 'Enter verified nine-digit AMap area code: '
read -r AMAP_CITY
python3 scripts/preview-grid.py --amap-test --amap-3d --amap-search-city "$AMAP_CITY"
```

Alternatively replace `YOUR_VERIFIED_ADCODE` with the actual nine digits in `python3 scripts/preview-grid.py --amap-test --amap-3d --amap-search-city YOUR_VERIFIED_ADCODE`.

Confirm the prompts and enter the Web Service key, JS key and JS security code privately as requested. They are not included in the source or stored in files. The local routing/search keys stay on the server; the JS display uses the existing private browser-memory test arrangement. Production security proxy remains pending. Keep the preview loopback-only. JS whitelist must permit the test origin. Open http://127.0.0.1:8001/index.html.

## Test cases
- Search KLCC, Jalan Ampang and a station. Check the provider label on AMap results, compare coordinates and select the correct result.
- Type a query, allow suggestions to appear; Enter with no visible suggestions requests keyword search. Route calculation for unselected text uses keyword search; if no other match is available, it tries street-address geocoding. Geocodes without street/number are rejected. Confirm any address result on the map before navigating.
- Dismiss a pending search; late results must not reopen suggestions.
- Test local/offline matches with internet disconnected; AMap is not called offline.
- Start without `--amap-search-city` to disable AMap search and use the original search services.
- Test with a key without search permissions: Photon/local search should remain available. Search exhaustion also falls back. Cancelled browser searches may still count if the server has already dispatched a request.

Caps: 20 search attempts and 10 routing attempts per local server run, separately. SDK usage has its own provider quota. These are attempt limits, not a guarantee against charges. Search text and map-center coordinates may be sent to AMap; the existing fallback can send search text and coordinates to Photon. No live AMap calls were performed during development. Provider data coverage, exact area code, coordinate alignment and live behaviour remain unverified. The coordinate filter uses the app's existing regional bounding envelope, not a precise national border. Check provider terms before production storage or deployment.
