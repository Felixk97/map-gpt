# 1.0 RC54 — Railway platform evidence and offline endpoint speech

- TRX, Bukit Bintang and Merdeka static platform references now require exact normalized direction matches. Ambiguous and qualified terminal text does not create a static platform assignment. Existing published timetable platform labels remain unchanged.
- The live journey panel explicitly separates published platform and usual station reference when conflicting, with a distinct warning style. First-stop guidance uses selected service stops first, and only falls back to matching terminal direction in bundled station order. No newly verified platform data is introduced.
- Documented station-reference details open once per walking, transfer or boarding stage, while preserving the user's manual collapse during the current stage. Published indoor pathway behavior and passenger-confirmed progression are retained.
- On confirmation of the saved route endpoint, cancel previous speech and clear old maneuver history before the endpoint announcement. No building entrance or parking arrival is inferred. Moving automatic offline replacement remains disabled.
- All Node regression checks and public preflight passed. RC53 endpoint/GPS browser fixture passed again. Actual devices, operational train platforms, physical driving and complete offline recovery remain unverified. No GitHub or Netlify changes. Amap deferred.
- Cumulative installer accepts RC18–RC54, preserves local data and browser origin. Prepare cache v143 after eventual installation; no installation required for continued development.
