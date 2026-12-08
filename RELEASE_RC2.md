# Marauder’s Map Malaysia — 1.0 RC2
Release candidate 1.0.0-rc.2, internal cache generation 93. Web source only; Android and CarPlay unchanged. Preserve RC1 as rollback/testing history but do not publish RC1 with its affected MapLibre dependency.

## Changes
- MapLibre GL JS pinned to 6.4.1 (first patched release for CVE-2026-85061 / GHSA-jrc7-96c5-q579), with ESM import rather than obsolete UMD bundle. Both online homepage and offline area selection preview use the same loader. No v5 fallback. Import deduplication, bounded timeout, validation of module exports, retry support and graceful unavailable state. Existing map APIs are retained but the real CDN engine has not been exercised in this environment.
- Offline cache generation 93; loader included, previous cache upgrade simulation retained. Historical regression expectations updated for the added resource and generation. No user storage format changes.
- Advisory: https://github.com/advisories/GHSA-jrc7-96c5-q579
- Migration guidance: https://maplibre.org/maplibre-gl-js/docs/guides/v5-to-v6-migration-guide/

## Testing (separate Linux development environment, not the user's MacBook)
- RC1 baseline 80/80; RC2 regression 84/84 including four new module-loader tests. JavaScript syntax 169/169 (162 JS files + seven inline scripts); Python syntax 64/64.
- Eight Chromium scripts passed (six homepage viewport cases, three transit layouts, two landscape layouts, offline-area picker, GPS recovery, 30 transit navigation cycles, driving and saved-route replacement). Actual HTML/CSS, mocked map/GPS/provider data, not live map rendering. No page errors in the tested simulations.
- Full configured build command completed on a disposable copy. Upstream GTFS, OSM rail geometry and toll snapshot downloads failed; fallbacks executed. Staging and preflight: 11 entry pages, 45 cached resources, 136 references. Netlify cloud bundling/runtime not verified.
- Public text scan: 149 files, no matches to common secret-token/private-key signatures. Backend, scripts, CI and tests excluded from staged site. Heuristic scan is not a full penetration test or assurance of no secrets.
- Full homepage shell profiling (mock map, blocked network): initial JS heap 2,372,476 bytes, 30 tab cycles 2,745,692 bytes after GC; 2,012 DOM nodes after warm-up, 203 event listeners unchanged. No page errors. Real GPU/CPU/battery/network performance unverified.
- Actual localhost service-worker test blocked by browser policy; no real offline reload, Safari or Firefox test. No actual MapLibre CDN/worker/rendering test. No APK/Xcode build or physical navigation test.
- The source has no npm package manifest; npm audit was not applicable. Advisory check targeted MapLibre; transitive dependency inventory and comprehensive security review remain open.

## Before publishing
1. On MacBook, run `node --test tests/*.test.js`, then `node scripts/stage-public.js && node scripts/verify-public.js`; serve locally, e.g. `python3 -m http.server 8000 --bind 127.0.0.1` from project root. With internet, verify the pinned module and CSS, map tiles, map style, zoom, markers, 3D, route line drawing, area picker and real offline service worker. Verify Safari and Firefox. Existing RELEASE_RC1.md has setup steps for Playwright, which still apply.
2. Do not enable paid routing keys until provider-side quotas and Netlify abuse protections are configured. Existing `ROUTING_INSTANCE_DAILY_LIMIT` is optional and per warm instance. `ROUTING_SHARED_BUDGET_ENABLED=true` plus `ROUTING_SHARED_DAILY_LIMIT`, `ROUTING_REDIS_REST_URL`, `ROUTING_REDIS_REST_TOKEN` enable the shared attempt limit (not guaranteed billing quota). Choose limits appropriate to actual provider contracts. Keep credentials in environment variables; verify rate limiting and costs on staging. CSP/SRI or self-hosted verified CDN assets, complete privacy review and full security testing remain recommended.
3. Test actual Netlify build and functions, live GTFS/toll/route accuracy, provider failures, GPS/train guidance and offline reload on real devices. Retain candidate status until these checks pass.

Nothing uploaded to GitHub or Netlify. Original RC1 source archive unchanged.
