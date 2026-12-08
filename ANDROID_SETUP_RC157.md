# RC157 — Safe foreground guidance and saved-route review

Based on RC156. The hosted web build and bundled map data are unchanged.

- Both APK offline guidance screens now stop GPS tracking and speech when backgrounded, including when the native activity pauses or the document becomes hidden. The selected route stays available for review. Restart GPS explicitly when safely stopped; no active guidance or location state is automatically restored. Pending one-shot GPS start and regional route planning are invalidated when the map is paused.
- The saved-route library retains a validated opaque route ID in the current URL while a route is open. Android may restore this reference on activity recreation (including parking review). Closing a route clears the reference. An invalid/missing explicitly requested route cannot silently fall back to another recent route. No new coordinate history is stored.
- The experimental native router remains comparison-only. Amap city and local terrain/map downloads remain separate.

## Build and device checks

Follow the prerequisites and signing guidance in ANDROID_SETUP_RC156.md. The Android version is RC157. Run `python3 android/build-release.py --check-only` and then `python3 android/build-release.py --compile-only` when the required JDK, Gradle, Android SDK and bundled MapLibre engine are installed. Use the normal release build script with the original external keystore and a rotated, authorised key to sign. Never publish signing secrets.

While stationary, verify opening a saved driving route, starting GPS, leaving the foreground, then returning. Both offline screens should retain the review, stop tracking, ignore late callbacks and require an explicit GPS restart. Repeat while a one-shot start is pending. Test activity recreation, closing a saved route, and requesting a deleted route; it must not select a different recent journey. Native SDK compilation, persistent WebView storage, actual foreground lifecycle behaviour, real rendering and Malaysian Amap coverage require device verification. The local full-origin Chromium check was blocked by browser policy; mock storage/GPS simulations and available regression checks passed. No live API calls or deployments were made.
