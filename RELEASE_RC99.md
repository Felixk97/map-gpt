# Marauder’s Map 1.0 RC99

## Saved routes
- Give a saved route a custom name, pin/unpin it as a favourite, filter favourites, search original endpoints or custom names, and sort by recent, name, shortest or longest route. Favourites remain first. Changes preserve route geometry, navigation settings and identity; backup/restore and offline route replacement retain metadata.
- Compact mobile route cards retain the existing route preview and open/delete actions.

## Route facilities
- Parking near the destination and petrol, EV charging, R&R and clinics along the selected route check bundled data first. If there are no nearby matches, online search can look for mapped facilities. Existing online entrance, walking and other route facility searches now use the primary and backup Overpass services.
- Successful online query responses are cached for five minutes (up to 25 query entries); explicit refresh bypasses the cache. Failed searches have a retry action. Offline mode avoids network lookups and distinguishes unavailable search from a successful empty result.
- Online route-corridor queries remain limited to routes of up to 20 km; longer routes retain bundled-data search. No live parking availability, verified detour, or guaranteed route-side access is implied.
- No changes to 3D building/terrain rendering, routing provider, transit fare availability or external deployment.

## Verification
- 377 Node regression tests passed.
- Four browser simulations passed: saved-route management, legacy parking/entrance actions, route facility fallback/cache/retry/offline guard, RC98 nearby multi-category regression.
- Public preflight: 12 pages, 69 offline resources, 214 local references, cache generation v188.
- Live provider performance, actual location results, physical-device operation and 3D/terrain remain unverified.
