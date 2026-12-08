# RC125 — AMap overseas driving readiness
- Added developer-only private local sample checker with optional toll avoidance; fixed public coordinates, one request per explicit invocation, hidden key entry, sanitized output and numeric provider error code only.
- Reject explicitly restricted, zero-duration/distance and malformed route steps; reject toll avoidance when individual step toll evidence contradicts zero aggregate totals. Suppress provider's non-assisted-action placeholder.
- Existing server-side opt-in routing, fallback, quota protections, compact map toolbar and offline data retained. No live AMap call, key, GitHub or Netlify update. Malaysian coverage, authorization, real lane geometry and junction imagery unverified. Large-area search/online rendering optimization deferred in favor of AMap.
- 465/465 Node tests passed (four new). See AMAP_SETUP_RC125.md for next steps.
