# Marauder’s Map Malaysia — 1.0 RC1

Release Candidate 1 (semantic version `1.0.0-rc.1`), derived from V91. Internal build/cache generation 92. This is a web pre-deployment candidate, not a production-tested release. Android V89 and existing CarPlay preview remain unchanged. No GitHub or Netlify changes made.

## Changes
- Public version renamed from V91 to 1.0 RC1; application name, app identity, saved journey storage and previous release notes retained. Cache consumers consistently use generation 92; the upgrade test covers migration from V91.
- Toll and rail-network endpoints reject unsupported HTTP methods before requesting upstream data. Toll endpoint rejects malformed or non-string IDs. Notification clicks now reject malformed URLs safely, in addition to existing same-origin/scope checks.
- Browser simulation scripts now support Playwright-managed Chromium on macOS; optional `TEST_BROWSER_PATH` allows an explicit browser executable. Existing Linux Chromium path remains usable when present.

## Checks performed in the separate development environment
- V91 baseline: 76/76 Node test cases passed. RC1: 80/80 passed, including four new focused tests for version consistency, HTTP method/ID validation, upstream failure, and notification URL safety. Two older tests had cache generation allowlists ending at 91; these were updated for generation 92.
- 7 Chromium simulation scripts passed: 11 viewport scenarios (6 homepage/fallback, 3 boarding/transfer, 2 landscape), GPS and permission recovery, 30 start/stop cycles, driving replacement and saved route recovery. Mock maps and simulated GPS; no live provider calls.
- 160 JS files and 7 inline script blocks syntax checked; 64 Python test scripts parsed.
- Deployment stage and preflight: 11 entry files, 44 cached resources and 134 static references verified. Backend, tests and scripts excluded from the staged site. Network-dependent Netlify build steps not run.
- Actual localhost service-worker test attempted on V91, blocked by Chromium policy (ERR_BLOCKED_BY_ADMINISTRATOR). Real offline reload and service-worker upgrade on a live browser remain unverified. No browser memory/CPU profiling or comprehensive penetration testing completed. Installed Safari, Firefox, Android framework build and Xcode build unverified. No physical field test or Netlify deployment attempted.

## Local MacBook testing (without Netlify)
Extract this ZIP into a fresh folder. Open Terminal in that folder. Node.js 22 and Python 3 are recommended. No routing API key is required for these checks.

```sh
node --test tests/*.test.js
node scripts/stage-public.js
node scripts/verify-public.js
```

For browser simulations (initial dependency/browser installation requires internet):

```sh
python3 -m venv .qa-venv
source .qa-venv/bin/activate
python -m pip install playwright
python -m playwright install chromium
python tests/v86-interface.py ./qa-screenshots
python tests/v87-transit-design.py ./qa-screenshots
python tests/v90-landscape.py ./qa-screenshots
python tests/v89-gps-browser.py
python tests/v91-transit-stress.py
python tests/v85-browser.py
python tests/v85-saved-browser.py
python tests/local-offline-browser.py
```

The last test starts a loopback server and attempts actual service-worker installation, offline navigation and 503 fallback. For a WebKit or Firefox engine test, install the relevant Playwright engine and use `TEST_BROWSER=webkit python tests/local-offline-browser.py` or `TEST_BROWSER=firefox python tests/local-offline-browser.py`. These are not installed Safari or Firefox UI tests. On macOS, the installed Safari browser should additionally be checked manually. The static preview (`python3 -m http.server 8000 --bind 127.0.0.1`) does not run serverless functions; stop with Ctrl+C. Do not commit any credentials.

Further fixes can use 1.0 RC2, RC3, etc., then 1.0.0 only when acceptance testing is complete. Preserve the monotonically increasing internal cache number independently of the public version.
