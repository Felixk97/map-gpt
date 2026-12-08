# RC123 — Indexed section lookup and terrain shading reuse

- Precomputes section bounds once per selected offline map, then limits exact overlap checks to a longitude window. Original section order, exact overlap semantics and the existing 16-section detail cap are preserved.
- Reuses terrain shading geometry while the loaded features and coverage remain compatible. Rebuilds when source data changes or the camera leaves a clipped terrain extent. Empty clipped terrain is reconsidered after movement. This optimises the saved surface-shading layer, not the separate raster DEM elevation mesh.
- Skips invalid saved section payloads without blocking other sections; retries on later movement. No automatic deletion or modification of saved data.
- Compact toolbar, building extrusion, true DEM terrain and explicit cleanup controls retained. Cache generation v212.
- 456/456 Node tests (four new), 298 JavaScript syntax checks, five focused Chromium simulations, fresh installation and RC122 upgrade (no optional vector or source setup), 66/66 bundled data files preserved. Synthetic 10,000-section test compares exact results against linear lookup; it does not establish actual download completion, FPS or memory consumption. Real WebGL, live provider and persistent browser storage, GPS and battery testing remain outstanding. No GitHub or Netlify changes.
