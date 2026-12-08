# Marauder’s Map 1.0 RC8 — Guided offline map download

- Primary Download offline map action prepares the reference cache and opens the existing visual area selector automatically after successful verification.
- Prepare offline viewer only remains available for saved journeys. A preparation failure stays on the original page with retry enabled.
- The area picker still requires explicit selection and download confirmation, with 500 m–4 km width, five saved areas and existing storage limits. No automatic area download or GPS permission request.
- Offline cache generation v96. Existing saved region and journey stores unchanged.

Validation: 94 Node regression tests, including three new flow tests; existing V69 Chromium simulation covers picker selection, size bounds, explicit download, refresh and cancellation with mocked map and storage/provider responses. Public staging: 11 entries, 45 offline files, 139 references. Actual service-worker installation and real Overpass download remain to be verified on the user's browser. No GitHub or Netlify changes.

MacBook: extract ZIP, run `node scripts/stage-public.js`, then `python3 -m http.server 8001 --bind 127.0.0.1 --directory dist` after stopping old server. Keep port 8001 to retain local browser storage.
