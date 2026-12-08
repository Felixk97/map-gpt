# Marauder’s Map 1.0 RC103

## Offline streets and station access
- Canvas and optional vector renderer distinguish motorway/trunk, primary, secondary, tertiary, local streets and walking paths; wider strokes and stronger casings improve visibility. Neighbourhood SVG map also distinguishes road classes and walking paths. Selected streets are purple with white outlines in regional Canvas/vector views, separate from the blue route overlay.
- Published entrance/exit candidates are filtered for a valid name, proximity to the correct station endpoint (500 m limit) and wheelchair evidence where requested before ranking. Changing or removing a chosen access point invalidates cached walking geometry; unchanged coordinates retain it. Interchange walks do not retain outdoor access instructions. Existing destination-specific exit references retained.
- No new station surveys, exit coordinate feed, real indoor turn-by-turn navigation, building or terrain functionality. Actual readability of downloaded Malaysian map sections and real GPS/provider coverage remain unverified.

## Verification
- 394 Node regression tests passed (including five new tests); two focused Chromium simulations passed (regional vector/Canvas with simulated vector engine and walking arrival). Legacy regional browser test fails at hidden map status visibility on both RC102 and RC103, not counted as passed. No real MapLibre rendering verified here (optional engine not installed).
- Existing local map data retained during upgrade. No deployment to GitHub or Netlify.
