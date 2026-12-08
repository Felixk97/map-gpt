# Marauder’s Map 1.0 RC118

- Adaptive offline vector rendering: Economy, Balanced and Standard profiles cap pixel ratio and canvas dimensions using browser-reported device resources and viewport size. No route geometry, GPS accuracy or saved building heights are reduced. The choice is made at renderer startup, not a measured frame-rate controller.
- WebGL context loss in the integrated offline vector viewer triggers one safe fallback to Canvas, restores the camera and controls, and allows a deliberate retry. Standalone enhanced viewer exposes a retry and retains the standard-viewer link.
- Elevation management: selected elevation cache can be deleted even when all tiles are damaged. Storage details show validated tile bytes and browser site storage/quota estimates where supported. Deletion is explicit, scoped to the selected elevation tile coverage; maps with identical coverage may share it. No automatic orphan-cache cleanup or deletion of street/building data.
- Building diagnostics identify loaded polygons (not unique buildings) and selected rendering profile.
- Automated tests: 445 Node tests, 295 JavaScript syntax checks, five focused Chromium simulations. Public preflight passed. Real WebGL, storage persistence, battery and GPS still require device testing. No changes to GitHub or Netlify.
