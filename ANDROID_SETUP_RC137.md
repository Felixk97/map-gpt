# Marauder’s Map RC137 — Android integration trial

## Scope
This is a combined source distribution, not an APK. The web UI retains RC135 and the existing offline cache version. The only web functional change is an optional Android handoff button on supported online single-destination driving previews. No web deployment or live provider calls were made.

The native launcher provides route planning, voice/traffic/junction toggles, automatic connection status while foregrounded, and links to the existing browser map and downloaded map manager. The SDK route component remains authoritative for actual road instructions, recommended lanes, junction imagery, camera alerts and voice. A separate foreground-only sample simulation uses the documented SDK route calculation and simulated navigation mode (2); it must not be used as real driving guidance. It uses public KL Sentral and KLCC sample coordinates and requests a real provider route, so it may consume credits. It requires consent, a valid configured Android key and precise location permission; SDK initialization may use location services even for simulation. A separate synthetic diagnostic rehearsal uses no GPS or provider calls. SDK event counts are in memory and contain no coordinates, voice text, keys, images or persistent route history. Zero callback events means not observed, not evidence of missing coverage. The navigation component listener is attached at navigation start and may miss early events; it is removed on return to the launcher. SDK compatibility and lifecycle behavior require device testing.

## Build later on your MacBook
See `ANDROID_SETUP_RC136.md` for JDK 17, Gradle 8.9 and Android SDK platform 35/build tools 35.0.0 prerequisites. The original registered release keystore must stay at `~/MaraudersMap-Signing/marauders-release.jks` (or use `--keystore` with its actual location). Preserve the registered SHA1 and alias `maraudersmap`; do not generate a replacement. The package is `com.maraudersmap.navigation`. Rotate the exposed Android trial key before building. Do not share the key or passwords or put the keystore in the project.

From the extracted distribution:

```bash
cd android
python3 build-release.py
```

The script privately prompts for the SDK key and signing passwords, verifies the registered SHA1 before building, and verifies the resulting APK signature. Expected output: `android/app/build/outputs/apk/release/app-release.apk`. No Gradle or Android SDK is included. The RC136 pinned Maven dependency remains a candidate, not a verified global SDK; use an Amap-approved compatible version with `--sdk-version` if required. Verify with a non-secret debug build first if needed (`gradle --no-daemon :app:assembleDebug`). Actual APK assembly and SDK compatibility have not been tested in this environment. The APK necessarily includes the Android key; do not distribute trial APKs. See previous guide for build logs and SDK permission cautions.

## Web-to-native handoff
On Android Chrome, after a supported online single-destination driving preview, tap **Open Android navigation**. Confirm the prompt; the installed package receives only the destination coordinates using a package-targeted Android intent. The native launcher pre-fills the fields but never starts routing on receipt. Check the coordinates, tap Use destination coordinates, approve the SDK consent and location permission, recalculate from your actual position, and verify toll preferences before starting. Origin, route geometry, route preferences and waypoints are deliberately not transferred; multi-stop, offline and active-navigation handoff is blocked. If the APK is absent or the browser does not support this intent, continue with the existing web navigation button. Test coordinate alignment before real driving. Browser handoff is optional and explicit, not an automatic replacement of an active route.

## Offline and connection handling
Native route planning needs internet. Foreground network status updates automatically; the launcher offers **Open downloaded browser maps** using the production origin `https://jalantuju.netlify.app/offline-area.html`. Existing browser downloads must have been prepared using that exact origin and same browser profile. Localhost downloads and other browser profiles do not transfer. The APK does not import browser IndexedDB/CacheStorage, does not implement native offline routing, and does not silently switch ongoing SDK navigation to another engine. Stop safely before changing provider. No online or offline map data removed.

## Device acceptance checklist (not yet run)
1. Build and verify release APK signature; check SDK key/country authorization. Audit merged manifest and SDK privacy/network behavior.
2. Test permission refusal, approximate-only GPS, consent cancellation and invalid/malicious intent payloads. A destination link must never start guidance or bypass permission checks.
3. Use the web preview on Android Chrome; cancel handoff, then accept and verify destination alignment. Check manual route and toll confirmation. Test absent APK and multi-stop/offline exclusions.
4. Open native planner while stationary. Check 3D view, alternative routes, voice, traffic and provider-supplied lane/junction/camera displays. Compare observed callback counts with actual SDK visuals; no events is inconclusive.
5. Run the online sample simulation while stationary. Confirm virtual vehicle only, stop/exit, background exit and cleanup. Test graphics and SDK failures. The synthetic rehearsal is not equivalent to live SDK simulation.
6. Disable Wi-Fi and mobile data: native launcher should show offline state; open existing downloaded maps in the same browser/origin. Reconnect and confirm status. Test Android permissions, battery, orientation, and GPS release on exit.
7. Confirm Malaysian data and SDK licensing/quota support before enabling any public use. Do not operate phone while driving; use a simulator or passenger observer.

## References
- https://mapsplatform.opnavi.com/api/navigation-sdk-for-android/guide/navi-component/basic-functions
- https://mapsplatform.opnavi.com/api/navigation-sdk-for-android/guide/navi-component/advanced-functions
- https://mapsplatform.opnavi.com/api/navigation-sdk-for-android/guide/navigation-map/gps-navi
- https://a.amap.com/lbs/static/unzip/Android_Navi_Doc/com/amap/api/navi/AMapNaviListener.html
- https://a.amap.com/lbs/static/unzip/Android_Navi_Doc/com/amap/api/navi/AMapNaviView.html

Do not run a legacy web installer from a combined source directory after building APKs. The existing web installation remains separate. Netlify staging excludes the Android directory. GitHub/Netlify unchanged.
