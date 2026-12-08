# Marauder’s Map 1.0 RC116

- Offline vector building activation now focuses at zoom 18 if no footprints are loaded at overview scale. It waits for saved sections and only activates the raised-building perspective when eligible geometry arrives. Cancelling 3D while loading remains effective.
- Offline terrain preserves the active building perspective when switched on or removed; without eligible building heights the terrain-off view returns to flat.
- Detailed direct downloads include closed building parts. Mapped minimum height is preferred; minimum floor count may supply an estimated base height (3 m per floor). Unknown building heights remain flat unless illustrative estimates are explicitly enabled. No photorealistic models are generated.
- Existing downloaded maps and elevation caches are retained. Maps lacking building geometry need a detailed-area download to acquire it.
- Regression tests: 439 passed. Node syntax checks and public preflight passed. Chromium DEM and building-pitch tests use simulated renderer/storage/provider, not actual WebGL.
- GitHub/Netlify not changed. Device verification required.
