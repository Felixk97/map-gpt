# RC152 — Native graph adapter, recovery and driving controls

Based on RC151. Public web release remains RC135. All web and provider data files are unchanged.

- Enhanced saved driving map has direct GPS start/stop and Follow GPS controls even when its layer controls are collapsed. Manual map movement still disables following. No automatic GPS start. Real Android rendering is not yet verified.
- Download selection uses a generation token so delayed storage checks cannot repopulate the previous package's sections or enable its optional terrain/Amap next steps. Local map, elevation and authorised Amap city packages still have separate download operations.
- Android saved instance state can restore a known Malaysian-bounds destination for review after launcher recreation. The saved-state review expires after one hour, excludes simulations and observed arrivals, and does not restore GPS, route progress or native navigation. A fresh route and confirmation are required; process death recovery is not guaranteed by Android.
- Experimental desktop graph adapter (`android/workspace/native-graph-adapter.js`) converts the same normalized saved road sections into the existing Java search kernel's directed edges and explicit forbidden transitions. It reuses the existing JavaScript access/merge logic, snapping, and policy-specific graph; tests compare Java and JavaScript results using synthetic normalized road data. This is not a runtime Android bridge, native OSM parser, or replacement router. No actual Malaysian road data is included in the parity tests. The APK continues to use the existing local JavaScript routing engine.

Run the optional development parity check from the project root (JDK and Node required):

```bash
node --test android/tests/native-graph-parity.test.js
```

Build preparation is unchanged. `python3 android/build-release.py --check-only` checks local prerequisites without credentials or API usage. Actual compilation/signing needs Gradle 8.9, Android SDK 35 and build-tools 35.0.0, the pinned MapLibre assets and the original private signing certificate. See RC151 and RC139 guides. Live Malaysian Amap SDK and offline city coverage remain unverified. No deployment or live Amap calls made.
