# Marauder’s Map Malaysia — 1.0 RC113

- Shared supported guidance language: English, Malay and Mandarin selections now synchronise across driving maneuver, accessibility, transit assistance/rest reminders, regional rehearsal and voice-search selectors. Offline saved-route guidance and standalone rehearsal use the same local preference. Existing provider instructions, other transit announcements and general interface labels may remain English; this is not complete interface translation.
- Settings: three direct category shortcuts for map/accessibility, journey tools and offline maps. Existing controls and settings are retained.
- Search: collapsible quick access to up to eight favourites, six saved/recent journeys and five recent selected places. Search-place history requires separate opt-in (off by default, even for existing journey-history users); only selected validated locations are stored locally, not raw query strings. Disabling each history switch clears its respective history. Shortcuts do not start GPS or calculate routes automatically.
- Offline walking: contradictory mapped node geometry cannot be reintroduced when merging downloaded sections. One-way or isolated pedestrian endpoints without a permitted path produce a clear warning. No inferred crossing, ordinary wheelchair fallback or unverified geometry added.
- Cache v202, same 71 resources. Amap, true 3D buildings, terrain, GitHub and Netlify unchanged.

Verification: 426/426 Node regression tests, 303 JavaScript/inline script syntax checks, seven focused Chromium simulations (RC113 shortcuts/language, RC106 autocomplete, RC50 language, RC110 transit, RC111 saved places, RC23 rehearsal, V65 smart tools). Fresh installation and RC112 upgrade passed with no source setup/no vector; 67 data file hashes including a sentinel match. Public preflight passed (12 pages, 71 resources, 216 references). Browser simulations use controlled fixtures; physical GPS, actual offline storage, rendering, battery consumption, provider performance and full localization remain unverified or incomplete. No field testing performed.

Install when ready: `bash Install-RC113.command --no-source-setup --no-vector --start`.
