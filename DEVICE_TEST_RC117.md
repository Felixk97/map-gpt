# RC117 device retest

Install from the extracted distribution with `bash Install-RC117.command --no-source-setup --no-vector --start`. Preserve the existing browser origin and port. If the local MapLibre engine was never installed, omit `--no-vector` during a connected installation.

1. Confirm RC117 in the main map and downloaded-map header.
2. Open a detailed downloaded map, enable 3D buildings, move between areas with and without saved building heights, and confirm that the camera changes only when coverage changes. Test estimates off and on. Turn 3D off and confirm flat view unless terrain is enabled.
3. Download elevation for a selected area. Cancel partway, reconnect and resume. Confirm progress, saved size and tile count; valid tiles should not need downloading again.
4. Disconnect the network and enable saved 3D terrain, then combine it with buildings. Confirm actual terrain slopes and extruded facades. Switch terrain off and confirm building perspective remains. Pan outside saved coverage and confirm standard map fallback.
5. Confirm ordinary map search, saved maps, and navigation work after returning online. Test actual Android GPS only in a safe setting, with a passenger operating the device or when stopped.
6. If a saved elevation error occurs, allow integrity verification to complete. Resume incomplete tiles while online; if all tiles decode but rendering still fails, report the device and browser error. Do not deliberately corrupt personal data for this test.

See DEVICE_TEST_RC114.md, DEVICE_TEST_RC115.md and DEVICE_TEST_RC116.md for earlier full-device checks. Report PASS/FAIL with screenshots and renderer diagnostics. Simulations do not establish actual WebGL rendering, live provider coverage, browser storage persistence or physical navigation accuracy.
