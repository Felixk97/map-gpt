# Marauder’s Map 1.0 RC7 — Transport mode clarity

- Explicit Driving, Walk, Cycle and Motorcycle selectors with distinct icons and active-state styling. Driving selected by default; the primary route action identifies the selected profile.
- Walk opens Normal walking and Wheelchair choices, then the primary route action calculates the chosen profile. Public transport remains a separate tab and hides road-only mode selectors. Drive tab selects driving again.
- Existing road route engine, wheelchair preferences, ordered driving stops, settings and offline features retained. Selecting another profile clears stale route previews, not the entered locations. Multi-stop planning remains driving-only.
- Corrected settings Escape handling to synchronously update the expanded state.
- Updated release metadata and offline cache generation to v95. Historical cache assertions updated for the new generation.

## Validation
91/91 existing Node regression tests; 3 new Chromium viewport transport selection/dispatch tests (routing spies, not live services); 6 existing layout cases; 3 settings integration cases; 2 RC6 feedback viewport tests; public staging and 139 references, 45 cache resources, 11 public entry files verified. Actual provider responses and physical navigation not tested here. No GitHub or Netlify changes.

## MacBook preview
Extract the archive; run `node scripts/stage-public.js` in the extracted folder, then `python3 -m http.server 8001 --bind 127.0.0.1 --directory dist`. Stop the previous server before reusing the port. The same origin preserves its local preferences. Use port 8002 only if a stale service worker interferes; it has separate storage. Static preview cannot run Netlify Functions.
