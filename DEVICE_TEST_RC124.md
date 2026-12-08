# RC124 MacBook and Android verification

Install from the extracted folder after stopping the previous server:

```bash
bash Install-RC124.command --no-source-setup --start
```

Use the same browser profile and preview origin as before. Confirm RC124 is shown. Existing downloads should remain available. Do not clear browser storage.

1. Open a downloaded map, switch to the standard viewer, pan and zoom quickly, and check that street details and section status recover. Test street search while the map loads.
2. Open enhanced view; toggle buildings and terrain independently, including both together. Confirm real building height and actual elevation instead of camera pitch only. Check zoom and map controls remain compact.
3. Use the previously downloaded elevation data. Disconnect Wi-Fi, pan, search, refresh, and restore Wi-Fi. Check map return, and avoid doing so during active navigation.
4. If an existing saved map contains missing sections, check the warning and resume the map download while online; do not deliberately corrupt existing data.
5. Repeat on Android. Actual large-area frame rate, memory, battery, GPS and field navigation remain pending. Note browser version, device, visible map sections and symptoms. Amap remains deferred.

Automated checks on the installed copy: `cd ~/MaraudersMap-RC18 && node --test tests/*.test.js`. Optional real vector installation and live data providers are not covered by the local installer checks.
