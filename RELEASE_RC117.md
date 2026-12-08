# Marauder’s Map 1.0 RC117

- Offline elevation PNG validation checks chunk boundaries, checksums, dimensions and required image data. Corrupt tiles are excluded from saved counts; a resume downloads only missing or invalid tiles. Renderer failure triggers a browser-decode verification of cached tiles (where supported). Existing valid tiles remain intact.
- Offline 3D building mode responds to changes in saved building coverage. It activates the perspective when eligible building geometry becomes available and returns to the appropriate flat/terrain perspective when coverage disappears. Ordinary map movements with unchanged coverage do not reset the camera.
- Pending section read cleanup no longer deletes a newer request for the same key.
- Tests: 442 Node regression tests, 293 JavaScript syntax checks, two focused Chromium simulations; public preflight passed. Tests use mocked MapLibre and storage; real device rendering and battery/GPS performance remain unverified.
- Existing downloaded map data and DEM cache names preserved. GitHub and Netlify unchanged.
