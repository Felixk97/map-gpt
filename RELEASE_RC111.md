# Marauder’s Map Malaysia — 1.0 RC111

- Selecting a saved destination now invalidates the previous route and itinerary preview, clears autocomplete, restores the saved coordinates, closes Settings and returns focus to the destination. Active driving guidance remains protected.
- Adding a saved place as a stop now closes Settings on success, revealing the stop editor.
- Delayed destination saves are discarded after destination edits or a newer save. Removing all favourites also cancels any pending save, preventing old results from recreating removed entries.
- Delayed stop lookups are discarded if the itinerary or search input changes before completion.
- Legacy V31 browser fixture now passes a candidate to the reroute validator and uses the actual requested GPS origin. V40 includes the relocated stop editor and checks its specific status. Neither fix weakens the application GPS validation.
- Offline shell v200; 71 resources. Existing map data formats, 3D buildings, terrain, Amap, GitHub and Netlify unchanged.

Verification: 419/419 Node tests; six focused Chromium simulations (V31, V40, RC111 saved-place races, RC110 journey recovery, RC110 transit GPS and RC110 battery controls). Fresh installation and RC110 upgrade passed; all data file hashes identical before and after upgrade, including a local sentinel. Deployment preflight passed (12 pages, 71 cache files, 216 references). Actual live map rendering, GPS, provider performance, device storage and battery consumption remain unverified.

Install when ready: `bash Install-RC111.command --no-source-setup --no-vector --start`.
