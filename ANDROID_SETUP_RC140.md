# RC140 — Offline driving route workflow

RC140 is an Android source update on top of RC139. All web sources remain unchanged (web version RC135, with the existing handoff additions). Amap packages and MapLibre downloads remain separate. Refer to ANDROID_SETUP_RC139.md for complete build prerequisites, signing procedure, download instructions, and general device checks.

## New offline controls
1. Open the app-local offline map. When a destination is received and covered by a saved road section, select **Open downloaded map** (or the available open-map button). The destination is restored and **Plan route** opens automatically.
2. When safely parked, use **Use GPS start**. Approve the explicit confirmation and location permission. The app requests one fresh, high-accuracy position, not a continuous GPS watch. A fix must have accuracy of 15 m or better, age at most 10 seconds, speed between 0 and 1 m/s and coordinates in the supported area. If speed is unavailable, choose the start manually or retry. Bounds are checked against the selected saved sections; this does not prove a routable connection.
3. Choose road/toll preference and press **Find route**. The existing local road graph computes a reference route. It does not claim complete road restriction data. Review the result and any gaps before using it.
4. Press **Save & open driving route** to save the geometry and driving restrictions and open it in the app-local saved-route viewer. This avoids opening the parking planner. GPS remains off until explicitly started. No synthetic turn-by-turn instructions are added; the existing saved-route viewer provides reference-route tracking. The parking option remains available separately.
5. To test cancellation, start the one-shot GPS request and clear the preview or select another endpoint before the callback arrives. The old fix must not replace the manual start. Test missing speed, weak GPS, denied permissions, outside-coverage fixes, full saved-route library, and an unreachable destination.

## Build (when ready)
From the extracted package root, after installing the prerequisites in ANDROID_SETUP_RC139.md:

```bash
python3 scripts/install-offline-maplibre.py
cd android
python3 build-release.py
```

The release uses the existing package name and registered release certificate; enter private credentials locally. The staged workspace modifications are applied at build time, and the original web sources are not modified. Gradle, Android SDK, Amap binaries and the prepared MapLibre vendor files are not bundled. The Android SDK integration has not been compiled or signed here.

## Limits
Amap's live Malaysian coverage, Amap offline city packages, true merged native renderer, native Java routing, single provider-spanning download and seamless active journey transfer are not implemented/verified by this update. Existing browser downloads remain separate from APK-local storage. No automatic GPS start or active journey transfer occurs. Persistent WebView storage, real GPS, worker execution, local request interception and physical 3D performance must be tested on Android. No live API requests, credential changes or GitHub/Netlify deployments were made.
