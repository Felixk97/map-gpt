# 1.0 RC35 — Offline map recovery and lifecycle reliability

Cumulative development checkpoint; no immediate installation needed. No Amap integration or API credit usage.

- Map verification and repair now accept cancellation throughout the section-by-section audit, including verification of updated packages. Existing records remain when paused.
- Repair checks the shared content-addressed map store and the existing package reuse index first. All candidate data must match its expected size, hash and map schema. Valid local copies can repair missing or damaged sections without downloading them again. If no verified local replacement exists, online access is required. A failed repair never deletes the existing record.
- Opening a damaged individual section no longer automatically deletes its bytes; the user is directed to the repair action instead. Repair progress distinguishes local reuse from network transfers.
- Closing the optional offline vector viewer detaches controls and clears pending references, preventing late reads from updating the removed map.
- Cache generation v124; the cumulative installer supports RC18–RC35 and preserves local data and vendor assets.

Validation in the development environment: 193 Node tests passed, including five new cases; public preflight passed (12 entries, 62 cache resources, 186 references). Native-map readiness, automatic offline fallback and station-directory browser fixtures passed. Real offline WebGL, physical GPS/voice, field navigation, toll coverage and nationwide hosted map data remain unverified or pending. No GitHub or Netlify changes.
