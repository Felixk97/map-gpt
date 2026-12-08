# Marauder’s Map Malaysia — 1.0 RC104

## Changes from RC103
- The visible offline regional-map badge now reports the number of sections displayed in the standard street view. Loading, missing/damaged coverage, overview, and existing 3D-specific messages remain distinct.
- The legacy regional browser regression now verifies the visible badge and opens Advanced > Map information before checking its detailed status. It still verifies partial download, resume without redundant requests, street search, opening a single section, and deletion. The original RC103 hidden-status timeout was reproduced before the fix.
- Release labels and offline shell cache updated to v193, with the existing installer’s local map data and optional vendor preservation behavior retained. The README now points to the current release.
- The legacy real-browser offline cache test now derives the expected cache contents from the current manifest and includes old-shell cleanup and browser storage preservation checks. Its actual execution is blocked by this environment's local HTTP browser policy; it is provided for local retesting.

## Verification in the development environment
- RC103 baseline: 394/394 Node regression tests passed; legacy regional browser timeout reproduced.
- RC104: 394/394 Node regression tests passed; 119/119 JavaScript source syntax checks passed.
- Seven focused Chromium browser simulations passed: regional package, connectivity/map return, map picker, vector highlighting and fallback (simulated vector engine), transit alternatives, walking arrival, parking and accessibility.
- Fresh install and RC103 upgrade with source/vector setup disabled both passed; a seeded local map-data file retained its SHA-256 hash. Public staging and verification passed (12 pages, 69 shell-cache files, 214 references).
- Real service-worker browser test blocked at localhost navigation (ERR_BLOCKED_BY_ADMINISTRATOR). Node cache regression tests passed; real browser storage migration and offline reload still require local testing.
- No real MapLibre engine rendering, 3D building/terrain improvements, live Malaysian station validation, physical GPS or Android testing. Amap integration remains deferred. No GitHub or Netlify changes.

## Local MacBook install
Extract the RC104 ZIP to a separate folder, open Terminal in that folder, and run:

```sh
bash Install-RC104.command --no-source-setup --no-vector --start
```

This uses the existing default installation folder `~/MaraudersMap-RC18`; if an earlier installation used a different folder, use `--target` with that exact existing folder. Keep the same preview origin/port to retain access to browser-stored downloads. Do not clear browser site data. Optional vector/source setup is skipped for this testing round.

Use the preview URL printed by the script and verify the page displays RC104. For a focused real cache browser test (requires Python Playwright and installed Chromium), run `python3 tests/v76-cache-browser.py` from the installed application folder.
