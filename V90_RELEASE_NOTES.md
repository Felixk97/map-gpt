# V90 — Pre-deployment audit and reliability fixes

Base: exact V89 web source. Android source remains V89; CarPlay remains V86 preview. No repository change or deployment.

## Verified defects fixed
- Current-route offline handoff had a hard-coded V85 cache while worker and offline preparation used V89. All three now use V90; automated cache consistency regression added. Existing saved routes are not migrated or deleted by this change. Old service-worker caches are cleaned by the existing worker activation logic.
- Offline preparation could wait indefinitely on service-worker readiness or wait separately for each resource. It now shares concurrent calls, has a 20-second overall deadline, checks all 44 resources together, includes offline-init.js itself and reenables the preparation button on failure. A slow network may require a retry; no downloaded routes are removed.
- Web rail endpoint accepted empty coordinate components, alternate numeric formats, invalid calendar dates and malformed route exclusions (previously silently ignored). Web and native transit endpoints now share strict coordinate/date validation; the web endpoint rejects identical endpoints, non-GET requests and invalid exclusions before requesting feeds. Existing valid client request format is unchanged. Native adapter passes explicit GET.
- Landscape passenger boarding could put the platform below the initial scrolling viewport. Compact landscape layout keeps line/direction and platform side by side; large-text mode retains the scrollable layout. No mandatory platform confirmation was reintroduced.
- Public staging now rejects symbolic-link entry pages rather than copying their targets. New post-stage preflight validates local references, all offline resources, matching cache manifest/version and absence of private development folders; run by Netlify build and web CI.

## Validation performed
- Node test runner: 73/73 cases (69 existing files plus four new focused cases in v90-preflight.test.js; cache-version-only assertions in five historical files updated).
- Chromium isolated, mock-map full-page responsive checks: six homepage/fallback scenarios, three portrait/desktop passenger scenarios, two short landscape passenger scenarios. GPS auto-start, permission retry, poor-fix rejection, two-fix station progress, minimized approach-alert recovery and arrival confirmation passed in an additional targeted scenario. No actual map tiles loaded. Landscape screenshots are rendered from the real source with simulated journey data.
- JavaScript syntax: 157 external JS files under assets/netlify/scripts/tests before packaging; inline HTML scripts checked separately. Seven pure-Java Android test classes compiled and passed using JDK 17. Android SDK and Gradle absent; no APK built. No new Android changes.
- Local public staging/preflight: 11 public entry files, 44 offline cache resources, 134 local static resource references. The optional network-dependent snapshot download steps and actual Netlify build/serverless bundling were not executed. No security guarantee or exhaustive endpoint penetration test implied.

## Deployment gate
Use the V90 Netlify web ZIP. Repository root must contain netlify.toml; build command prepares optional data snapshots then stages and verifies dist. Publish directory dist; functions directory netlify/functions. Existing provider environment variables must be configured on Netlify, never committed to the source. Run `node --test tests/*.test.js` and `node scripts/stage-public.js && node scripts/verify-public.js` locally. Configure optional API budget only if required; check provider availability after deployment. After deploying, reconnect online and prepare the offline viewer again to install the new cache.

## Deferred until deployment / data access
Real map tiles, live routing/feed coverage, real service-worker installation/reload, physical GPS, background alerts, battery measurements and field navigation are intentionally deferred. Full native production vehicle navigation, nationwide offline routing, continuous tunnel positioning and operator-data-dependent functionality remain as previously documented; not claimed completed in V90. No full historical V1–V89 audit performed; this is a targeted audit of current source and regression suite.
