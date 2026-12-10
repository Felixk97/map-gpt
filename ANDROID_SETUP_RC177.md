# Marauder's Map RC177 — route-safe Locate and mobile interaction

Consolidated from RC176. Android identity RC177; the public web remains RC135.

- Locate re-centres on the current GPS fix without replacing the origin or changing an existing/pending route. With no route, it still fills the origin as My location. A repeated successful Locate replaces only its own marker instead of stacking location markers. A new native permission request invalidates the preceding acquisition's failure callback.
- Android Back dismisses settings/search and collapses the expanded/resized panel before presenting the exit confirmation. Active guidance still requires confirmation to leave; Back does not stop GPS or clear a route by itself.
- Search suggestions participate in normal scroll layout while editing, with larger tap targets. At keyboard-height viewports of 380px or less the search area takes the full available height. Fixed the CSS cascade that previously prevented keyboard sizing from overriding the default map/sheet split.
- Retains prior route sheet manual override, GPS acquisition and offline fallback, native permission, launcher icon and weather controls. Manual offline map downloads remain paused.

Verification: 583/583 Node regression tests and 17/17 local self-test stages passed. Public preflight passed. Both focused Chromium fixtures passed (actual staged Locate implementation with synthetic map adapter; controller/CSS geometry fixture with Back and short-screen suggestions). Full MapLibre browser checks and APK compilation require the pinned renderer and Android SDK; physical Android GPS, keyboard and navigation are not yet verified. No live API requests or deployment changes.
