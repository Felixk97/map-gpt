# 1.0 RC48 — Offline maneuver review and saved cue alignment

- Select the strongest geometry-derived bend in a short same-direction candidate group instead of immediately using the first threshold crossing. Preserve named-road transitions even close to another cue. Distinct nearby turn directions can remain separate. These are approximate mapped-path markers, not verified junction instructions.
- Display the next marker and up to two further markers with cumulative distance in the stationary rehearsal. Clear the sequence on stop or route replacement; retain English, Malay and Mandarin local-only speech support.
- Local route cues carry the original route vertex index. When saving, verify the index against the original coordinate and use the corresponding offset in the rounded saved geometry. This avoids nearest-point ambiguity on repeated coordinates. Other provider cues retain their existing coordinate matching.
- Bound the dense-geometry lookaround using distance sampling and avoid presenting a silently truncated cue sequence for unusually complex local routes. Existing route and GPS safety restrictions remain in force.
- Amap, GitHub and Netlify unchanged. Actual on-road maneuver accuracy, platform information, GPS, WebGL and voice remain unverified. No moving offline rerouting added.

Validation: 228 Node regression cases passed. Stationary rehearsal browser fixture used an actual offline routing worker, synthetic roads and simulated local voice; next-three marker display and cleanup passed.
