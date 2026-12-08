# Marauder’s Map Malaysia — 1.0 RC107

- Mobile autocomplete results now remain in the scrollable sheet layout; larger text, 44px input/clear/result targets, bounded scrollable results. Desktop layout retained.
- Main autocomplete searches the nearest 16 downloaded sections, with a 1.2-second scan budget and 1.7-second outer deadline. Saved results are identified by map name; duplicate sections and road labels are filtered and unreadable sections skipped. Existing regional-map viewer still offers full selected-map search. Saved coordinates are representative map points, not verified building entrances. Main-page search is available when that page remains open; cold offline startup still uses the regional viewer.
- My location now requests a fresh accurate GPS fix when resolving a route origin, rather than silently using an old position. Fixes older than 15 seconds, accuracy over 35 m, or future timestamps over two seconds are rejected. Delayed locate responses do not overwrite manually changed search text or mode. Existing active-navigation algorithms retained.
- New shell cache generation v196, 70 cached resources. Historical releases and existing downloaded storage schema retained. No provider, GitHub, Netlify, 3D or terrain changes.

Verification: 403/403 Node regression tests; three focused Chromium simulations (existing autocomplete, mobile layout and GPS, downloaded-search integration with a controlled section reader); public preflight passed. Real IndexedDB data, full app rendering, live GPS and route behavior still require device/field tests. The limited autocomplete scan is not a complete offline map index.

Installation when ready: `bash Install-RC107.command --no-source-setup --no-vector --start`. Retain the existing target and browser origin.
