# RC139 self-test report
Baseline: Marauder's Map RC138 source archive. Android app-local offline workspace added. Original web sources and bundled datasets retained.

| Check | Result |
|---|---|
| Existing web Node regression tests | 504/504 passed |
| New APK workspace JavaScript tests | 7/7 passed |
| Independent Java route, handoff, offline policy, workspace URL/access logic | 94/94 passed (10 + 25 + 26 + 33) |
| Python signing/configuration and workspace staging/source checks | 12/12 passed (7 + 5) |
| Generated APK workspace JavaScript syntax | 6/6 passed |
| Chromium workspace UI simulation | Passed (mocked origin, storage and hash; no live provider) |
| Chromium synthetic HTTPS origin test | Blocked: ERR_BLOCKED_BY_ADMINISTRATOR before page loaded |
| Public deployment preflight | Passed (12 pages, 71 cache files, 222 references) |
| Android compilation, APK signing, physical rendering and persistent WebView storage | Not run: Android SDK/Gradle/device unavailable |

Staging tested with --allow-missing-vector, which is for local test use only; release staging requires a prepared pinned MapLibre bundle. No Android runtime/network-isolation, SDK rendering or live GPS claims are made. The app-local workspace uses existing JS route logic, not a new Java native routing engine. APK and Amap city packages are not combined. No Amap keys are embedded and no API credits were used.
