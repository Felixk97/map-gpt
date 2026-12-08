# RC156 — Offline driving integration and build preparation

Based directly on RC155. Hosted web source, bundled map data and Netlify configuration remain unchanged.

## Changes
- The standard offline map and enhanced driving preview share an explicit voice on/off control. English saved-route bend/turn cues may be spoken once within 150 m using an installed English voice marked local by the browser. The saved English voice preference is reused. No voice is enabled automatically; no cloud speech fallback. Speech is cancelled on lost route evidence, hidden/paused workspace or close. The existing saved-route screen retains its language selector. This is mapped reference guidance, not verified lane-level navigation.
- Native route comparison now treats parallel directed edges as ambiguous even when node coordinates and route distance agree. The native engine remains a diagnostic, not a primary route source.
- On Android activity recreation, only a validated saved-route preview/reference URL can be restored in the offline workspace. GPS and route tracking must be explicitly started again. Existing online destination review remains separate. No automatic active-navigation handoff.
- Local map completion identifies the selected section count; optional terrain detail and Amap city downloads remain separate. Amap native preview labels whether Android has validated internet, so online rendering cannot be mistaken for proof of offline coverage. It cannot establish download entitlement, routing support or completeness.

## Build (when tools are installed)
Run from the extracted project root:

```
python3 android/build-release.py --check-only
python3 android/build-release.py --compile-only
```

The first checks JDK 17, Gradle 8.9, Android platform 35, Build-Tools 35.0.0, original external release keystore, and the bundled MapLibre manifest and required renderer/worker/styles. The second attempts a debug compilation with a dummy SDK key and no release signing credentials. It requires the trusted tools and pinned renderer; install that renderer with `python3 scripts/install-offline-maplibre.py` first. Dependency downloads need internet. Never use the debug build to verify real Amap navigation or distribute it. The normal `python3 android/build-release.py` command uses the original external keystore and prompts privately for the rotated Android key and signing passwords, then checks the APK signature. See RC136 for further prerequisite details. Do not overwrite an installed signed release with a differently signed debug APK.

The development container has JDK 21 but not JDK 17, Gradle, Android platform/build-tools, or bundled MapLibre files. Compile-only was attempted and stopped at the prerequisites check. Release signing and live SDK verification were not performed. Native Android API compatibility remains unverified.

## Device acceptance (pending)
- While safely stopped, open a saved offline driving route on the enhanced renderer. Verify voice off by default, opt-in with an installed local English voice, no repeated announcement per fix, and cancellation on weak/expired GPS or backgrounding. Check Canvas fallback and unchanged saved route. Verify the route review after activity recreation, with GPS off.
- Compare native and JavaScript routes on real downloaded sections, including parallel roads, one-way roads and turn restrictions. Keep JavaScript authoritative until real device parity and restrictions are established.
- Verify local section downloads and optional terrain/Amap steps. Use the authorised SDK city catalogue to check Malaysian availability. After a successful authorised download, disable Wi-Fi and mobile data, open native preview and inspect coverage; a visible map is not proof of offline route calculation. Test lane and junction callbacks separately with the SDK's simulation or a stationary setup. Do not interact with the device while driving.
- No API credits used in development. Existing browser storage is not transferred or deleted; APK-owned map data remains separate from Amap packages. No deployment performed.
