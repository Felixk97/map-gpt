# RC153 — Native offline route comparison

Based directly on RC152. The public web application remains RC135; web and bundled map data are unchanged.

## Optional Android route comparison

In the app-local downloaded map, open Plan route, select driving endpoints and a road preference, then enable **Compare native route (experimental)** before pressing Find route. The original JavaScript route calculation remains authoritative. The additional check sends a bounded, already filtered road graph through an origin-targeted Android WebMessagePort to the Java kernel. It compares the computed distance (0.1 m tolerance) and mapped node sequence. Matching distances with ambiguous or different paths are explicitly distinguished from matching paths. No native result is used to start, save, or replace guidance.

The comparison is off by default, is skipped for walking and GPS replacement previews, and supports at most 20,000 input points, 20,000 graph nodes, 40,000 directed edges and 40,000 restricted turns, with a 1,000,000-character message limit and a four-second cooperative native calculation budget. One comparison runs at a time. Closed pages and stale route replies are ignored; the existing route remains available on errors or timeouts. No network, API credentials, or location permission is needed for the comparison itself. The port grants no file or navigation access.

## Verification and build

Desktop Java logic, Node graph/message tests and staged Chromium UI simulation are supported. The UI simulation mocks the Android port and browser storage; it does not certify WebView message delivery, Android SDK compatibility, persistent storage or actual routing performance. Compile and test on the signed Android APK before enabling native route results for navigation. See RC152 and RC139 guides for the build prerequisites and device workflow. Run `python3 android/build-release.py --check-only` to check local build prerequisites without credentials. No provider data is merged, no API calls are made, and deployment settings are unchanged.
