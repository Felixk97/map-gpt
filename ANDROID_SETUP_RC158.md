# RC158 — Direct online-planner review from offline driving maps

Based on RC157. The hosted web application, bundled map data and existing routing fallback are unchanged.

- The APK's standard and enhanced offline map views include an **Online planner** control for an explicitly selected saved single-destination driving route. The button is available only after native validated internet connectivity and while GPS, route calculation, rehearsal and rail preview are inactive.
- Before handing off, the workspace re-reads the saved route and checks its ID, explicit destination and road preference. Deleted/changed routes, missing destinations, multi-stop routes and recovery-blocked routes cannot be transferred. It does not use a snapped road endpoint as a substitute destination.
- The existing Android confirmation dialog reviews the road preference. The SDK must calculate a fresh route after explicit user approval; the preference is not automatically applied. No GPS, Amap route or automatic active-session transfer starts from this control.
- The stored route remains available. Android and browser map storage remain separate; the native router stays comparison-only.

## Build and device verification
Follow ANDROID_SETUP_RC156.md for build prerequisites and signing. Run `python3 android/build-release.py --check-only` then `python3 android/build-release.py --compile-only` when Gradle, Android SDK 35 and bundled MapLibre dependencies are installed. Verify the button in both map renderers with a saved driving route, validated network connection and stopped GPS. Check cancellation, a removed route and reconnection. Native confirmation, actual graphics and SDK compatibility still require Android verification. No live API calls or deployments were made.
