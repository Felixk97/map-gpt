# RC180 — Local startup and GPS lifecycle hardening

Based on the complete RC179 source archive. No GitHub upload, workflow change, GitHub Actions run or deployment was made during this batch. Public RC135 release identity remains unchanged.

- Startup watchdog now budgets 45 seconds of foreground time, not time spent in the background. Initial WebView construction waits for the foreground; readiness checks are coalesced and timeouts are cancelled after readiness or renderer replacement.
- Discard navigation callbacks from replaced WebViews. Preserve outstanding Android permission-dialog state across renderer recovery; never grant WebView geolocation using approximate-only permission. Handle errors from the geolocation provider without unnecessarily crashing the activity.
- Scope deferred offline recentering to the requesting journey. Invalidate recentering on pause or watcher shutdown. Ignore callbacks from retired watches, including delayed timers. Recover when a device clock change makes the stored GPS timestamp invalid; duplicate fixes no longer demote valid GPS state.
- Added a pure Java foreground-budget regression and extended the actual Android controller Chromium fixture for delayed fixes, changed journeys and background/resume. Previous RC179 functions and browser regression fixtures retained.

Local validation: 590/590 Node tests, all 18 self-test stages, route-sheet and Locate Chromium fixtures, and public static preflight passed. Full MapLibre renderer, Android SDK compilation, installed APK emulator verification and physical Android navigation remain unverified in this batch. The original phone startup crash cause is not established. No measured performance or battery saving claim.
