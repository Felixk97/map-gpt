# 1.0 RC41 — Shared offline map controls

Cumulative development checkpoint, no Amap integration or immediate installation.

- Keep the existing regional sidebar active when the in-shell MapLibre renderer is displayed. Local search results recenter the vector map; the route planner uses the actual vector camera centre when selecting endpoints. Outside-coverage endpoints are rejected.
- Use a single existing GPS tracking session across Canvas and vector modes. The vector overlay displays the accepted GPS fix or rehearsal point and removes it when the shared state is cleared. The vector toolbar toggles the same GPS session and reports its status. No second GPS watch is created.
- Share route previews and selected saved-route overlays, including clearing them, without changing the underlying route worker or its conservative constraints. Rehearsal remains a stationary reference; no new live driving instructions are authorised.
- Synchronise camera centre, approximate scale and bearing when browsing, choosing search results or returning manually to Canvas. The native vector renderer retains its own optional 3D toggle; both modes start with 3D off. Canvas fallback retains the current shared GPS and route state.
- Preserve local downloads, existing vendor files and hosting configuration. Cache generation v130. Cumulative installer supports RC18–RC41.

Validation: existing 208 Node regression cases passed; new shared-sidebar browser fixture passed using a simulated MapLibre engine, synthetic road data and actual local route worker; existing inline vector lifecycle and automatic offline fallback fixtures passed. Physical WebGL rendering, real GPS/voice, offline reload, road restrictions and live rerouting require device validation. Nationwide hosting, verified toll data, complete station information and Amap remain outstanding.
