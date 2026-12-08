# 1.0 RC34 — Guidance reliability and station access search

Development checkpoint; no immediate installation required. Amap remains deferred; no API credits used. Builds cumulatively on RC33, retains the native-map repair, existing offline format and all existing data.

- Lane guidance now rejects incomplete, unknown or contradictory lane records as a whole, instead of deleting individual records and shifting lane numbering. Complete provider lane sets preserve their original left-to-right order. Ordinary provider maneuvers remain available when a lane diagram cannot be safely shown. No lanes or junction imagery are invented.
- The station directory searches existing documented exit landmarks, station names and service names, with line filtering and direct station matches ranked first. Landmark matches open the station card and identify the documented exit. Examples from existing bundled references: Pavilion (Bukit Bintang Exit D), Jalan Alor (Exit A) and The Exchange TRX (B2 mall link). These are static references, not a live indoor routing feed or newly verified platform data. Ambiguous landmark references are not promoted to a single recommendation.
- Walking GPS fixes reject out-of-range coordinates; repeated/out-of-order deviation fixes cannot issue a fresh warning, and warning evidence advances to the latest timestamp.
- Cache version v123; cumulative installer supports RC18–RC34 and preserves existing local map source, map data and provider settings.

Validation: 188 Node tests pass (five new cases), station directory browser fixture passes, 30 transit start/stop cycles pass, existing driving browser simulation passes. Public preflight passes (12 pages, 62 cache files, 186 references). Actual live road guidance, newly sourced station platform coverage, native MapLibre offline performance, physical GPS/voice, nationwide hosting and deployment remain unverified or pending. No external API calls or deployment changes.
