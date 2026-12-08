# 1.0 RC40 — Integrated offline vector browsing

Cumulative development checkpoint; no Amap integration or immediate installation.

- Open the local MapLibre vector preview within the existing regional map shell, from either the homepage's downloaded map view or map management. Select Map settings & information → Open vector map here. This no longer requires navigating to another page.
- Keep the Canvas map visible during initialisation, and switch only after saved sections or a coverage overview are loaded and the vector engine signals idle. If initialisation times out or the vector engine reports an error, return to Canvas. Real rendered pixels have not been verified for this new viewer.
- Use the selected area's saved data, current centre, approximate zoom and orientation. 3D starts off. The selected reference route is overlaid and can update or clear with the current-route selection.
- Native vector browsing has independent zoom/rotation and a 3D toggle. Return to Canvas to use search, GPS, route calculation and rehearsal; vector browsing cannot start while those GPS/route activities are running. Preserve the last vector centre on manual return. Disable underlying controls while the vector map is visible.
- The existing separate vector viewer remains available to prepare/cache the installed local engine. The in-shell viewer loads only local MapLibre assets and saved map sections; it does not request online tiles. Canvas remains the default until actual vector rendering is validated.
- Offline cache generation v129; cumulative installer supports RC18–RC40 and retains existing source map data, configured map host and installed local vendor files.

Validation: 208 existing Node regression cases pass; simulated in-shell vector lifecycle and existing saved-map fallback browser fixtures pass; deployment preflight verifies 12 pages, 63 cache resources and 190 references. Actual MapLibre/WebGL, offline reload and field navigation remain to be verified on a physical device. Nationwide map hosting, verified toll data, complete station reference coverage, full live offline driving/rerouting and Amap remain outstanding. GitHub and Netlify unchanged.
