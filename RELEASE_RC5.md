# Marauder’s Map 1.0 RC5

- Consolidated existing map, accessibility, journey, API, traffic, bus, toll and offline preparation controls in a single settings dialog. Existing input IDs and routing handlers retained. Route choices and departure times remain on the main screen; active navigation controls remain in guidance. Accessibility language remains independent of voice language and other UI text.
- Compact header with location and settings icons; emergency call remains visible; cleaner search and nearby-place layout; keyboard focus returns to the opener when dismissed.
- 91/91 Node regression tests passed; 6/6 full-page responsive cases (simulated map and unavailable map), 3/3 new settings integration viewport cases, separate accessibility language DOM test passed. 166 JS files passed syntax; 69 Python scripts parsed. 11 public entry files, 139 references and 45 offline manifest files verified.
- Actual renderer/CDN, physical GPS, Safari/Firefox, live API and offline installation remain separate acceptance checks. No GitHub or Netlify changes.

## Safer local preview
Extract the ZIP, then in Terminal cd into its folder. Run `node scripts/stage-public.js` and then `node scripts/verify-public.js`. Serve only the public directory using `python3 -m http.server 8000 --bind 127.0.0.1 --directory dist`. Open http://127.0.0.1:8000/index.html manually. Node.js is required for staging. If Node is not installed, the existing root-only loopback preview remains possible but exposes development source to local clients. Python HTTP does not run serverless APIs. Stop the server with Ctrl+C.
