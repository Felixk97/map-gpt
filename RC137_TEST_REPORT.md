# RC137 self-test report

Baseline: actual RC136 ZIP. All 1,053 prior files retained; five prior files changed (index.html, Android manifest, Android app Gradle configuration, MainActivity.java and build-release.py). Web release metadata and bundled map data unchanged.

| Check | Result |
|---|---|
| Node regression suite `node --test tests/*.test.js` | 504/504 passed (500 existing + 4 new handoff tests) |
| JDK-only RouteInputTest | 10/10 passed |
| JDK-only HandoffEvidenceTest | 25/25 passed |
| Python signing/config checks | 5/5 passed |
| RC135 browser API diagnostics simulation | Passed |
| RC137 browser handoff simulation | Passed (consent, stale route, offline guard; native app launch mocked) |
| New web helper syntax | Passed |
| Public deployment staging and preflight | Passed (12 pages, 71 cache files, 222 references) |
| Actual Android/Amap SDK compilation | Not run: Gradle and Android SDK unavailable |
| Signed APK / installation | Not produced/tested |
| Real native lane/junction/camera events, route simulation, device network status | Unverified |
| Native offline data integration | Not implemented: browser fallback only |
| Live API requests | None |

The Java checks cover platform-independent logic, not Android framework or Amap SDK API compatibility. The SDK source is a development trial. The RC135 broad browser fixture issues were not repaired in this release. No GitHub/Netlify changes.
