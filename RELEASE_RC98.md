# Marauder's Map 1.0 RC98

## Nearby search: combined category selection

- Explore nearby categories can be selected together. The selected categories are collected briefly and searched as one combined OpenStreetMap Overpass request instead of queuing one request per category.
- Results are separated into individual category panels and use category-specific map marker colours. Each result retains Show on map and Use as destination actions.
- Bundled Nawira place data is checked first for supported categories. Categories without local matches are grouped into the combined online query.
- Added a second Overpass endpoint as a fallback, a per-category Retry control, a Clear selected categories action, and a five-minute per-category/per-area cache.
- Remote search is limited to a 2 km radius. Local bundled matches are searched up to 5 km. Private/no-access OSM results are excluded. Way and relation centre coordinates are supported.
- The online request has an 11-second timeout per endpoint. If both providers are slow or unavailable, the affected category displays an error and can be retried without clearing successful categories.

## Retained behaviour and limits

- Existing parking, route planning, public transport, offline maps, saved routes and railway guidance remain in the release.
- This release does not add live parking availability, a new routing provider, background GPS, or any new terrain/3D renderer. Overpass results still depend on third-party service availability and OpenStreetMap coverage.
- The new nearby search is part of the online main map. The offline map continues to use its downloaded local data and is not dependent on Overpass.
- Offline cache generation advanced to `marauder-offline-v187` because the offline map header/version display was updated.

## Verification

- Node regression suite: 370 tests passed.
- RC98 browser simulation: combined category search, one request for three selected categories, category result separation, cache reuse, clear-selection and retry after both providers fail.
- RC97 railway progress browser simulation passed.
- RC96 railway controls browser simulation passed.
- All 8 inline application scripts and the new ExploreBatch module passed JavaScript syntax checks.
- Public staging and preflight passed: 12 pages, 69 offline cache resources, 214 local references, cache generation v187.
- Fresh RC98 installation passed.
- RC97-to-RC98 upgrade simulation passed and preserved an existing local-data fixture.
- Live Overpass service response, actual user location search, and MacBook field behaviour have not been verified in this environment.
