# RC115 — True offline 3D terrain acceptance

## Requirements
- Use the same application origin/port as your existing downloaded maps.
- A compatible WebGL browser and the locally installed, cached MapLibre engine are required. Prepare the offline shell and vector engine while online (existing installation tools).
- No Amap API key is needed for this feature. Elevation source: Mapzen / AWS Terrain Tiles; source attribution and licensing: https://github.com/tilezen/joerd/blob/master/docs/attribution.md.

## Test steps on MacBook and Android
1. While online, open an existing downloaded map (e.g. Seputeh), select **Use enhanced renderer**, then expand **Map layers**. The standalone Offline vector map page also supports the new controls.
2. Select **Download elevation**. The planned tile count and stored MB appear in the status. Cancel a download and resume it; the already saved tiles should not be fetched again.
3. Wait for all tiles to be saved. Select **3D terrain** and move to a hilly area inside the downloaded map. Check visible slopes, road draping and the attribution; use a known hilly area rather than a flat city centre. Compare with Surface shading and the standard view. A terrain status is not a substitute for visual verification.
4. Turn off internet access. Toggle terrain off and on; confirm the elevation is still available. Refresh and reopen the downloaded map. Confirm the downloaded tile count remains complete and 3D terrain can be enabled without network access. Check the browser's Network panel where possible.
5. Zoom out below the planned DEM zoom or move outside the selected map area; verify return to standard flat rendering rather than an endless loader. Switch maps and verify no stale terrain remains. Test 3D buildings independently and with terrain.
6. Turn off 3D terrain, select **Delete elevation** and confirm. Only the elevation cache for this tile area should be removed; street maps and settings must remain. If two saved maps use the identical elevation tile area, they share the same cache. Removing a street map does not automatically remove its separate elevation cache; delete elevation first if you no longer need it.
7. Repeat on Android. If storage is evicted, the app should require a new elevation download; existing standard maps should remain usable if their own storage is still present.

## Limits
- Downloads cover the selected saved map's bounding rectangle plus a one-tile border. Zoom 13, 12 or 11 is chosen to stay within 256 tiles per area. A tile is capped at 512 KiB (maximum payload 128 MiB per area); actual size varies. Source resolution varies by region; terrain is not survey-grade. Existing downloaded contours do not automatically become a DEM.
- Terrain is visual only. No routing slope, road gradient, elevation-based ETA, or safety guidance is inferred. The standard viewer retains its prior surface shading and contour behavior. Terrain defaults off, and is only enabled manually in the enhanced vector viewer.
- Live AWS coverage, persistent browser storage, actual MapLibre DEM decoding/WebGL, mobile memory and device performance remain unverified in the development sandbox.
