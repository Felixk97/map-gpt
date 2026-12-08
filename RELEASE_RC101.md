# Marauder’s Map 1.0 RC101

## Walking navigation
- Compact previous/next walking instruction controls and instruction counter.
- Endpoint proximity reminder after two accurate, distinct GPS readings separated by 2–15 seconds. Requires mapped path geometry, a unique path match and proximity to the end; short or ambiguous paths do not trigger the reminder.
- Context-specific prompts for mapped station entrances, transfer endpoints, boarding areas and final walking destinations. Passenger confirmation is required to advance; boarding is never confirmed automatically.
- Reminder cleared when GPS becomes stale or moves away, when guidance stops or steps change, when a new walking route is applied, or when the page is hidden. Dismissal suppresses repeats while still nearby.
- No new station access references or surveyed indoor paths. The mapped endpoint does not prove entry into a building, arrival at a platform or accessibility. Outdoor GPS and live provider performance require field validation. 3D/terrain remain deferred.

## Verification
- 389 Node regression tests passed, including four new walking-arrival tests.
- Browser fixture tests verify instruction controls, two-fix arrival, dismiss/re-entry, stale GPS and boarding confirmation separation.
