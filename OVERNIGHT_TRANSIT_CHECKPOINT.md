# RC171 Night 2 — timetable recovery
Verified changes on the private RC171 source build. Android version/build identifiers are unchanged; there is no new APK.

When timetable requests overlap in the same browser worker, they share one extraction per feed. If the preferred timetable ZIP cannot be extracted, the app tries the other existing source. Corrupt downloads are not cached and healthy feeds still appear when another is unavailable.

The targeted test runs the actual worker message handler with synthetic downloads and a simulated ZIP decode, without network requests. No live feed or Android device was used.
