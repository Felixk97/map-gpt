# RC167 — Android compile automation and public transport feed stability

Continues RC166. Web UI remains RC135; Android source version is 1.0 RC167.

## Android compile verification on GitHub

The new `.github/workflows/android-compile.yml` runs on relevant pushes and pull requests, or manually from Actions → Android compile verification → Run workflow after this package has been committed to your repository. No GitHub repository has been changed by this package. GitHub Actions must be enabled and its runners must be able to retrieve dependencies. GitHub's usage limits may apply.

The job installs JDK 17, Gradle 8.9, Android platform 35, Build-Tools 35.0.0 and the existing pinned MapLibre package, runs synthetic checks, then compiles a debug APK using a placeholder Amap key. It checks the APK package ID and signing structure. It deliberately does not publish the APK or use the release certificate, real credentials, GitHub secrets or Netlify. A failed dependency download or SDK compile is a genuine failed job, not a pass. This workflow has not been executed on GitHub yet.

For signed release builds, use the existing private `android/build-release.py` procedure and original external keystore; see ANDROID_SETUP_RC166.md for the earlier setup. Never commit signing credentials.

## Transit changes

Concurrent requests in a single warm function process can reuse an in-flight GTFS download. At most two downloads/decode operations run concurrently in that process. Raw feeds are not persistently cached. The railway-overlay handler shares one refresh across concurrent calls and labels stale fallback data. Existing provider size and integrity limits remain in place. This is not a distributed lock or memory limit across Netlify instances. Live feed compatibility and latency remain unverified.

## Local tests

Run `python3 android/self-test.py` from the package root. Add `--browser` when the browser environment supports the required origins. Android SDK compilation and actual WebView storage require separate verification.
