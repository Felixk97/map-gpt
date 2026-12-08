# RC162 — Verified offline download resume and routing efficiency

Continues RC161. Hosted web runtime and Netlify configuration remain unchanged. Android version 1.0 RC162.

- Android-only resume audits saved section bytes and hashes before requesting replacements; valid existing sections are preserved, and corrupt bytes are overwritten only by verified data. Shared cache candidates are checked before reuse or storage estimates. Full packages still offer the existing explicit Repair action.
- Native comparison search indexes forbidden turns and checks cancellation while reconstructing the result. The JavaScript router remains authoritative.
- Debug compilation starts with a clean build to avoid stale artifacts.
- Run `python3 android/self-test.py --browser` from the extracted package root for staged regression, pure Java checks and Chromium simulations. Without `--browser`, browser checks are not requested. Exit 0 means requested checks passed, 1 indicates failure, and 77 indicates a requested check was blocked. No API key required.

## MacBook build setup (when ready)
From the extracted RC162 package root, select the JDK 17 already installed on the Mac:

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
