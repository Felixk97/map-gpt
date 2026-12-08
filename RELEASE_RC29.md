# Marauder’s Map 1.0 RC29 — Clean offline map interface

- Both the downloaded regional map and the homepage’s offline fallback now open the same full-screen viewer, with a desktop sidebar and a mobile map-first layout. The mobile search panel can collapse.
- Zoom, compass, GPS and 3D are floating controls; 3D starts off and tilt appears only when 3D is on. Region metadata, section/building counts, manual rotation and renderer preview are under Map settings & information.
- Offline search, saved-route overlays, stationary route planning, rehearsal and existing GPS monitoring remain available. The standard viewer still uses Canvas; the optional vector renderer remains a separate preview, now opening the selected region.
- The online map no longer reports readiness merely because the style loaded: it waits for visible basemap features in a nonzero-size canvas. Sustained provider/network failures invoke the saved-map fallback. This is a readiness/fallback fix, not confirmation that the user's online tile service is working.
- Saved data and the PBF source remain unchanged; no map redownload is required. Cache updated to v117; the locally prepared vector engine cache is preserved.

## Testing
163 Node regression tests, five targeted browser simulation scripts (desktop/mobile shell, fallback/recovery, rotation/3D, rehearsal and GPS replacement preview), public staging and cumulative installation check. Browser fixtures use synthetic roads and buildings, not actual Lumut data. Actual online tiles and local MapLibre/WebGL remain to be verified on the user's MacBook.

## Installation
Extract this ZIP to a separate folder. Stop the existing server with Control+C. Run `bash Install-RC29.command --start --no-source-setup` from the extracted folder. It upgrades the existing ~/MaraudersMap-RC18 directory without deleting the source or map files. Keep browser and http://127.0.0.1:8001 origin unchanged. Refresh, open Offline maps and select the detailed Lumut package; click Open regional map. If the old viewer still appears, press Prepare offline viewer while online, then refresh. Do not clear site data.
