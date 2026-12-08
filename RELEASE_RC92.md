# Marauder’s Map 1.0 RC92

- Offline railway planner now offers foreground journey guidance, including manual boarding/get-off confirmation, transfer reminders, platform/next-station references and optional GPS/voice.
- GPS alerts use two fresh, accurate and unambiguous samples at a station. Wrong-direction warnings require observed backwards progress or two distinct upstream stations. Possible missed-stop warnings require preceding planned progress and a recent confirmed station observation beyond the intended destination. These are proximity hints, not confirmed vehicle locations, and do not automatically advance legs. Underground or ambiguous GPS can suppress alerts.
- Upstream and downstream reference stations are derived from the existing bundled line sequence; no new timetable, fare, station or track data is added. No live train times or background notifications. Closing the rail planner ends its active guide; opening the map preview is blocked until guidance ends. GPS is paused when the page is hidden and can be manually resumed.
- Existing offline map/route library and deployment are unchanged. Cache generation incremented; older cache-version test expectations updated.
- Actual GPS, speech output, real-origin offline reload, underground navigation, current station references and physical map rendering remain unverified.
