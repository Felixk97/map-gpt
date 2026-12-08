# RC116 offline buildings + terrain device test

Keep the same preview origin and existing map data. Install RC116 from an extracted folder using `bash Install-RC116.command --no-source-setup --start` (omit source setup flag if you need local map source preparation). Local MapLibre engine installation is optional but required for actual vector extrusion.

1. Open an existing detailed downloaded map, preferably with mapped height data. Select the vector viewer and prepare the local vector engine while connected if necessary.
2. Turn on 3D buildings before sections finish loading. Confirm street-detail zoom, then raised footprints once eligible data loads. Inspect 3D should focus on a mapped or estimated building. Turn off 3D and confirm flat view.
3. If no mapped heights exist, verify that the view reports this accurately; explicitly enable Estimate heights only if approximate buildings are acceptable.
4. Download elevation for that same area, then disable network access. Turn on both 3D buildings and 3D terrain. Check that terrain and raised buildings are visible together. Turn terrain off: buildings should remain raised. Turn buildings off while terrain is active: terrain should remain raised. Disable both: standard map.
5. Change saved areas, verify no old geometry is displayed and no online tile requests are needed. A road-only map cannot supply missing building footprints; download a detailed map when connected.
6. Use render diagnostics to report coverage/height counts. Diagnostics do not prove visual facade rendering; inspect actual view on MacBook and Android.

Record device, browser, map detail profile, test result and any errors. Avoid using controls while driving.
