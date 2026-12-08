# 1.0 RC42 — Stationary reroute safeguards and mapped-bend previews

Cumulative development checkpoint. Amap remains deferred. No change to hosting or the app's existing data formats.

- A GPS-based replacement preview retains the old route until a new result is accepted. Require fresh, accurate, stopped GPS readings near the original request position both before the worker starts and when its result returns. Cancel on motion, stale or invalid fixes, GPS stop, or lost coverage. Ignore late worker results. Changing route selection cancels a pending calculation instead of letting it override the user's choice.
- Show a schematic mapped-bend diagram in stationary rehearsal for mapped turns and road-name changes. Hide it at start/end and after stop/clear. It is a geometry illustration, not an actual junction image or lane recommendation.
- Keep the unified Canvas/vector map controls, road-data restrictions, existing offline route preview semantics, previous station features, and installed MapLibre vendor files. Cache generation v131. Installer supports RC18–RC42.

Validation: 210 Node regression cases passed; public staging and preflight passed; synthetic GPS delayed-worker cancellation, previous GPS lifecycle, shared vector (simulated engine), and rehearsal browser fixtures passed. An RC41-to-RC42 installer test retained synthetic existing data, source and vendor files. Actual live offline driving, road legality, complete lane and station data, WebGL and local speech on the user's device remain unverified. Automatic replacement is stationary-only and must not be represented as live turn-by-turn navigation. Nationwide map hosting and Amap remain outstanding.
