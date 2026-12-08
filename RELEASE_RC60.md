# Marauder’s Map 1.0 RC60 — Unified offline verification

## Fixed
- Standalone vector viewer now invokes the same controlling-worker, version-specific offline-shell verification and repair routine as the standard offline map. It no longer treats `serviceWorker.ready` alone as sufficient. Shared preparation is usable without the standard page’s button/status DOM nodes. Offline cache generation v149, preserving the existing vector cache and all IndexedDB/localStorage data.
- The real-browser test verifies the actual saved-route fallback DOM rather than accepting generic navigation state. Standard reload and strict MapLibre acceptance can now run separately.
- New `scripts/test-full-acceptance.py`: runs public staging, clean pilot extraction and SHA/content checks, real-origin offline reload, strict real MapLibre rendering, and reports pass/fail/blocked separately. Uses a temporary working tree and fresh browser context; generated pilot data are removed with that tree. `--setup` optionally bootstraps verified external dependencies in the application folder before the isolated tests. No user map data are deleted. Existing manual GitHub workflow runs the same runner and uploads its report; not pushed or triggered here.

## Run
In an extracted RC60 folder (no installation over an existing app required), with Node, Python and Playwright available:

```
python3 scripts/test-full-acceptance.py --setup
```

The setup requires a working internet connection, npm, Osmium (Homebrew can install it on Mac) and disk space for the official Malaysian PBF. Playwright requires its own browser install or `TEST_BROWSER_PATH` pointing to a compatible Chromium executable. `--source /path/to/source.osm.pbf` and `--vector-archive /path/to/maplibre-gl-6.4.1.tgz` with `--setup` reuse supplied official archives. Without `--setup`, the runner checks existing dependencies without fetching them. An `acceptance-report.json` report is written even if checks are blocked. The map test is one small pilot cell, not nationwide publication.

## Verified in development
266/266 Node tests, Python fixture checks, public build (12 entries, 64 cached files, 195 references), fresh RC60 installation, RC58 paired-leg browser simulation passed. Real-origin Chromium policy still blocks localhost before app load, and external archive retrieval is unavailable. PBF and Osmium absent, MapLibre runtime absent. No actual source extraction or real vector rendering has been verified; no synthetic data presented as real. Physical navigation, mobile GPS, voice audio, actual platforms and nationwide hosting remain separate. GitHub and Netlify unchanged.
