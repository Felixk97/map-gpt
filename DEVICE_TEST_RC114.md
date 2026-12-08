# RC114 consolidated device and field acceptance

Install in the usual application directory (keep the same browser profile, host and port to preserve IndexedDB). Extract this ZIP separately; run `bash Install-RC114.command --no-source-setup --no-vector --start`. For offline vector tests, the pinned local MapLibre engine must already be installed; otherwise run the installer without `--no-vector` while connected. Use the printed preview URL; the local preview listens on loopback, so Android needs a separately accessible HTTPS deployment or approved secure test origin. No deployment is included in this release.

Record PASS / FAIL / BLOCKED for each check, device/browser, version, and error text. Do not send credentials, precise GPS coordinates or personal route history. Run all moving tests as a passenger or safely stopped.

## MacBook
1. Confirm RC114, default flat map, and previously saved map names. Search a mapped location in central Kuala Lumpur, e.g. KLCC; open Settings > Map display > 3D buildings. Confirm the view zooms to street detail and building facades (not only tilted roads) appear. Pan/zoom; if no geometry, note the status. Switch off and check the map is flat again.
2. Search a hilly area, e.g. Bukit Gasing. Enable 3D terrain (online). Wait for DEM status; rotate/pan to inspect actual ridges. Disable and confirm the map remains usable. Repeat with internet disconnected; verify downloaded map fallback and return online. DEM availability is not proof of terrain visual correctness.
3. Download a map using the existing workflow, then test downloaded street search, 3D building inspection and the saved terrain shading toggle. Downloaded DEM samples must exist for shading; offline elevation-displaced mesh is not provided in RC114. Do not delete existing downloads to test.
4. Confirm multiple public transport routes Maluri to Universiti, station entrance/exit selection and date-aware ETA, toll preference and saved-place shortcuts.
5. Optional AMap preview: only with approved domain-restricted test credentials and accepted provider terms. Test 2D/3D preview, timeout/retry and return to original map. The preview is independent; not a replacement for routing. Do not include keys in any screenshot or report.

## Android (secure origin)
6. Confirm responsive controls in portrait/landscape, two-finger zoom, and both optional rendering modes. If WebGL fails, verify standard fallback remains available. Device GPS requires a secure origin.
7. Confirm download selection, offline/online switching, search and walking route. Check interrupted driving/multi-stop destination recovery after refreshing while safely stopped. Confirm stale GPS cannot restart guidance or present current ETA.
8. Compare battery saver on/off on comparable journeys with screen brightness and network conditions controlled. Record duration and battery percentage; do not assume savings from simulation.

## Field (not simulated)
9. Walking: verify station entrance and exit against signs, accessibility and actual walking connections. Do not trust an unverified indoor path.
10. Transit: verify platform/direction, transfer and last-train checks against operator signs/timetables. No live train timing is used.
11. Driving: verify maneuver, route changes, toll/non-toll options, ETA during lost GPS, parking access and safe rerouting. Do not interact with the phone while driving.

Use the existing downloaded-vector render diagnostic export if needed. Real provider, WebGL, GPS, offline storage and physical navigation results remain unverified until observed.
