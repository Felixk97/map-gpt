# 1.0 RC36 — Walking guidance and station reference reliability

Cumulative development checkpoint. Amap remains deferred; no user installation is required now.

- Walking progress and maneuver-distance estimates reject ambiguous matches on overlapping paths instead of reporting potentially incorrect distances. Automatic instruction progression also rejects ambiguous matches and ignores older or repeated GPS samples. Invalid route geometry and malformed instruction points fail safely.
- Bounded route projection now clamps the closest point to the requested subsegment, rather than dropping a segment when its unrestricted closest point lies outside the allowed range.
- Railway directory includes filters for documented platforms, documented exits, or both. Each documented usual platform displays its bundled source link. Unknown platforms remain explicitly unknown; no new platform numbers or live service assignments are invented.
- Cache generation v125. Cumulative installer accepts RC18–RC36 and retains installed map data and local renderer files.

Tests: 198/198 Node regression cases; station directory browser fixture with landmark search, filters and reference links; GPS browser fixture; 30 public transport lifecycle cycles; public preflight (12 pages, 62 cache resources, 186 references). The source links are existing bundled references and were not reverified against current operator data. Physical GPS, full offline live driving guidance, actual WebGL, nationwide data hosting and toll coverage remain unverified or incomplete. No Amap, GitHub or Netlify changes.
