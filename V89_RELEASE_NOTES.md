# V89 — Passenger-first transit interface
Web baseline V88; Android baseline V86 (V87–V88 were web-only). CarPlay unchanged.

## Changes
- Boarding heading emphasizes station, followed by service, direction, first stop and platform; no compulsory platform entry. Station reference/facilities collapsed by default; critical warnings remain visible. Unknown timetable is a compact advisory.
- Rail/bus stop timeline labels last GPS-observed station, planned and completed stations. No live vehicle tracking or inferred current station. Display-only capitalization for longer uppercase station names.
- Start journey & GPS reminders requests browser geolocation immediately, with visible status and retry after failure. Can be switched off. Voice toggle and map collapse/expand at header. Approach/arrival, missed-stop and reverse-direction warnings restore minimized panel; no automatic alighting confirmation. Compact SOS link remains direct, user-initiated 999 dialler. Device notifications and background GPS still not guaranteed.
- Offline viewer uses matching white/green styling, station details disclosure, stop timeline and Next; remains a static reference, no GPS alert or new routing added there.
- Android transit source uses sans-serif, neutral/green styling, compact journey options, platform advice only, optional Start ride alerts and Next without platform form. Native GPS permission remains explicit. Android companion is not compiled or visually verified.
- Service-worker cache updated to V89; local staging checked.

## Tests executed
69/69 Node test files; three full-page Chromium viewport simulations (360x640, 390x844, 1440x900) including direction/platform visibility, minimize/restore, timeline, transfers and contrast/large text; targeted GPS simulation (auto-start, poor-fix rejection, two-fix progression, approach alert restores panel, arrival confirmation, retry after permission failure); isolated offline saved-journey viewer simulation; 7 pure-Java test classes and syntax parsing of 16 main Java files. Local public staging passed. No physical-device GPS, background notifications, live maps, real offline reload, native SDK compilation or deployed API verification. Historical browser scripts predating GPS auto-start/new wording were not all rerun; the older V38 proximity expectation is superseded by the focused V89 scenario, not independently verified. No live platform data added. No official operator color verification was undertaken; neutral green accent retained.
