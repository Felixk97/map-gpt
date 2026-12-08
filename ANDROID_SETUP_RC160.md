# RC160 — Offline integration and lifecycle reliability

Continues RC159. Hosted web files, data and deployment configuration are unchanged.

- Both optional download paths verify the selected saved package's metadata and all listed sections before proceeding. Verification has a ten-second deadline; a selection, connection or foreground-context change invalidates the pending action. The check establishes presence, not full content integrity or route coverage. Terrain detail, DEM tiles and Amap city downloads remain distinct operations with separate confirmation.
- Starting GPS on a selected driving route activates the heading-follow camera, including routes selected after the map was opened. Actual 3D rendering still requires the bundled renderer and device checks.
- Backgrounding cancels optional Java route comparisons on both sides of the local bridge. The existing JavaScript router remains authoritative.
- Android launcher recreation can restore a short-lived generic offline review if the last SDK destination is unknown. It does not guess coordinates, store location history or automatically resume GPS or navigation. Known destinations remain subject to the existing review expiry.
- Build scripts check JDK 17 and Gradle 8.9 before prompting for any credentials. Follow ANDROID_SETUP_RC156.md for installation and signing. `python3 android/build-release.py --check-only` reports missing prerequisites without building or requesting credentials. The development environment has JDK 21 (pure Java checks compiled with `--release 17`), not the required JDK 17, Gradle, Android SDK or installed MapLibre bundle.

Remaining: real Android compilation and signed APK; persistent WebView storage and WebGL rendering; live Malaysian Amap SDK availability; verified native primary routing; active journey transfer; actual single combined download (provider files and licences remain separate). No live provider requests or deployments were made.
