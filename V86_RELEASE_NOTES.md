# Marauder's Map V86 — interface repair

Base: exact V85 web, Android and CarPlay archives. No external deployment or repository write.

## Changes
- Route actions are moved above optional tools, laid out in a two-row responsive grid with 44 px minimum touch targets; all seven buttons fit on 360×640, 390×844 and 1440×900 initial viewports. Smaller map share on phones makes the search controls visible. The map expand and sheet controls remain; parchment replay moved to Explore, and the original opener remains.
- Missing MapLibre or WebGL initialization failure no longer rethrows and aborts the main script. Map-dependent sidebar and controls are blocked until map readiness. Explicit map-loading and unavailable screens provide links to six saved/downloaded reference pages, a retry button, and emergency dialler link. Initial map loading errors/timeouts reveal the fallback; late map load can restore the ordinary interface. No fake map or location. Existing active guidance is not automatically torn down on later tile errors.
- Offline page styling, driving action wrapping, maneuver/ETA typography, platform and walking instruction readability are improved. No new surveyed lane or live data features.
- Android MainActivity and TransitActivity source: density-aware spacing, minimum 48 dp button heights, mixed-case buttons, scroll fill viewport and stronger guidance/title hierarchy. Existing MainActivity already had a scroll container; retained it. Android versionCode 86. No changes to CarPlay logic (V85 preview carried forward).
- Offline worker/cache version 86 so revised offline CSS is fetched. Updated old cache-version assertions without removing behavioral assertions.

## Actual validation
- Node: 69/69 test files pass.
- Six full-page Chromium layout checks (three simulated map-ready sizes, three missing MapLibre sizes), no uncaught page errors. All seven action buttons within sidebar and viewport. Transit tab opens in simulated map-ready mode. All six reference URLs correspond to packaged pages; actual offline reload not verified.
- Six existing browser navigation regression scripts (V80, V81, V83, V84, V85 and V85 saved viewer) pass, plus two V86 style-integrated driving and boarding/transfer simulations. Scripts use controlled GPS/data fixtures, not live navigation.
- Seven pure Java logic test classes pass. 24 Java sources syntax parsed, not Android framework compiled. Swift syntax parsing only. Static deployment staging passed; dist includes new CSS, excludes tests and backend source.
- Screenshots are actual HTML/CSS in Chromium with simulated map readiness or missing engine; no real map imagery or GPS. Driving screen is a simulated paused/off-route state. Platform image is a fixture; not proof of a live platform.

## Limitations
Live tiles, delayed/failed network recovery on a real device, actual offline reload, Android framework compilation/appearance, iOS build, CarPlay/Android Auto, physical navigation, live APIs and Netlify production remain unverified. The map-unavailable screen is deliberately a separate degraded mode; online route search is unavailable until the map initializes. Offline resources must already be prepared for use without internet. No SDK/Gradle available for APK; no Xcode SDK for IPA. Not a comprehensive security or performance audit. No new mandatory API subscription.
