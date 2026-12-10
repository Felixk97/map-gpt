# Marauder's Map RC176 — mobile route panel stability

Base: consolidated RC175 source ZIP (including Dec 10 overnight RC174 improvements). Android version RC176; public web RC135 remains unchanged.

- New route requests automatically expand and scroll the route sheet. Subsequent results for the same request respect manual collapse, map expansion and resizing.
- Delayed updates no longer reset the user's route-list scroll position after a deliberate wheel/touch scroll. Queued layout callbacks are invalidated by manual gestures and a newer journey.
- A late result cannot dismiss a newly focused search field or keyboard. Explicit route-button activation can still close the keyboard and show results.
- A deferred map-ready GPS timeout checks whether the original journey is still current before showing its notice.
- Retain automatic GPS fallback, native permission flow, weather spacing, launcher icon, route continuity, public transport improvements and the suspension of manual offline downloads.

Verification: 583/583 Node regression checks and 17/17 local synthetic/native logic self-test stages passed; public deployment preflight passed. Dedicated Chromium route-panel geometry fixture passed (not a full map render). Added regression coverage to the existing full MapLibre browser suite and the standard Android CI. Full staged MapLibre browser tests and APK compilation are still pending because the pinned renderer and Android SDK are not locally available. Physical Android permission, keyboard, live navigation and real GPS remain pending.
