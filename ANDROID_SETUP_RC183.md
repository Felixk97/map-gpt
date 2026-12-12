# RC183 — Shared browser and Android viewport compatibility

Source baseline: RC182 consolidated source. No GitHub Actions, deployment or external API request was made for this batch.

- Browser and installable web app use a feature-based VisualViewport controller with frame-coalesced updates, keyboard detection, focus-preserving search layout and safe-area padding. Rotation resets the viewport baseline; pinch zoom is not treated as keyboard resizing. The normal layout returns after the keyboard closes.
- Touch browser text inputs use a 16px minimum font to reduce automatic focus zoom. The search panel gets more usable height when the keyboard reduces the screen.
- The Android Activity retains its own system-bar and keyboard handling. Browser viewport adjustments are excluded by the native user-agent marker; the Android staging step strips browser edge-to-edge opt-in. No native navigation behavior was replaced.
- Public web version now RC183 (previous public baseline RC135), Android build RC183; offline shell generation v231 includes the two new viewport assets. Cache tests updated to the expanded 73-resource manifest. Production remains unchanged.
- Local checks: 598/598 Node regression tests, all 18 local self-test stages, public preflight (12 entries, 73 cached resources, 224 references), six Chromium layout configurations including native isolation. The browser fixture uses real markup and CSS with renderer/network scripts disabled and synthetic viewport changes; it is not an iOS device test.
- Remaining: real Safari/WebKit and Firefox verification, actual iPhone/iPad keyboard and safe-area measurements, full MapLibre rendering, Android APK compile/emulator tests, physical startup/GPS, background location capability assessment. Native iOS builds, signing and unrestricted background guidance are not included. Android minimum SDK remains 26; iOS 16+ is a compatibility target, not a verified minimum.
