# RC119 — Direct 3D map controls

- Move the existing online building and elevation buttons from Settings to the map toolbar immediately after zoom controls. No duplicate state or handlers.
- Keep 3D modes off by default, with selected-state styling, status details and disabled controls for unsupported renderers.
- Use a compact two-column toolbar on small screens with 44px touch targets. Preserve terrain perspective when switching buildings off.
- Offline regional viewer already has map-side building and terrain buttons; unchanged in this release.
- No deployment or data changes. Real online/offline 3D rendering still requires MacBook/Android testing.
