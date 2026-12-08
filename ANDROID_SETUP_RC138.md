# RC138 — unified offline map hub (Android source trial)

## What changed
The Android launcher now has **Offline maps & downloads**. This is a common entry point, not one combined file format or a single download operation. It provides:
- Download / manage local maps: opens the existing browser regional map manager.
- Plan offline route: opens that manager in selection mode. Select a saved routable area and set start/destination using its existing route tools. When offline, a new native driving request opens the hub rather than requesting an Amap route. If a destination was provided, the coordinates are shown for manual selection; they are not sent to Amap or automatically routed.
- Open saved routes & GPS guidance: opens the existing saved-route screen, where GPS must be started explicitly.
- Amap download / city coverage: invokes the official SDK offline map activity, after a fresh online check, configured SDK key and explicit privacy/usage confirmation. Its own catalogue controls city selection, downloads, pause, updates and removal. Only use authorised Malaysian packages; no city or coverage is assumed.
- Check native 3D map: a separate non-exported MapView screen with a public KLCC sample camera and 2D/3D pitch toggle. It does not start GPS or route calculation. The SDK may make network requests when connected; disconnect Wi-Fi and mobile data before checking actual saved coverage. Buildings depend on the provider package; camera tilt alone does not prove extrusion.

Network status updates while the launcher/hub is in the foreground. A change of connectivity cannot silently replace an active SDK navigation session. Stop safely before switching guidance engines. Amap and OpenStreetMap/DEM files remain isolated and are never copied, combined or deleted by the hub. Local offline maps work only if prepared in the same browser profile and origin (`https://jalantuju.netlify.app/`), with offline shell installed. The native SDK catalogue does not provide proof of Malaysia entitlements or usable offline route geometry. Combined native rendering, a common native offline routing engine, GPS/voice parity and seamless route migration are **not** implemented.

## Build later
Use the original signing keystore and package identity described in ANDROID_SETUP_RC136.md and ANDROID_SETUP_RC137.md. JDK 17, Gradle 8.9 and Android SDK platform 35/build tools 35.0.0 are needed. Rotate the exposed trial Android key first. From the extracted package:

```bash
cd android
python3 build-release.py
```

Keep the keystore and passwords private. The pinned SDK remains a candidate; if its global MapsInitializer country API or offline activity is unavailable, obtain the correct version from Amap rather than falling back to China-region defaults. No signed APK or SDK compilation has been verified in this environment. Do not distribute trial APKs. Web version remains RC135 (with RC137 handoff); deployment unchanged.

## Android acceptance checklist — after building
1. Verify APK signing, merged manifest, Amap MY country setup, consent and key authorization. Check no new permissions or exported offline activity beyond expected merged SDK permissions.
2. Open Offline maps & downloads. Refuse consent and verify no Amap component opens. With no configured key, verify local browser maps still accessible.
3. While online, open the Amap city catalogue after consent. Check if Kuala Lumpur or other Malaysian cities are supported and confirm cost/size. Download only if authorised. Test pause, resume, deletion only on test packages.
4. Download a local map with buildings and elevation through the usual browser. Confirm saved maps and saved routes remain accessible. Do not clear browser data.
5. Turn off Wi-Fi and mobile data. Check hub status, local route planner, saved route GPS, actual offline terrain and buildings. Amap download button should be disabled; native coverage check remains available. Verify Amap preview in airplane mode at a downloaded location and compare with online appearance. A blank preview is not evidence of routing support or failure.
6. Test new driving request offline (with and without destination) and disconnect while granting precise location: hub opens without an online route request. Reconnect and verify status and explicit online planning. Never operate while driving.
7. Test Android background/foreground, back navigation and renderer failure. Validate actual visual extrusion separately from tilt, coverage, battery and storage behavior. No automatic active-journey provider switching.

## Official references
- https://mapsplatform.opnavi.com/api/maps-sdk-for-android/guide/create-map/offline-map
- https://mapsplatform.opnavi.com/api/maps-sdk-for-android/guide/create-project/dev-attention
- https://mapsplatform.opnavi.com/api/maps-sdk-for-android/guide/interaction-with-map/method-interaction

No API calls were made during development. No keys are included. Native and browser data remain independent; no live Malaysian coverage is confirmed.
