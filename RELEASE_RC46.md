# 1.0 RC46 — Longer scoped offline route previews

- Prefer the existing rectangular search scope. If it exceeds 64 sections, try a padded straight-line corridor using segment/expanded-section intersection. Include all intersecting sections for the chosen padding (5, 3, 2, 1 or 0.5 km); never truncate to the first 64. Both endpoints must be covered. The user sees whether the preview used a diagonal or local corridor and that wider detours were not evaluated. The 64-section, 1.2-million-point and 30,000-rule caps are unchanged. This is not global route optimisation and cannot guarantee a connected route.
- Sample nearby geometry by route distance when immediate vertices are less than three metres apart. This can recover mapped bends in densely digitised roads. Still a schematic rehearsal, not verified maneuvers, lane guidance or legal movement instructions.
- Show the next rehearsal marker, its approximate mapped distance and localised cue during simulation. Clear it when rehearsal stops or the route changes. No live driving speech or moving reroutes added.
- Preserve existing maps, combined view, shared GPS/vector controls and stationary rerouting safeguards. Amap, GitHub and Netlify unchanged.

Validation: 221 Node tests passed; browser checks for rehearsal and next-marker updates (stub speech) and combined-map actual route worker (simulated vector renderer); public deployment preflight. Synthetic corridor fixture, not a measured real-road route. No actual device, voice, GPS, WebGL or road validation.

Cumulative installer test: RC45-marked test directory updated to RC46; local map-data and source sentinels preserved, staged preflight passed. Actual user's device was not modified.
