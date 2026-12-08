# RC155 — Foreground GPS recovery and previous-destination review

Based on RC154. Public web assets, map data, Netlify settings and provider credentials remain unchanged.

- When the offline map returns to the foreground, both document visibility and the Android resume signal revalidate the original GPS timestamp. An expired or invalid fix clears the turn banner and route-match evidence, cancels stale replacement planning, and requests fresh GPS evidence. Existing guidance is not started automatically. A recent valid fix is retained.
- When an observed driving session returns without a recorded arrival, the launcher can offer the last *requested* destination even if connectivity has recovered. This is not evidence of an actual interrupted route or of the SDK's current destination. The user must check the destination, stop safely and calculate a new local route.
- Previous destination review expires after one hour (including on confirmation after an open dialog); the user can dismiss it. Recreated launcher review remains short-lived and no new persistent destination history is created. No simulated or arrived session is newly offered for recovery.

## Device verification

Follow RC154 and RC139 setup instructions. While safely stationary on an installed test APK, open a saved driving route, start GPS explicitly, background the application longer than ten seconds and return. Confirm the old cue disappears until reliable GPS evidence is available. Repeat with a fresh fix. For an unfinished online session with a known requested destination, return to the launcher and check the review, dismiss and confirmation actions. Confirm no SDK route or live guidance is automatically resumed. Check expired review with test clock instrumentation, without modifying the device clock during real navigation.

Run `python3 android/build-release.py --check-only` for prerequisites. No APK compilation, signing, live Amap requests, actual WebView lifecycle validation or physical navigation tests were performed here. JavaScript routing stays authoritative; native comparison is opt-in.
