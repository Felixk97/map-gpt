# V91 — Local pre-deployment resilience and stress testing

Base: exact V90 web archive. V89 Android and V86 CarPlay sources unchanged. No GitHub modification or Netlify deployment. No live provider requests or field testing.

## Fixes
- Service worker now installs the 44 static resources with HTTP cache reload, avoiding outdated browser-cache responses on a version upgrade. Failed installs do not activate or delete the old cache.
- Known offline HTML pages open from the cache with query strings. Home navigation falls back to the saved-route viewer on server HTTP 5xx responses as well as a network rejection. Normal 4xx responses and unrelated/API requests are not intercepted by these new rules.
- Routing endpoint now rejects invalid walking-alternative options before dispatching cycling or motorcycle routing; invalid requests do not consume provider requests. No new features or changed boarding verification.
- Cache version synchronized to V91, including existing tests' version assertions.

## Testing completed here
- V90 baseline: 73/73 Node test cases. V91: 76/76 (three new focused cases; covers cache install/upgrade failure and 5xx/query-link recovery, malformed request rejection without provider contact).
- Chromium simulations: 11 viewport scenarios (6 homepage/fallback, 3 passenger, 2 landscape); GPS progress, weak-fix rejection, arrival and permission recovery; same-watcher driving replacement and saved-route recovery. Maps and navigation data simulated.
- 30 start/stop passenger sessions: 30 GPS watch registrations, 30 cleared, stale callbacks ignored; no page errors. Not a memory profiler or battery measurement.
- Seven V89 pure-Java logic tests pass. No actual Android framework build or APK.
- Local deployment staging and verification: 11 entries, 44 cache assets, 134 static references.
- Actual localhost service worker navigation attempted, blocked by Chromium policy (`ERR_BLOCKED_BY_ADMINISTRATOR`). Simulated cache tests passed; actual offline reload remains unverified. A portable local browser test is included for macOS or other development machines. Safari/WebKit and Firefox compatibility not verified; optional test below is engine-specific.
- No comprehensive penetration test or physical device testing. Network-dependent Netlify build steps not run. Earlier limitations in V90 remain.

## Local MacBook commands (optional; no deployment required)
Unzip the web package into its own directory and open Terminal there. Node.js 22 is recommended for the same runtime as Netlify.

```sh
node --test tests/*.test.js
node scripts/stage-public.js
node scripts/verify-public.js
```

For an actual offline cache check, use an isolated Python environment (Python 3 and internet for the initial Playwright download are required):

```sh
python3 -m venv .qa-venv
source .qa-venv/bin/activate
python -m pip install playwright
python -m playwright install chromium
python tests/local-offline-browser.py
```

The test starts and stops its own loopback server, uses a fresh browser context, and checks the actual cache, offline navigation, retained local storage and HTTP 503 fallback. It makes no live routing requests. To try Playwright WebKit instead, install it with `python -m playwright install webkit` and run `TEST_BROWSER=webkit python tests/local-offline-browser.py`; that is an engine test, not a test of the installed Safari app. This portable test has not completed here due to the browser restriction above.

For a manual static preview, `python3 -m http.server 8000 --bind 127.0.0.1` from the extracted directory and open `http://127.0.0.1:8000`. Static preview does not run Netlify serverless functions. Stop with Ctrl+C. Do not enter or commit API secrets. Netlify production configuration remains as in V90.
