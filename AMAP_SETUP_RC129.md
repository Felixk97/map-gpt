# RC129 — AMap online route previews (private preview)

Use the rotated credentials, authorised overseas services and approved provider data-combination terms. From the extracted directory:

    bash Install-RC129.command --no-source-setup --no-vector
    cd ~/MaraudersMap-RC18
    python3 scripts/preview-grid.py --amap-test --amap-3d

Enter credentials privately in Terminal. Open http://127.0.0.1:8001/index.html. No production deployment or secure production proxy is included. The ten-request cap covers routing only, not map SDK requests.

## New checks (stationary)
1. Open Explore. Check the provider badge and map/search positioning.
2. Calculate an AMap driving route. When no mapped speed limits, cameras, signals or incident overlays need the standard renderer, the preview uses AMap automatically. Verify the selected/alternative lines, route cards and journey bar. Tap an alternative line and check the selection. Not all AMap driving previews will qualify.
3. Enable mapped speed limits or cameras and verify that the standard map appears with its existing overlays. Disable the options again; a compatible preview may return. A route with mapped signal or incident markers uses MapLibre.
4. Search a public transport journey (e.g. Maluri to Universiti). Use Hide rail lines to turn off the full-network overlay. The AMap preview should display mapped journey lines, dashed schematic/walking sections, and station pins/labels. The underlying timetable remains the existing planner. No unmapped gaps should be joined. Full-network and active transit guidance still use MapLibre.
5. Start driving only when safely stationary. Active driving uses the existing RC128 AMap integration where eligible. Stop guidance before switching modes. Verify fallback when offline and saved-map availability.
6. Test toolbar sizing, provider override, terrain switching and route cancellation. MapLibre remains authoritative; use Standard if routes or markers appear misaligned.

## Limitations
Mock SDK and local software checks only. Live Malaysia coverage, coordinate alignment, SDK overlay style, actual browser rendering, quotas and device performance require real testing. No live calls made. AMap routing/JS credentials are not embedded. Place search and autocomplete API migration, secure production configuration, full network and active transit rendering, lane-level SDK and actual junction imagery are pending. See AMAP_SETUP_RC128.md for previous setup details.
