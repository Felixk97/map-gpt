# Marauder's Map 1.0 RC4 — accessibility language

User-reported RC3 MacBook issue: the accessible route preferences summary displayed English, Malay and Chinese simultaneously. RC3 had separate voice/reminder language settings but no general display-language selector.

## Fix
- English is the default. Open the accessible route preferences panel and choose English, Bahasa Melayu or simplified Chinese from Accessibility language. Only the selected language is shown in the heading, labels, options, safety notices, preset status and wheelchair action button. Language names remain in their own languages for discoverability.
- The display choice is stored on the device under `marauder-display-language`. Voice and reminder languages are independent. The rest of the interface is not translated by this scoped change. Existing wheelchair route values, saved restrictions, units and routing logic are unchanged.
- The original RC3 cache generation remains unchanged because the affected homepage is network-first and the new script is not part of the offline viewer cache.

## Verification
- 91/91 Node regression tests passed (88 existing plus three language tests; release metadata assertion advanced to RC4).
- Chromium DOM test using actual panel markup and production language script passed all three languages, persistence, unchanged selected slope, width and preset.
- Existing full-page viewport simulation: six checks passed (three simulated map-ready, three missing-map). Map renderer mocked, not live.
- Local staging and resource verification: 11 entry files, 45 offline cache files, 137 references. 333/333 original RC3 files retained.
- Actual Safari, Firefox, live provider and offline reload checks remain pending. No GitHub, Netlify, native app or provider changes.
