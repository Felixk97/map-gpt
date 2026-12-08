# V87 — Transit guide visual redesign

Based on V86. Web source update only; Android and CarPlay sources are unchanged.

- Explicit system sans-serif typography, white/charcoal/teal palette, quieter neutral cards, large platform label, step progress bar.
- Platform and direction confirmation appear immediately below the platform card. Primary step button remains in a fixed panel footer; guide content scrolls independently. Station and interchange details remain available, and emergency access is retained.
- Mobile boarding/riding/transfer panels can use viewport height; standalone walking retains map context and full-screen walking remains available.
- Large-text, high-contrast, GPS, notification, boarding checks and timetable data rules retained. The layout update does not alter source timetable or platform data.
- Tests: 69/69 Node test files; 3 full-page transit design viewport simulations; 6 existing full-page home/map fallback simulations; 8 additional historical browser simulations passed (V42, V47, V48, V49, V56, V58, V62, V86-transit). Older V38 GPS proximity assertion failed in both V86 and V87, so not counted as passed. Local deployment staging passed. No live tiles, real GPS, native APK or device testing performed.
- Actual screenshots captured from Chromium with simulated map initialization and illustrative journey data, not live operator results.
