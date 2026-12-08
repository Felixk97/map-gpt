# Marauder's Map 1.0 RC3 — hosted routing protection

Web candidate only. RC2 source retained; no Android/iOS or deployment changes.

## Change
The hosted `routing` function now refuses upstream routing attempts (HTTP 429) unless a valid shared Redis attempt budget is enabled OR the operator explicitly confirms provider-side hard quotas. Applies to Netlify production, previews and branch deploys (NETLIFY=true or recognized CONTEXT). An enabled but malformed shared budget fails closed even with the acknowledgment. The existing per-instance cap and shared Redis failure behavior are retained. The config-status response exposes only protection booleans, not keys. This gate covers this serverless routing handler, not all third-party traffic or all possible billing costs. Provider quotas must be verified separately. No quota or paid subscription has been chosen or activated.

### Configure before enabling provider keys
Option A: set `ROUTING_SHARED_BUDGET_ENABLED=true`, a positive integer `ROUTING_SHARED_DAILY_LIMIT` selected from the actual provider allowance, `ROUTING_REDIS_REST_URL` (HTTPS), and `ROUTING_REDIS_REST_TOKEN`. Shared attempt counting is not a billing quota. Configure provider-side controls as well.
Option B: only if hard provider-side quotas are actually configured and verified for every enabled provider, set `ROUTING_PROVIDER_HARD_QUOTA_CONFIRMED=true`. This is an operator assertion, not automatic verification. Never set it merely to bypass the gate. Without either protection, live routing requests to configured providers are refused. Map browsing and other functions are unchanged by this guard; their separate usage controls still need assessment.

## Verification
- 88/88 Node regression tests passed, including four new protection tests, mocked credentials and no external provider requests in the blocked test.
- Staging/preflight: 11 entry files, 45 offline cache resources, 136 references. Cache v93 retained because cached viewer assets are unchanged and the homepage is network-first.
- Chromium offline test attempted: ERR_BLOCKED_BY_ADMINISTRATOR on localhost. External map CDN DNS unavailable. No real offline/browser rendering test passed. Firefox/WebKit executables unavailable here. Previous RC2 simulation evidence remains separate.
- New live map test uses actual style and canvas, synthetic line, zoom, marker and pitch without paid API requests. Syntax checked, not run successfully here. No live Redis verification.

## MacBook validation (internet-connected)
From extracted application root, use Node 22 and Python 3 with Playwright. Commands:
```
node --test tests/*.test.js
node scripts/stage-public.js && node scripts/verify-public.js
python3 -m venv .qa-venv
source .qa-venv/bin/activate
pip install playwright
python -m playwright install chromium firefox webkit
for browser in chromium firefox webkit; do
  TEST_BROWSER=$browser python tests/rc3-live-map.py
  TEST_BROWSER=$browser python tests/local-offline-browser.py
done
```
WebKit is not the actual Safari application. In Safari, manually open the local site served via `python3 -m http.server 8000 --bind 127.0.0.1`; inspect the map, zoom, 3D, saved routes and offline preparation/reload. Actual GPS, provider/GTFS accuracy, battery and mobile device testing remain separate. Do not treat the synthetic line as a real road route. Run final tests on a staging deployment before 1.0.0.
