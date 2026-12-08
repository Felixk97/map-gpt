# Marauder's Map 1.0 RC97

- Highway preference ranks returned routes before limiting the list, keeps the fastest returned option available, and labels fastest versus highway-preferred accurately. The selected highway preference persists across online rerouting. This is not a new route-generation provider; coverage evidence is derived from reported motorway classes and is incomplete.
- Offline rail guidance shows the last observed in-journey station, next planned station and remaining stops after confirmed GPS evidence. Stale or inaccurate readings return to sign-based guidance; old alerts are marked as last GPS alerts. Platform references show level or conflict when available.
- Retains the RC96 minimized railway panel and confirmation guards. Public transport fares and external navigation shortcuts remain removed.
- No background GPS, real carriage data, terrain displacement or new routing provider introduced. Physical GPS, live provider response, embedded page communication, WebGL and terrain still need field testing.

Checks: 363 Node regression tests, five simulated browser scripts, public preflight and local installation checks.
