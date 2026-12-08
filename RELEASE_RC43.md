# 1.0 RC43 — Atomic route replacement and shared GPS follow

Cumulative development checkpoint, without Amap or hosting changes.

- GPS replacement calculation keeps the previous route AND its displayed endpoints until the worker result is accepted. Failures, cancellation, invalid stopped GPS, and changed selections cannot commit the replacement start.
- Opt-in GPS following is shared by the standard and local vector renderer. It recentres using reliable GPS (25 m or better), pauses on manual map browsing (pan, search result, overview, vector camera change), and turns off on GPS stop or rehearsal. The initial GPS centre behaviour is retained. No extra GPS session or provider call.
- Route comparison shows approximate mapped-distance percentage and progress. Direction relative to mapped start/end is reported only after displacement exceeding uncertainty; unreliable or ambiguous samples clear the progress display. Two accurate matched samples close to the mapped endpoint yield an explicit reference-only endpoint notice, not actual arrival confirmation.
- Existing offline data, renderer fallback, route rehearsals and public transport features remain. Cache generation v132; cumulative installer supports RC18–RC43.

Validation: 212 Node tests passed. Public staging and preflight passed (190 references, 63 cached resources). Browser tests with synthetic GPS and real offline routing worker passed for cancellation/endpoints, follow, progress, shared vector camera (simulated engine) and renderer fallback. Actual live driving, WebGL, voice and device GPS remain unverified. Stationary-only route replacement remains; no live turn-by-turn certification, nationwide hosting, or new station/toll data.
