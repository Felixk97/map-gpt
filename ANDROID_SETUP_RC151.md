# RC151 — Integrated offline map guidance and recovery

Continues from RC150. The public web release remains RC135, and app-local routing remains the existing validated JavaScript engine.

- Saved driving previews now request the enhanced MapLibre renderer directly if the pinned local engine is available. The preview enables 3D building extrusion where eligible data exists. The standard Canvas viewer remains available on failure. True 3D terrain still depends on previously downloaded elevation data and separate terrain activation. No GPS starts automatically.
- Both downloaded-map views show an upcoming saved maneuver and remaining mapped distance after reliable route matching. Weak, stale, ambiguous, off-route or reverse-direction progress clears the maneuver banner. No verified lanes, realistic junction images, road signs or legal turn permissions are inferred by this display. It is a mapped reference, not validated native turn-by-turn guidance. The existing dedicated saved-route guidance and local voice controls are unchanged.
- Explicitly starting GPS from a saved driving preview enables vehicle following and heading updates; users can disable Follow GPS or stop tracking. Return to the saved route only when safely stopped. The enhanced renderer remains a WebView renderer, not a merged Amap renderer.
- On returning from an interrupted SDK driving session, when the network is unavailable or a route failure was observed and arrival was not reported, the launcher offers saved maps for a known destination. It does not transfer live SDK coordinates or start navigation; if no destination is known, the local map opens for manual selection. No automatic active journey switching or process-death recovery is claimed.
- After a local package completes, a supported custom map can expose the existing local terrain-detail upgrade alongside the optional Amap city package step. DEM elevation tiles and Amap city data are separate downloads; each still requires user selection. The original provider storage remains isolated.
- `NativeRouteSearch.java` is an experimental bounded, cancellable native shortest-distance search kernel for independently validated directed graphs. It handles explicit forbidden edge-to-edge turns and highway/toll policy. It is deliberately not connected to production routing: a verified map-data adapter, snapping, access/conditional restrictions, via-way restrictions, geometry and parity with the existing routing engine remain required. Do not use synthetic graph tests as proof of actual native road-routing coverage.

## Build preparation

See RC139 for environment setup and RC142–150 for existing features. From the extracted project root:

```bash
python3 android/build-release.py --check-only
```

This checks prerequisite presence only, without credentials or API requests. JDK 17, Gradle 8.9, Android SDK platform 35 and build-tools 35.0.0 are required. When ready, install the pinned local renderer and build with the original registered signing key:

```bash
python3 scripts/install-offline-maplibre.py
cd android
python3 build-release.py
```

No APK is included; the build environment here lacks Gradle, Android SDK platform/build tools, installed MapLibre assets, and the private signing key. Live Amap Malaysia permission, city coverage, SDK binary compatibility and actual rendering/storage/GPS remain unverified. No provider requests or deployments performed. Keep credentials private and rotate previously exposed keys before distribution.
