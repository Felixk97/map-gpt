# RC122 device testing

1. Extract RC122 separately, stop the previous server (Control+C), and run `bash Install-RC122.command --no-source-setup --start`. Keep the existing Chrome profile and preview port.
2. Confirm RC122 is shown. Search KLCC and enable the compact building and terrain buttons beside zoom. Check actual geometry, both independent toggles and the status panel. For terrain, also try a hilly area.
3. Open Offline maps → Elevation storage (or `http://127.0.0.1:8001/offline-vector.html` when using the usual local preview). The local MapLibre engine is required. Keep all other map tabs closed during cleanup.
4. Use a disposable test area, download its elevation, delete only the test map, then reopen Elevation storage. Choose **Clean unused elevation**. Review the confirmation and first cancel; repeat and confirm only if the test elevation does not overlap any map you want to retain. Overlapping caches are intentionally protected.
5. Verify other downloaded maps, buildings and elevations are still available. Disconnect Wi-Fi and verify the previously prepared offline renderer and terrain. Report any errors or screenshots. Real storage/rendering tests remain outstanding.
