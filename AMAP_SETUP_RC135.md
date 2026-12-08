# RC135 — centralised AMap hosting (development / staging)

The local RC132 instructions remain valid. RC135 adds a separate **opt-in hosted trial**, not an activated public deployment. No real credentials, Redis account, Netlify changes or live AMap requests were used in development.

## Local MacBook

Extract RC135 separately, stop the existing server, and run:

```bash
bash Install-RC135.command --no-source-setup --no-vector
cd ~/MaraudersMap-RC18
python3 scripts/preview-grid.py --amap-test --amap-3d --amap-search-city VERIFIED_NINE_DIGIT_CODE
```

Replace `VERIFIED_NINE_DIGIT_CODE` with the area code verified by AMap (`python3 scripts/check-amap-area.py`). Omit `--amap-search-city` if not yet verified. Enter rotated credentials privately. Local limits remain 10 routing and 20 search attempts per server run; JS map usage is separate. Local mode may expose the test JS security code to the local browser. Do not use that mode for public deployment.

## Netlify configuration — for later, not required now

Use Netlify environment variables scoped to Functions, not a committed `.env` file or front-end bundle. Rotate previously exposed credentials. Confirm authorised Malaysian coverage and provider hard quotas before enabling hosted features. Keep all activation flags off until reviewed.

| Variable | Purpose |
|---|---|
| `AMAP_SITE_ORIGIN` | Exact HTTPS origin, e.g. `https://jalantuju.netlify.app` (no trailing slash) |
| `AMAP_HOSTED_ENABLED` | Master hosted display/search opt-in; default off |
| `AMAP_JS_ENABLED` | Enable hosted JS configuration / restricted proxy |
| `AMAP_JS_KEY` | Public JS application key (domain-restrict in AMap console) |
| `AMAP_JS_SECURITY_CODE` | Secret, Functions only |
| `AMAP_API_KEY` | Web Service key, Functions only |
| `AMAP_SEARCH_ENABLED` | Enable hosted search (independent of map display) |
| `AMAP_SEARCH_CITY` | Verified nine-digit AMap area code; fixed configured search region |
| `AMAP_SEARCH_DAILY_LIMIT` | Positive integer shared search attempts per UTC day |
| `AMAP_JS_PROXY_DAILY_LIMIT` | Positive integer shared proxy attempts per UTC day |
| `ROUTING_REDIS_REST_URL` | Existing Redis-compatible HTTPS REST service URL |
| `ROUTING_REDIS_REST_TOKEN` | Secret Redis REST token |
| `AMAP_ROUTING_ENABLED` | Existing independent routing opt-in |
| `ROUTING_SHARED_BUDGET_ENABLED` | Set true for shared routing protection |
| `ROUTING_SHARED_DAILY_LIMIT` | Positive integer shared routing attempts per UTC day |
| `ROUTING_BUDGET_NAMESPACE` | Unique routing namespace per site |

A Redis-compatible REST service that supports atomic `EVAL` is required for hosted search and JS proxy. Those functions fail closed if the counter is unavailable. Budgets count attempts, not AMap charges, and are independent of Netlify credits, JS map/SDK tile requests and routing. Configure provider-enforced quotas separately. Redis itself may incur usage costs. The existing routing protection continues to operate independently. Same-origin checks reduce accidental browser cross-site use; they are **not authentication** and non-browser callers can spoof headers. Shared limits bound the enabled REST attempts, not all site traffic or provider billing. Before public release add abuse/rate-limit protections appropriate to your hosting plan.

## Hosted trial behavior

- HTTPS app fetches `/.netlify/functions/amap-config` automatically when online. Hosted UI hides manual credential entry. Configuration returns only the public JS key and same-origin `serviceHost` when enabled, and a boolean for search availability. On reconnect after an offline start the config is discovered again. A successful config is retained for the page lifetime; reload to pick up changed settings.
- JS SDK security configuration uses `https://<site>/_AMapService`. Netlify rewrite maps this to a function that permits only the documented REST input tips, keyword/nearby places and forward/reverse geocoding paths, GET and JSON; unsupported paths, JSONP, unknown parameters, duplicate keys and caller-supplied security codes are rejected. It sends the JS security code only to the fixed Singapore AMap REST origin. This is a **restricted development proxy**, not proven complete support for the SDK's live requests. If AMap requires additional map-authentication paths or parameters, investigate provider documentation and allowlist only what is necessary. Do not widen to an unrestricted proxy.
- Hosted autocomplete, keyword search, address geocoding, reverse lookup and supported nearby searches use a separate validated POST endpoint. Invalid inputs never consume upstream quota. Existing search providers remain fallback. A fixed verified adcode is required; this is not automatically nationwide coverage.
- Standard online/offline maps remain fallback. No hosted credentials are needed from visitors. When hosted config is disabled, AMap does not auto-activate. Direct SDK map and tile usage is not covered by the proxy attempt ceiling.

Official provider documentation: https://lbs.amap.com/api/maps-javascript-api/guide/abc/jscode and https://lbs.amap.com/api/maps-javascript-api/getting-started

## Before enabling publicly

1. Verify Malaysian routing, place search, area code, map authorisation and commercial terms on your MacBook.
2. Configure a protected staging deployment, approved domain whitelist and Redis shared limits. Verify redirects and Netlify function origin checks using real requests. Do not share secrets in screenshots.
3. Verify SDK loads with `serviceHost` and without a browser-visible security code; inspect network for rejected SDK paths. Verify Malaysian building/road alignment, driving overlays and fallback.
4. Verify quota denial and Redis outage fallback; ensure no uncontrolled third-party calls. Inspect actual AMap and Netlify usage separately.
5. Only then enable on the public site. No deployment performed by RC135 development.

## RC135 recovery checks
- If the SDK download fails, the standard map stays visible. Reconnect to the internet to retry Explore, or select AMap manually. A graphics-context failure remains manual-only. Do not change map providers while driving.
- Search requests return to the existing provider during a 60-second cooldown after HTTP 429 or a 30-second cooldown after HTTP 503. This is per open page, not a replacement for server-enforced shared limits.
- Live Malaysian SDK coverage and proxy compatibility still require authorised device testing.

## RC135 checks
- Open Settings → Map display → AMap online map & driving display → API diagnostics & usage. Refresh status is read-only and issues no API calls. Counts are page-session search attempts, not provider quota or charges.
- Try clinics, veterinary clinics, EV charging, R&R and highway exits in Explore. AMap results require explicit category classifications; bundled or OpenStreetMap results remain available where AMap has no matching result. Actual Malaysian classifications must be verified.
- Move and zoom the map, enable 3D, switch to Standard, change camera and reopen AMap. Camera position and zoom should be retained. No actual SDK coverage or cross-provider alignment has been verified in development.
