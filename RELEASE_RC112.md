# Marauder’s Map Malaysia — 1.0 RC112

- Driving preview durations now format hours and minutes; estimated arrival times use Malaysia time and identify a different arrival date.
- Active guidance suppresses remaining duration, distance, arrival clock and destination-hours ETA when a recent matched GPS fix is unavailable, including startup, weak GPS, off-route and reroute states. The estimates return after a fresh match. Confirmed nearby arrival clears the old arrival clock.
- Public transport guidance shows a service date for departures/arrivals outside the current MYT calendar day and retains the distinction between published schedules and frequency estimates. No live train data was introduced.
- Online mapped parking and drop-off candidates reject explicitly prohibited vehicle access and exit-only parking entrance tags. Availability, actual access and ownership remain unverified. This conservative filtering does not validate all bundled parking data.
- Offline cache v201, same 71 resources; existing map formats and bundled data unchanged. Amap, true 3D building rendering, terrain, GitHub and Netlify unchanged.

Verification: 424/424 Node regression tests, 301/301 JavaScript and inline script syntax checks, four focused Chromium simulations (RC112 ETA, RC112 transit clock, V31 driving and RC99 route facilities). Fresh installation and actual RC111 upgrade passed using no source setup/no vector. All 67 data-file hashes including a local sentinel matched after upgrade. Public preflight passed (12 pages, 71 cache resources, 216 references). Actual device GPS, live provider response, storage, map rendering and battery use are not verified. ETA remains a route-duration estimate based on progress, not a live traffic forecast. Full language synchronisation, settings and search shortcuts, and further offline walking improvements are not included in this release.

Install when ready: `bash Install-RC112.command --no-source-setup --no-vector --start`.
