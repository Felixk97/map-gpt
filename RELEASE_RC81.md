# RC81 — Saved routes and parking on the map

- Online Saved shortcut and offline Saved routes / Parking shortcuts open a modal sheet in the same map tab. Existing saved-route and parking tools are reused in a same-origin embedded document, not rewritten as a separate library. Explicit links can still open the full pages.
- From the offline map's saved-route sheet, Show on map selects the saved route in the parent viewer. Route list refreshes after sheet closure. The selected saved route is drawn against the available downloaded coverage, not new routing. Save route & plan parking opens the specific saved route's parking sheet.
- Opening the sheet is blocked during parent navigation/GPS tracking. A return to the online map waits while the sheet is open. Route selection messages require the embedded window, same origin and an existing local route ID. Closing the sheet discards its temporary document; persistent route storage is unchanged.
- Shared compact drawer style and existing compact route cards; mobile bottom sheet and desktop side sheet. Added one cached module. Existing parking calculations, route storage and navigation are retained.

Tests: 324/324 existing regression checks, drawer control and message simulation, existing route-card simulation, RC79 desktop/mobile UI simulation, fresh install and upgrade from RC80 with local file preservation. Public build: 12 pages, 67 cached assets, 201 references. Real-origin browser navigation remains blocked; actual iframe loading, cache reload and device storage need MacBook verification. Actual MapLibre extrusions, elevation preparation and nationwide publication remain unresolved. Rail journeys still use existing separate library; parking still uses embedded saved-route tools rather than a fully native map panel. No deployment changes.

Install only when ready to retest: `bash Install-RC81.command --no-source-setup --start`. Existing browser data should not be cleared.
