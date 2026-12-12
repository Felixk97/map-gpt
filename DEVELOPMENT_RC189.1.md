# RC189.1 — Minor development checkpoint

Complete source snapshot based on RC189. The decimal suffix identifies a local source checkpoint, not a separately numbered Android binary. Android versionCode and versionName are unchanged until the next whole-number consolidated build.

- GPS accuracy: geographic polygon calculated in metres, only for a fresh accepted fix. The old circle is cleared on stale fixes and marker removal; the latest owner is protected from obsolete cleanup. Recreates the layer after style reload while the fix remains valid.
- Route labels: screen-space overlap and clipping checks prioritise the selected route. Hidden labels remain selectable through the journey strip and route cards; the labels reappear when space allows. Map event listeners are removed on route reset.
- Attribution: compact standard MapLibre control, retaining accessible full provider attribution.

Verification: local Android self-test suite, public build integrity, focused Chromium checks against shared and staged Android code. The geographic geometry and collision tests use mocked renderer interfaces, not live MapLibre. Full renderer, compiled APK and physical device verification remain pending. No GitHub upload or production deployment.
