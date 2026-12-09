# Marauder’s Map RC171 — Android recovery
Private source build based on immutable RC170 GitHub head 06c6d3efa3e0ef416f954c808b07f22c94e19e5d.

- The Android home gives available cached map content a brief chance to render when starting without internet.
- If no usable map frame is available, GPS fallback remains available. A stopped location watcher cannot overwrite the current position with a late callback.
- Manual offline downloads remain hidden. The existing offline engine and map data are preserved.
- The source includes a staged Chromium test with simulated connectivity, map responses and GPS. It does not prove device caches or physical GPS. The verified placeholder-key debug APK from workflow 48081279418 is RC170, not RC171.

## Verify the staged Android web entry

1. Run `python3 scripts/install-offline-maplibre.py` to install the pinned renderer.
2. Run `python3 android/stage-offline.py` to stage the Android assets.
3. With Playwright for Python and Chromium available, run `TEST_BROWSER_PATH=/path/to/chromium python3 android/tests/map-home-browser.py`.

## Import verification correction
The standalone startup-probe fixture now supplies mock pixel-ratio and resize helpers from the surrounding Android entry, as well as the map-error state. The standard self-test includes `.test.cjs` fixtures. This corrects the test harness, not the production map logic. GitHub Android compilation and staged Chromium tests remain required.
