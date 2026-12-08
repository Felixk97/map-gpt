# RC127 — automatic AMap driving display (private preview)

## Install and start
1. Rotate previously exposed credentials. Confirm overseas Malaysia permissions, allowed use and charges with AMap. Allow the loopback test origin in the JavaScript key's domain whitelist if supported. Use private test credentials only.
2. Stop the previous preview using Control+C. Extract RC127 and run from the extracted folder:

    bash Install-RC127.command --no-source-setup --no-vector

3. Start one private preview session:

    cd ~/MaraudersMap-RC18
    python3 scripts/preview-grid.py --amap-test --amap-3d

   Approve both usage questions and enter the Web Service key, JavaScript API key and JavaScript security code at the hidden Terminal prompts. The local server retains them in memory only; the routing key is never returned to the browser. The display credentials are delivered only to a same-origin loopback POST and are visible to the private browser and SDK. There is no production security proxy yet. The routing bridge allows at most ten attempts per server run, separate from JavaScript SDK usage and provider billing limits.
4. Open http://127.0.0.1:8001/index.html in the same browser profile. No separate Settings activation is required for this session. Reloads and new tabs on the same origin retrieve the private session configuration. No paid SDK requests are initiated by the configuration lookup alone.
5. Calculate a supported AMap driving route and start guidance while safely stationary. After an accepted fresh GPS fix, the 3D display automatically replaces the MapLibre view inside the navigation screen. It does not replace the Explore, transit, or ordinary route-preview basemap. Use More → Standard view if desired. The default resumes on a fresh page load in the approved server session.
6. Disconnect and reconnect the network while stationary. Standard navigation takes over when the renderer is unavailable; a supported route and fresh accepted online GPS fix can restore the display. Renderer errors disable AMap until manual retry; GPS guidance remains authoritative and may pause when route or position data is insufficient. Stop the server with Control+C to clear its credential configuration.

## Verification
The actual loopback browser connection, real provider route response, Malaysian building coverage and WebGL appearance require MacBook testing. Automatic UI workflow was tested with mocked location, configuration endpoint and SDK. Real endpoint policy was tested independently. No real provider calls were performed. The default unconfigured preview and Netlify deployment do not expose or request credentials. Existing MapLibre maps, offline navigation and data are retained.

A public deployment requires a provider-approved secure JavaScript proxy, authorised Malaysian service usage and routing budgets. No keys are included in this package; GitHub and Netlify have not been changed.
