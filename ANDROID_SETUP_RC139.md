# RC139 — app-local offline workspace (Android source trial)

## What is new
- **Offline maps & downloads** → **Download offline map data** opens the existing regional and neighbourhood download tools inside the Android application. This is a separate WebView origin and storage profile, not a Chrome tab. With consent, download mode permits the project's published public map files, OpenFreeMap map-picker assets, the existing Overpass neighbourhood download endpoint and AWS elevation tiles. It does not request Amap search or routing. Return to the hub for optional Amap city downloads, managed by Amap's own SDK.
- **Open app-local offline map** and **App-local saved routes** open APK-bundled pages without requiring the hosted website or a registered service worker. The ordinary workspace denies external network requests. The existing JavaScript routing engine runs in the application; regional routes remain bounded reference previews, not a new native turn-by-turn engine. Maps, saved routes and elevation are stored locally under the APK's own HTTPS origin. Existing browser downloads are not imported, deleted or modified.
- When a new driving request is made without validated internet, the Android launcher opens the app-local workspace directly. If there is a valid destination, the workspace checks a bounded set of saved map sections covering it, verifies the actual data using the existing checksum validation and confirms that a section has compatible mapped roads. It offers the matching map and preselects the destination when the map is opened. This does not prove that a complete route exists; a start point and a new local route calculation remain necessary. Missing, corrupt, incompatible or unavailable sections do not count as verified coverage.
- The regional viewer follows GPS as before. In the app-only copy, heading follows a fresh reliable moving GPS fix when 3D and Follow GPS are enabled. It leaves the previous bearing unchanged if heading is invalid, accuracy exceeds 25 m, speed is below 2 m/s or a fix is older than 10 s. Actual GPS, WebGL, 3D extrusion and terrain are device tests.
- An explicit return-to-online action from the saved driving route screen retains the existing stationary/fresh-GPS checks, then passes only the destination to the native launcher. It requires a separate confirmation, a validated connection and a new route review, including toll preference. No GPS watch, old route geometry or active navigation is silently migrated. Other journey types remain manual.
- Amap's proprietary city packages remain isolated. The Amap offline manager and native preview remain available after consent (RC138 functionality). No Amap package is claimed to contain a routable or 3D Malaysian map. Native SDK/offline entitlements are unverified.

## Local build preparation (when ready)
The web files remain RC135, including RC137's handoff support. The Android package identity and registered release signing certificate are unchanged. No need to redeploy the web application for the bundled shell; large-area data downloads still depend on your published map catalogue/grid or the existing neighbourhood provider. The current ZIP has an empty regional catalogue; it does not ship every Malaysian road or elevation tile.

Requirements: JDK 17, Python 3.9+, Node/npm (for MapLibre preparation), Gradle 8.9, Android SDK platform 35 and build-tools 35.0.0. Keep the original signing key and private passwords outside the project. Rotate the exposed Amap trial credential before use. From the extracted package root:

```bash
python3 scripts/install-offline-maplibre.py
cd android
python3 build-release.py
```

The existing installer prepares the pinned MapLibre distribution; the Gradle staging step verifies its file hashes and packages the offline pages, public assets and public data. The ZIP does not include the installed vendor engine, Gradle distribution, Android SDK or Amap binaries. An Amap-approved Maven version may be needed if the pinned SDK does not expose the global Malaysia APIs. The release build will verify the original certificate. Keep your API key, password and release keystore private. Do not distribute a trial APK.

## Acceptance tests after a successful build
1. Build and sign the release; inspect the merged manifest, activity exports, permissions and provider configuration. Confirm all required SDK methods compile.
2. Launch the app in airplane mode with no previous data: the offline shell should open, accurately report that no map is saved, and make no external map requests. Confirm a manual location/permission denial doesn't break it.
3. With internet, use **Download offline map data** to download a small local test area. Verify actual catalogue/Overpass availability, progress, pause/resume, disk usage and an elevation download. Confirm app-local and Chrome storage are independent. No Amap API request is necessary for this step.
4. Turn off Wi-Fi and mobile data and reopen the app. Confirm roads, 3D buildings and terrain when the required data are downloaded and the vector engine is available. Confirm navigation previews, saved routes and app restart persistence. Voice availability depends on Android WebView/device speech support.
5. Pass a known destination into the launcher. With no internet, check the matching saved section selection, endpoint restoration and missing-coverage warning. Test that GPS and route calculation do not start automatically. Choose the start and calculate only while safely stopped.
6. With 3D enabled and Follow GPS enabled, test heading changes with good GPS, then weak/stale readings. Check camera behaviour and actual battery/frame rate. Use a safe field test, not a driver's interaction while moving.
7. From a saved driving route, reconnect and choose Return online while safely stopped. Check the confirmation, destination transfer, review of toll preference, cancellation and connection-loss handling. Confirm no automatic active-journey switching.
8. Separately, after confirming Amap permissions and credits, open its city catalogue. Verify Malaysian availability and actual offline rendering after disconnection. Do not infer offline route calculation or lane guidance from a downloaded city package alone.

## Known limitations
The Android WebView/SDK activities have not been compiled or run on Android here. The test environment blocks navigation to the synthetic HTTPS origin; one mocked UI test passed but persistent IndexedDB/CacheStorage, local request interception, CSP compatibility and runtime rendering remain unverified. Automatic combined provider downloads, a merged renderer, native offline routing, full interface parity, active journey migration, Amap offline routing and Malaysian SDK data remain pending. The APK is source-only; no signed build is supplied. GitHub and Netlify were not changed. No live API request was made during development.
