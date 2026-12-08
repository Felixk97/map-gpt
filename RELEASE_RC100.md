# Marauder’s Map 1.0 RC100

## Public transport options
- Browser and server timetable planners retain the fastest train, bus and mixed-mode journeys, then try different service combinations. Up to two additional choices per mode, five additional attempts in total, with a 2.5-second additional search budget checked during graph traversal. Slower alternatives are filtered if they exceed the base journey by more than the larger of 45 minutes or 75% of its duration. This is a bounded search, not an exhaustive list of every feasible journey.
- Existing service exclusions remain in effect during alternate searches. Unfiltered rail reference suggestions are suppressed while exclusions are active.
- Numbered journey cards show the total scheduled options, line combinations, interchange names, duration, changes and walking estimates. Existing fastest/least walking/fewest changes shortcuts operate across all returned choices. A search-budget notice identifies partial exploration.
- No new station access data is supplied; existing platform, entrance, exit, walking and GPS guidance remain intact. No live vehicle arrival data or fare features added. Terrain and building rendering deferred.

## Verification
- 385 Node regression tests passed, including eight new tests of browser/server timetable algorithms using synthetic data, exclusions, duplicate prevention, late departures and deadline handling.
- Browser choice-card simulation passed: numbered alternatives, interchange labels, selection, ranking and exclusion guard.
- Public staging/preflight: 12 pages, 69 offline resources, 214 references; cache generation v189.
- Actual Malaysian feed coverage and live-device journey checks remain unverified; the synthetic test is not confirmation of Maluri–Universiti schedules.
