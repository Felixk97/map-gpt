# RC150 — Offline coverage and maneuver reliability

Continues from the supplied RC149 Android source. The public web release remains RC135.

- Downloaded-area detection checks up to three candidate sections concurrently by default, retains detailed-map priority, skips malformed catalogue entries and bounds each candidate's entire presence and content check. A delayed presence result cannot launch a new content read after expiry. Storage reads already started cannot be forcibly cancelled.
- Saved-route GPS expiry is calculated from the original fix timestamp, not callback arrival time. Expired and out-of-order callbacks cannot extend guidance. The usual fresh-GPS recovery protections remain in place.
- The upcoming turn preview shows the remaining mapped distance, updating the label without rebuilding the existing schematic. It does not infer individual lanes, junction imagery or actual road signs.
- Previous local voice, downloaded-map preview, Amap download workflow and map data are retained.

Build instructions are unchanged (see RC139 and RC142). This is Android source, not an APK. MapLibre must be installed locally before building. Real Android compilation, persistent WebView storage, actual graphics, GPS, speech and Amap Malaysia coverage remain to be verified. No live provider requests or deployments were performed.
