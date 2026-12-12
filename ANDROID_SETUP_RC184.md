# RC184 — Android viewport isolation correction

Baseline: exact RC183 source (SHA256 db19c8524314ab5bbad9b10262a76355c4cdf0387a7e590ca7ef663704356206).
GitHub run 48973644032 failed before APK compilation: map-home-browser.py line 1077 recorded [428,591] and [428,651] during one viewport resize. The staged home inadvertently loaded the public viewport controller with ordinary browser user agents. Remove its HTML script and stylesheet references during Android staging, preserving the Android layout controller, existing resize observer and the public RC183 browser/PWA source unchanged. No production changes.

Added a staged HTML/CSS and real resize-scheduler Chromium geometry fixture (canvas recorder, not MapLibre), with ordinary and native user agents. Both observed only [428,651] on the failing viewport change and no redundant resize for unchanged geometry. All six public viewport simulations, 598 Node tests, 18 self-test stages, public preflight, route-sheet and locate-route geometry tests passed locally. Full MapLibre, APK compilation, Android emulators and physical device tests remain pending. Android version RC184; public source version remains RC183.
