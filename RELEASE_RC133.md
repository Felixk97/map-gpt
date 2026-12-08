# 1.0 RC133
- Opt-in hosted AMap config: public JS key only, same-origin serviceHost, no hosted credential inputs; discover after reconnect.
- Hosted place search, autocomplete, geocoding, reverse lookup and supported nearby calls via validated server endpoint.
- Separate atomic shared attempt limits for hosted search and restricted JSON REST proxy; fail closed when not configured or shared budget unavailable.
- Fixed overseas REST host, limited path and parameter allowlist, caller-key checks, bounded response, no redirects or secret echo. Proxy compatibility with live SDK not verified.
- Local RC132 preview, MapLibre fallback, navigation and data retained. No live provider calls or deployment. See AMAP_SETUP_RC133.md.
