# RC128 — integrated online AMap Explore and driving (private preview)

## Start on your MacBook
Rotate exposed test credentials and confirm Malaysian overseas authorisation, permitted combination of data/providers, and applicable charges. Add the allowed local test domain to the JavaScript key whitelist if the provider supports it. Stop the old server using Control+C. Extract this ZIP and run from the extracted directory:

    bash Install-RC128.command --no-source-setup --no-vector

    cd ~/MaraudersMap-RC18
    python3 scripts/preview-grid.py --amap-test --amap-3d

Approve both prompts and enter the Web Service key, JavaScript key and JavaScript security code privately at the hidden Terminal prompts. Open http://127.0.0.1:8001/index.html. Keys are held in server memory, not included in source files; display credentials are visible to the private browser and SDK. Stop the server to clear the session. Do not publish this private configuration. A provider-approved production proxy and routing budgets remain pending. The ten-request cap applies only to routing, not map SDK use. Opening Explore now initiates map requests and shares the view coordinates with AMap after consent, even before a driving route is requested. No live provider calls were made in development.

## MacBook checks (stationary)
1. Confirm RC128 and that the initial MapLibre map becomes ready; the integrated AMap surface should then appear automatically in Explore (blue AMap provider badge). No separate Settings activation is required. The MapLibre map remains running underneath as a fallback.
2. Search KLCC; confirm the map centres correctly, search marker is visible and the tooltip opens. Pan, zoom, and use Search this map area to verify the nearby centre is updated. Check selecting and clearing nearby categories removes corresponding markers.
3. Tap the existing compact building icon: pitch changes to 3D and mapped buildings should be displayed where provider data supports them. Verify actual geometry, not simply tilting. Tap again for 2D. The native AMap map is 2D by default in Explore; the driving camera is 3D automatically when eligible. The terrain control switches to standard MapLibre, because AMap terrain integration is not implemented.
4. Switch to Drive or Public transport: existing MapLibre route previews and rail overlays remain in use. Calculate a supported AMap driving route and begin guidance only when safely stationary with a fresh GPS fix; it should automatically switch to the AMap navigation display. Return to Explore and check the main map resumes. Tap the AMap/Standard provider badge to use the standard map manually. Using rail lines, terrain or the independent rescue map may require the standard map. 
5. Disconnect/reconnect Wi-Fi while stationary: AMap must hide when offline, with the existing downloaded-map recovery retained. Check previously saved maps. Provider errors retain the standard renderer; reload the page or use the provider badge to retry. An SDK loading failure may require a reload.
6. Test unconfigured default by starting preview-grid.py without the AMap flags. There must be no AMap credentials or SDK requests. 

## Verified locally
472 Node tests passed; browser simulations covered Explore plus automatic driving and compact toolbar with mocked SDK/renderer. Real loopback endpoint policy and capped local routing bridge tests passed. Fresh installation and RC127 upgrade passed (optional map-source and vector installation skipped); all 66 bundled data files preserved. Deployment preflight passed. Live maps, Malaysia building data, actual WebGL, GPS and network behaviour are not yet verified. GitHub and Netlify unchanged.
