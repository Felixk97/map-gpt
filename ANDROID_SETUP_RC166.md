# RC166 — Transit feed and public data reliability

Continues RC162. Web UI remains RC135; Android version 1.0 RC166. Hosted Amap search source is hardened; nothing has been deployed.

- Android-only resume audits saved section bytes and hashes before requesting replacements; valid existing sections are preserved, and corrupt bytes are overwritten only by verified data. Shared cache candidates are checked before reuse or storage estimates. Full packages still offer the existing explicit Repair action.
- Native comparison search indexes forbidden turns and checks cancellation while reconstructing the result. The JavaScript router remains authoritative.
- Debug compilation starts with a clean build to avoid stale artifacts.
- Run `python3 android/self-test.py --browser` from the extracted package root for staged regression, pure Java checks and Chromium simulations. Without `--browser`, browser checks are not requested. Exit 0 means requested checks passed, 1 indicates failure, and 77 indicates a requested check was blocked. No API key required.

## RC163 changes

- The enhanced offline map skips hidden Canvas drawing while active; route and GPS overlays continue to update. Standard-map redraw is requested on renderer fallback and foreground return. Unchanged street-highlight geometry is reused.
- Fixed a planner startup race caused by the route rehearsal component requesting a control refresh before route state was initialized.
- Native route comparison accepts requests and delivers results only while the activity is in the foreground. Native results remain comparison-only.
- Experimental route comparison is grouped under a collapsed Routing diagnostics section; normal driving controls remain accessible.
- Unfinished Amap journeys with an unknown SDK destination now offer the local map planner after reconnection as well, without inventing a destination or starting GPS.
- Hosted Amap search rejects non-JSON or >1 MiB provider bodies, and rejects normalized results reflecting configured server credentials. Existing quota limits still apply. This is not a complete security audit or a proof of reduced billed API use.
- The consolidated self-test includes a staged vector simulation for hidden Canvas suppression and repaint after renderer failure. Actual frame rate, battery use, Android storage persistence and live SDK coverage remain unverified.

## RC164 changes

- Common streaming response reader for Amap search, driving and JavaScript proxy. Caps decoded response bytes at 1 MiB for search/proxy and 4 MiB for driving, rejects non-JSON or malformed UTF-8, and cancels invalid streams. The caps are local safety limits, not provider guarantees.
- Checks decoded provider JSON for configured private credentials before normalisation, including the Redis token in hosted proxy responses. Public JS key remains public. No full production security certification is implied; origin checks are not authentication.
- Shared Redis quota checks reject non-integer limit configuration before requesting quota and cap the response at 16 KiB. Failed quota checks deny the provider request. Counts attempts rather than billed usage. No extra upstream calls are added.
- Existing web RC135 UI, offline data, and navigation policies retained. Android package version advanced to RC164. Live provider compatibility with the tighter response checks is unverified.

## RC165 changes

- Mapbox driving/walking, OpenRouteService walking/cycling (including walking alternatives), and TomTom driving/motorcycle now use the shared 4 MiB bounded JSON reader. GeoJSON media types are accepted. Redirects are rejected and each provider's configured credential is checked for reflection before returning normalized data.
- Shared Redis quotas reject malformed, token-reflecting and explicit error responses even if they also contain a successful result.
- Eight legacy provider test fixtures now use realistic Fetch Response objects; existing assertions remain. Four new security regression tests cover valid routes, oversize responses, credential reflection and quota failures. No live provider requests performed.
- Consolidated self-test: all executable checks passed, including 555 Node tests, pure Java checks and three Android workspace simulations. The full-origin storage test remains blocked (exit 77). Hosted configuration/search/diagnostics simulations and public deployment preflight also passed. Live routing provider compatibility, production security, APK compilation and physical devices remain unverified.
- No web UI, offline cache manifest, Android routing policy or bundled map data changes. No deployment or signing performed.

## MacBook build setup (when ready)
From the extracted RC166 package root, select the JDK 17 already installed on the Mac:

```sh
export JAVA_HOME=$(/usr/libexec/java_home -v 17)
export PATH="$JAVA_HOME/bin:$PATH"
python3 android/build-release.py --check-compile
```

Install Gradle 8.9 from its official distribution, add its `bin` directory to PATH or pass `--gradle /absolute/path/to/gradle`. Install Android SDK platform 35 and Build-Tools 35.0.0 using the official Android SDK Manager (Android Studio or command-line tools). The default Mac SDK location is `~/Library/Android/sdk`; pass `--sdk` if different. Run `python3 scripts/install-offline-maplibre.py` to install the pinned renderer; alternatively pass `--archive` with a trusted official package tarball. Then repeat the compile preflight and run `python3 android/build-release.py --compile-only`. This debug build uses a dummy Amap key and is not intended for live navigation or distribution.

For release only, use `python3 android/build-release.py --check-only` and then `python3 android/build-release.py` with the original registered external keystore. The signing script prompts privately and verifies the certificate. Do not regenerate the registered keystore or send credentials.

## Full-origin browser storage test
On a browser authorised to access the intercepted Android workspace origin, install the Python Playwright dependency and its Chromium browser (or point `TEST_BROWSER_PATH` at a compatible local Chromium). From the root run:

```sh
python3 android/stage-offline.py --allow-missing-vector
python3 android/tests/workspace-browser.py
```

For enhanced renderer coverage, install the pinned MapLibre bundle before staging. The test serves local staged fixtures via interception, checks real Chromium IndexedDB, and does not consume Amap credits. A pass still does not replace physical Android WebView persistence testing. Exit 77 indicates the browser policy prevented the test from executing; other nonzero exit codes are failures.

## Remaining blockers

Actual Android compilation, MapLibre rendering, full-origin storage persistence, and live Malaysian Amap verification remain pending. The full-origin Chromium test still returns exit 77 under the current browser policy. Do not interpret simulated tests as an APK or live navigation certification. No live API requests, signing or deployment performed.

## RC166 changes

- Hosted transit and passenger-network feed downloads use a bounded streamed reader (32 MiB per ZIP). ZIP extraction checks central/local headers, duplicate selected names, uncompressed lengths, and CRC32 for supported GTFS members. Extraction limits selected members to 150,000,000 bytes individually and 180 MiB per archive in total. These are policy limits, not a bound on all process memory or CSV parsing overhead. ZIP64 and encrypted archives are unsupported. Node 22 is required (already configured on Netlify).
- Destination opening-hours and toll data use bounded JSON responses (1 MiB and 4 MiB respectively). The four public feed endpoints reject redirects. Existing error and cached-data fallback policies are retained.
- Live feed sizes, redirect behavior, and compatibility with official Malaysian archives have not been verified; an otherwise valid feed exceeding a cap or using an unsupported format will be rejected. No live service calls made.
- Synthetic ZIP and response tests and the consolidated self-test passed except for the existing full-origin browser policy block (exit 77). Public staging and verification passed. Android SDK compilation, actual WebView persistence, and live Amap remain pending.
- Web UI remains RC135 and Android source version advances to RC166. No credentials embedded; no deployment changes.
