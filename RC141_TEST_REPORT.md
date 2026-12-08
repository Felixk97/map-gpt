# RC141 development and self-test report

Baseline input: marauders_map_1.0_RC140_development.zip. All source changes are confined to Android build, activity, policy, workspace and test files. Original web and data content retained.

| Check | Result |
|---|---:|
| Node web and Android workspace regression | 516/516 passed |
| Pure Java logic (route input, handoff, evidence, offline and workspace policy) | 108/108 passed |
| Python signing/staging/configuration | 14/14 passed |
| Staged JavaScript syntax | 6/6 passed |
| Chromium focused simulations | 3/3 passed |
| Public deployment staging and preflight | Passed: 12 pages, 71 cache resources, 222 references |
| Bundled data preservation | 66/66 files unchanged |
| ZIP integrity | Passed |

The workspace simulation exercises a completed saved package, offline-disabled Amap step, reconnect enablement, optional Amap link, local destination coverage, GPS cancellation, moving-fix rejection, stationary GPS, actual local route logic in a mock Worker and save/open reference route. Additional browser simulations cover the web-to-Android handoff and Amap diagnostics. They use mocked storage/origin/network/navigation and do not launch the actual Android SDK. Pure Java tests cover exact-origin download link validation, precision-compatible destination links, road preference review, malformed/duplicate/extra parameters and unsupported coordinates. The new Android activities and their UI integration have not been compiled. Stage tests allow missing MapLibre for simulation only; a real build requires the pinned engine.

The original public web version is unchanged. No API credits consumed, no credential changes, no GitHub or Netlify deployment. Real WebView storage, SDK city downloads, native renderer, APK signing, live GPS and active engine transfer are not verified.
