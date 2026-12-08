# Marauder’s Map 1.0 RC6 — MacBook acceptance feedback

- Automatic weather startup bound to the actual asynchronously initialized map; request deadline, retry, reconnection and low-data behavior.
- Compact route editor: independent clear buttons, swap and clear-all beside inputs; stale route preview invalidated on edits. Add ordered intermediate stops (up to five), reverse order when swapping, and promote a previous destination to a stop when adding a new destination. Existing ordered driving leg planner reused; preview then load each leg; other modes explicitly reject intermediate driving stops.
- Wheelchair routing is inside Walk menu; accessibility language still applies to the option. Gear menu remains for settings.
- Replace ambiguous toll question marks with estimated matched amounts, unknown/unpriced status, or mapped avoidance estimates. Do not imply no toll where data is absent. No new toll dataset or live integration has been verified.
- Offline preparation displays explicit registration/download/cache verification/error status, wraps action buttons, refreshes service-worker registration, and increments cache generation to v94. The homepage references the new initializer with a version query to bypass stale cache. A prepared viewer is not a downloaded neighbourhood map.
- Actual HTTP browser testing in this development environment is blocked (`net::ERR_BLOCKED_BY_ADMINISTRATOR`); actual service-worker installation/reload and live weather/provider checks remain acceptance tasks on MacBook. Existing cache tests and simulated browser readiness are not live verification.

## Local preview
Extract the ZIP; in the extracted folder, run `node scripts/stage-public.js` then `python3 -m http.server 8001 --bind 127.0.0.1 --directory dist`. Open `http://127.0.0.1:8001/index.html`. Port 8001 isolates the old service worker and local browser storage; saved places/routes on port 8000 remain there. This is a static preview, not Netlify Functions. Retain original versions and do not enable paid providers for this test.

## Validation
91 existing Node regression tests passed; 6 full-page layout scenarios and 3 settings integration scenarios passed using simulated map; 2 new viewport feedback browser checks passed with delayed map startup, synthetic weather and mocked cache/routing. 139 deployment references and 45 cache files verified. No GitHub or Netlify changes.
