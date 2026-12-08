# RC85 — Station details and offline rail fare references

- Online passenger railway station popups now offer a Station details action that opens the existing in-map station directory, prefilled with the selected station name. Exact matches expand automatically; other results remain searchable. No live station data is claimed.
- The bundled offline rail planner uses the existing conservative fare engine. It shows a reference total only when all ticket amounts and transfer rules are known, otherwise shows a known subtotal or an unavailable fare. Payment-type choices and a collapsible ticket breakdown are included. Unverified workbook estimates remain off. The supported offline rail network is unchanged (no new KLIA Transit routing).
- Each rail or bus leg now shows its selected direction, next stop, and documented usual platform where available; uncertain platforms require confirmation from station displays.
- The Parking drawer only shows driving routes, hides irrelevant transport filters, and explains the prerequisite when no driving route is saved. Native parking-map discovery remains pending.
- Existing data, saved map files and previous installers are retained. New cache generation v174 includes the new rail reference module.

Validation: Node regressions, local browser simulations for offline rail fare/platform references and station drawer, public staging and cumulative installation. Real map station taps, physical platform accuracy, current fares, actual offline page reload, WebGL and terrain downloads remain unverified.
