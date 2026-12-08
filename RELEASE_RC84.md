# RC84 — Compact driving guidance and station access

- Move the existing user-initiated 999 dialler link out of the maneuver panel into the ETA header. The other emergency entry points remain available. No automatic calls or location sharing.
- Prevent junction diagrams from shrinking inside the flexible navigation panel; show geometry before the second upcoming maneuver, suppress empty lane strips and hide unavailable diagrams. Route arrows are spaced along the mapped path, not at every geometry vertex. Lane diagrams are schematic, not actual road imagery.
- Present recognized OSRM/Mapbox end-of-road turns and U-turns in natural language. Keep other provider text unchanged. Add Malay and Mandarin end-of-road U-turn translations.
- Add a Stations / Rail planner switch to the shared in-map drawer and open same-origin station directory links within the drawer. Existing static reference data is unchanged; direct station-pin interaction and automatic integrated fare calculation are not part of this release.
- Bump offline cache generation and preserve all previous archive files and local map data.

Validation: 330 Node regression tests, selected browser simulations (including desktop, narrow and mobile navigation layout, station drawer switching, stationary route recovery and offline map UI), public preflight and installer checks. No actual emergency call, field driving, live WebGL, real terrain download or real offline reload was tested.
