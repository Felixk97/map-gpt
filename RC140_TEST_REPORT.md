# RC140 self-test and development report

Input: marauders_map_1.0_RC139_development.zip, 1080 files. RC139 baseline was freshly extracted and tested before edits.

| Check | RC139 baseline | RC140 |
|---|---:|---:|
| Web and app workspace Node tests | 511/511 | 514/514 |
| Pure Java route, handoff and workspace policy checks | 94/94 | Logic unchanged; baseline compiled and passed |
| Python signing/configuration/staging tests | 12/12 | 13/13 |
| Staged JavaScript syntax checks | — | 6/6 |
| Staged workspace UI simulation | Passed | Passed, extended |
| Additional focused Chromium simulations | — | 4/4 |
| Deployment preflight | — | Passed (12 pages, 71 cache resources, 222 references) |
| Full-origin browser test | Previously blocked | Blocked by browser policy (ERR_BLOCKED_BY_ADMINISTRATOR) |

Three new Node tests verify one-shot GPS freshness/accuracy/speed checks, driving snapshot validation and compatibility with the saved-route library. The new staged UI simulation tests destination selection, cancellation, moving-fix rejection, stationary GPS start, local graph route calculation with actual route logic in a mock Worker, and saving/opening the driving route using mocked origin/storage/navigation. Additional browser simulations covered web-to-Android handoff, combined terrain and buildings, compact toolbar, Amap diagnostics. No actual provider network calls were made.

Changes are limited to eight existing Android source/build/test files, plus this report and the new setup guide. No web application or data files were altered. Stage tests used --allow-missing-vector, for test use only; a release needs the pinned MapLibre engine. No Android SDK/Gradle available here; no APK was compiled or signed. Real WebView storage/network behavior and device performance remain unverified. The source supports reference-route planning and tracking, not verified offline turn-by-turn instructions. No Amap key was embedded; GitHub and Netlify unchanged.
