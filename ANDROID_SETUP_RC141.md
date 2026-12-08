# RC141 — Sequential offline downloads and safer journey handoff

Android source update from RC140. Web application remains RC135 with previous Android handoff additions. See ANDROID_SETUP_RC139.md for build prerequisites and ANDROID_SETUP_RC140.md for local GPS route planning.

## Download workflow
1. In Android, open Offline maps & downloads → Download maps · local then optional Amap. Confirm download mode while connected.
2. Choose a regional package or custom area and download its listed sections. After all listed sections are present, the regional package panel offers **Next: optional Amap city package**. This is not a guarantee of full geographical coverage or verified integrity of previously saved sections. Use repair/audit controls if necessary.
3. Close the open map if necessary. Select Next while connected, confirm opening Amap options, then approve the SDK consent dialog. Choose a supported city manually in the Amap catalogue. The local package remains saved; Back returns through the hub to the local workspace if Android has retained it. No Amap download is started automatically.
4. Elevation downloads remain separate, using the existing local 3D map controls. City boundaries may differ from custom local areas. No provider data is copied or merged.
5. Test cancelling each dialog, disconnecting before each launch, incomplete package selection, missing Amap credentials, unavailable Malaysian cities, and returning to the local map after the SDK closes.

## Journey handoff
- From a saved offline driving route, use the existing Return online option while stationary with a fresh reliable fix. The handoff rounds coordinates to eight decimal places and the Android review dialog displays the previous road preference (local roads, avoid mapped tolls, tolls allowed, or review manually). The SDK does not automatically apply that preference: verify it and recalculate in the online planner. A saved offline route remains available.
- From the Android launcher, enter or verify the destination coordinates and select **Plan offline with entered destination**. Stop safely and end any active SDK navigation first. The app opens its own local coverage check, even when connected. This is not the last destination inferred from the SDK, and it does not transfer an active route or automatically start GPS.
- Test cancelled handoffs, invalid coordinates, high precision coordinates, connection loss, and all road preference choices. Do not rely on unverified offline navigation for actual driving.

## Build (when ready)
From the extracted root, after installing the prerequisites in ANDROID_SETUP_RC139.md:

```bash
python3 scripts/install-offline-maplibre.py
cd android
python3 build-release.py
```

Use the existing registered release signing certificate and private SDK key. No credentials are embedded. The build stages the pinned MapLibre vendor engine and Android-only workspace changes. Gradle, Android SDK and provider dependencies are not included.

## Limits
No APK compilation or signing was performed. Amap SDK compatibility and Malaysian offline availability remain unverified. The unified workflow still requires two separate provider downloads, with separate elevation management. Native Java routing, a merged renderer and seamless live journey transfer remain pending. Local routing and display are provided by the packaged WebView engine. Existing Chrome downloads are separate from APK-local storage. Persistent Android WebView storage, actual SDK navigation and GPS accuracy require physical testing. No live API calls or deployment changes were made.
