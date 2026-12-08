# 1.0 RC38 — Offline GPS lifecycle and saved-map reliability

Development checkpoint; no immediate installation or Amap access required.

- Regional offline GPS tracking now rejects out-of-order readings before updating the position marker or route progress. Each GPS subscription has its own session identifier; callbacks from previous stopped subscriptions cannot update the new session. Invalid coordinates, nonpositive accuracy and implausibly future timestamps are rejected. GPS error clears the stale marker and disables recalculation.
- Regional progress preserves the timestamp watermark when a weak reading clears route evidence, so older good/bad samples cannot revive or reset newer evidence. Stationary replacement previews remain opt-in and reference-only.
- Saved journey time formatting now converts Unix UTC seconds to Malaysia UTC+8 before adding the MYT label, including midnight rollover.
- Clearing an offline vector map selection clears geometry instead of selecting the first saved package, and disables 3D until a valid selection is made.
- Cache generation v127; cumulative installer supports RC18–RC38. One-shot QA: `python3 scripts/test-consolidated.py --browser`.

Validation: 208/208 regression cases; updated regional GPS browser fixture (old subscription and out-of-order callbacks), indoor pathway fixture and offline fallback fixture passed. Public preflight verified 12 pages, 62 cache resources and 186 references. These tests use synthetic data and mocked GPS. Actual live driving/automatic rerouting, complete indoor positioning, nationwide map hosting, real offline WebGL performance and production deployment remain unverified or incomplete. Amap, GitHub and Netlify unchanged.
