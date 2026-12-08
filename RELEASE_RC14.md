# Marauder’s Map 1.0 RC14

- Suggest a nearby locality name from visible place-label features when confirming a custom area. No extra reverse-geocoding requests. When labels are absent, use the selected latitude/longitude; users can edit the name.
- List custom area dimensions and source date with the name. Rename a saved custom area using separate IndexedDB metadata without changing its package identity or map blobs.
- Editing the name no longer invalidates a completed coverage check. Re-selecting the area replaces auto-suggested names, not manually entered names.
- Existing catalog files, grid coverage, and browser storage are unchanged. Nationwide coverage is not supplied by this update. The selected rectangle must still have published or saved sections.
- Tests: 116 Node regression tests, RC12 custom-area browser test, RC14 naming and grid browser simulation (mock MapLibre labels and IndexedDB), public preflight 11 entries / 146 references / 52 cached resources. Live place-label naming and actual downloads remain to be checked on the MacBook.
