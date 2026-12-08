# RC161 — Regression fixture repair and Android build readiness

Continues RC160. No hosted application runtime, bundled map data, or Netlify configuration changes. The Android version is 1.0 RC161.

## Resolved
- The vector-follow browser test no longer clicks the retired, hidden inline control. It exercises the enhanced renderer entry point, shared search, intentional Canvas fallback during route planning, the real offline route worker, route overlay reopening, shared GPS following, graphics failure fallback, and endpoint rejection in a real gap between synthetic downloaded sections. It opens the collapsed layers controls before using GPS. This is a mocked renderer test, not WebGL certification.
- Compilation-only prerequisites are distinct from release signing. Both build paths validate the pinned MapLibre manifest and asset hashes before any credential prompts. No secrets are needed for the compile-only check.
- The staged-workspace browser test reports an explicit BLOCKED result (exit 77) for ERR_BLOCKED_BY_ADMINISTRATOR. Other navigation errors and assertion failures remain failures. It does not bypass the browser policy or substitute a pass for the storage test.

## MacBook build setup (when ready)
From the extracted RC161 package root, select the JDK 17 already installed on the Mac:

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

## Verification and remaining blockers
542 Node regression tests passed; the repaired vector simulation, workspace and lifecycle simulations, 10 build checks, staging checks and deployment preflight passed. The actual full-origin storage test was blocked by browser policy. The container has JDK 21 rather than 17, and lacks Gradle 8.9, Android SDK and MapLibre distribution. Attempts to resolve the official Gradle, Android SDK and npm servers failed. A real APK cannot be built here. No live API calls, signing or deployment performed.
