# RC131 — nearby search and reverse geocoding

## First-time area code discovery (optional)

Rotate previously exposed credentials and confirm overseas access for reverse geocoding and nearby Places search. Use the developer console to check quotas. No credentials should be pasted into chat or source code.

Extract RC131, stop the old server with Control+C, then run in the extracted folder:

```bash
bash Install-RC131.command --no-source-setup --no-vector
cd ~/MaraudersMap-RC18
python3 scripts/check-amap-area.py
```

Omit `--no-vector` if the local MapLibre engine has not yet been installed. The diagnostic requests consent and a hidden Web Service key, sends one public KLCC-area sample coordinate, and reports the address and returned nine-digit area code if the country is verified as Malaysia. It consumes one API attempt outside the local server quota. The code may be district-specific; confirm nationwide scope with Amap before using it as a national code. No personal GPS coordinates are used in this diagnostic.

## Start the private local test

```bash
printf 'Enter verified nine-digit AMap area code: '
read -r AMAP_CITY
python3 scripts/preview-grid.py --amap-test --amap-3d --amap-search-city "$AMAP_CITY"
```

Approve usage and enter credentials privately. Open http://127.0.0.1:8001/index.html. The map SDK usage is separate from search and routing allowances. See AMAP_SETUP_RC130.md for prior setup details.

## Test
- In Explore, select restaurants, fuel, parking, pharmacy or hospital. Bundled/cached results take priority; otherwise the AMap nearby adapter tries a provider category, within 2 km. Missing/failed categories use the existing OpenStreetMap fallback. Results are provider-classified, not verified open, accessible or suitable for navigation. The restaurant code includes other dining establishments; hospital code covers general hospitals. Other categories continue to use existing sources.
- Pan to an area and press **Look up map address**. Confirm the approximate returned address and optional area code. Move the map during a delayed lookup; the response should be discarded. The feature never automatically changes the destination or sends GPS readings continuously.
- Disconnect Wi-Fi; no new AMap nearby/address lookups should be dispatched. Coordinates remain visible in lieu of an address.
- Shared search limit: 20 attempts per private server run across autocomplete, keyword search, forward/reverse geocoding and nearby categories. One nearby category consumes one request if dispatched. Routing remains 10 attempts. A cancelled request may still count. SDK quota is separate. These are local attempt limits, not a guarantee against charges.

No live AMap calls were made in development. Overseas permissions, provider category codes and actual Malaysian results must be checked on-device. Existing active public transport map and full rail network remain on MapLibre. Netlify production credentials/proxy and deployment remain unchanged.

Official API references:
- https://mapsplatform.opnavi.com/api/web-service/guide/searchs
- https://mapsplatform.opnavi.com/api/web-service/guide/georegeo
