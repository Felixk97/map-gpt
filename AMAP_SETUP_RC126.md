# Marauder’s Map RC126 — optional AMap 3D driving test

## Before testing
- Rotate the previously exposed Web Service key and JavaScript security code. Do not paste keys into chat, GitHub or source files.
- Confirm overseas Malaysian coverage, permitted route/display usage and trial quota with AMap. Active keys do not establish service authorisation.
- Your JavaScript whitelist currently contains `jalantuju.netlify.app`. Add the actual loopback test origin `127.0.0.1` (and port 8001 if the console requires it), only if supported by AMap. Keep the production domain restricted. If local access cannot be authorised, stop and verify with AMap before a protected hosted test.

## MacBook: verify routing, then integrated navigation
1. Extract RC126 and stop the old preview with Control+C. In the extracted folder run:

    bash Install-RC126.command --no-source-setup --no-vector

2. In Terminal:

    cd ~/MaraudersMap-RC18
    python3 scripts/check-amap.py

   The diagnostic makes one explicit public Kuala Lumpur sample request and prints only a summary. Enter the rotated Web Service key at the hidden prompt. If the test fails, resolve provider permission or quota before continuing.
3. Start the optional local routing bridge:

    python3 scripts/preview-grid.py --amap-test

   Confirm the permission/charges question, then enter the rotated Web Service key privately. This starts a loopback-only server at http://127.0.0.1:8001/index.html, with ten AMap routing attempts maximum per server run. Restarting resets the local counter; this is not a provider billing limit. The key stays in process memory and child process environment, never in files or browser responses. Ordinary preview (without `--amap-test`) makes no AMap routing calls through this bridge. The JS SDK requests are separate and not included in the ten-request cap.
4. In the map, open Settings → Map display → AMap 3D driving (test). Enter the rotated JavaScript API key and its separate security code, confirm usage permission, and enable AMap 3D. Values are not written to browser storage, but the test SDK necessarily sees them in browser memory and requests. Only use test credentials; do not use this browser setup as a production security proxy.
5. Calculate a driving route (e.g., KLCC to KL Sentral). Verify the route provider actually says AMap. If OSRM or another provider appears, the standard renderer remains in use. Start GPS guidance while stationary in a safe location. The new view is activated only after fresh, accepted on-route GPS data. A desktop simulated location can exercise the UI but does not verify field positioning. The app retains the existing ETA, turn guidance, voice, rerouting and safety checks. AMap route geometry and provider-reported traffic segments are drawn; no simulated traffic is labelled live.
6. Open More → Standard view to return to MapLibre. Overview also returns to MapLibre; Follow can resume the AMap view when enabled and a fresh fix exists. Test network loss or stale GPS: the AMap display must disappear, leaving the existing navigation system, which may pause guidance if GPS/route information is insufficient. Re-enable after a connection loss only while safely stopped. Stop the server with Control+C when finished.

## Production deployment (not done)
- Keep `AMAP_API_KEY` and `AMAP_ROUTING_ENABLED=true` in Netlify Functions environment variables only. Preserve the existing shared routing budget or confirmed provider hard quota; see `netlify/lib/request-budget.js` and RC125 guide.
- Public AMap JavaScript display still requires a domain-restricted key, documented overseas SDK configuration and a security-proxy setup approved by AMap. RC126 only provides an explicit test-only credential form; no production JS security proxy has been added. Do not publish the security code.
- Official references: https://mapsplatform.opnavi.com/api/maps-javascript-api/add-a-map ; https://mapsplatform.opnavi.com/api/web-service/guide/routes ; https://lbs.amap.com/api/maps-javascript-api/guide/abc/jscode

## Acceptance gaps
Live Malaysian route/traffic/3D building coverage, actual WebGL and camera alignment, GPU load, licence/terms and quota are unverified. No native Navigation SDK, lane-level positioning, actual lane diagrams, realistic junction imagery, signal countdowns or AMap offline maps are added. Existing offline MapLibre and public transport paths remain unchanged.
