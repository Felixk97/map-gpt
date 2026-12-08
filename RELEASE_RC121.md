# RC121 — Offline rendering reliability

- Offline enhanced renderer loads visible saved sections in batches of four, with a 2.5-second timeout per section. Unavailable sections are reported; subsequent map movement retries them. The timeout ignores late results; it does not forcibly terminate an underlying storage operation.
- Elevation scans stop after the current read when changing map areas or closing the renderer. Stale checks cannot update the current area's controls.
- Rendering diagnostic report now identifies RC121. Compact 44px toolbar unchanged.
- No changes to downloaded data, Amap, deployment, routing geometry or physical device settings.
- 448 Node tests and four focused Chromium simulations passed (mocked renderer/provider/storage). Real WebGL, live GPS, actual device performance and persistent storage remain unverified.
